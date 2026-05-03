from fastapi import APIRouter, Depends, HTTPException, status, Response, Query
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import func, cast, Date, extract, or_
from datetime import datetime, timedelta, date
from typing import List, Optional
from collections import Counter
import re
import io

from app.core.database import get_db
from app.core.security import (verify_password, create_access_token, 
                                 get_password_hash, get_current_user)
from app.models.user import User, Patient, Triage, UrgencyLevel, TriageStatus
from app.schemas.schemas import (
    Token, UserCreate, UserOut, UserUpdate, 
    PatientCreate, PatientOut, PatientUpdate, PatientPagination,
    TriageCreate, TriageOut, TriageUpdate, TriagePagination,
    ReportRequest,
)
from app.services.ai_service import evaluate_triage_with_ai
from app.services.notification_service import notify_critical_triage, sync_with_hce
from app.services.pdf_service import build_pdf_report, build_patients_pdf, build_history_pdf

router = APIRouter()


# ══════════════════════════════════════════════════════════════════════════════
# AUTH
# ══════════════════════════════════════════════════════════════════════════════
@router.post("/auth/token", response_model=Token, tags=["Auth"])
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Usuario inactivo")
    
    token = create_access_token(data={"sub": user.username})
    return Token(
        access_token=token,
        token_type="bearer",
        user=UserOut.model_validate(user)
    )


@router.get("/auth/me", response_model=UserOut, tags=["Auth"])
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user


# ══════════════════════════════════════════════════════════════════════════════
# USERS
# ══════════════════════════════════════════════════════════════════════════════
@router.get("/users", response_model=List[UserOut], tags=["Users"])
async def list_users(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(User).all()


@router.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED, tags=["Users"])
async def create_user(user_in: UserCreate, db: Session = Depends(get_db),
                       current_user: User = Depends(get_current_user)):
    existing = db.query(User).filter(
        (User.username == user_in.username) | (User.email == user_in.email)
    ).first()
    if existing:
        raise HTTPException(400, "Username o email ya existe")
    
    user = User(
        username=user_in.username,
        email=user_in.email,
        full_name=user_in.full_name,
        role=user_in.role,
        hashed_password=get_password_hash(user_in.password)
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.get("/users/{user_id}", response_model=UserOut, tags=["Users"])
async def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")
    return user


@router.patch("/users/{user_id}", response_model=UserOut, tags=["Users"])
async def update_user(
    user_id: int,
    user_in: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")
    data = user_in.model_dump(exclude_unset=True)
    if "password" in data:
        pwd = data.pop("password")
        if pwd:
            data["hashed_password"] = get_password_hash(pwd)
    for field, value in data.items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Users"])
async def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.id == user_id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="No puede eliminar su propio usuario")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")
    if db.query(Triage).filter(Triage.user_id == user_id).first():
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            detail="No se puede eliminar: el usuario tiene triajes asociados",
        )
    db.delete(user)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ══════════════════════════════════════════════════════════════════════════════
# PATIENTS
# ══════════════════════════════════════════════════════════════════════════════
@router.get("/patients", response_model=PatientPagination, tags=["Patients"])
async def list_patients(
    q: Optional[str] = None,
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Patient)
    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(Patient.full_name.ilike(like), Patient.dni.ilike(like))
        )
    
    total = query.count()
    patients = query.offset(skip).limit(limit).all()
    
    result = []
    for p in patients:
        patient_dict = PatientOut.model_validate(p)
        patient_dict.triage_count = db.query(Triage).filter(Triage.patient_id == p.id).count()
        result.append(patient_dict)
        
    return {"total": total, "items": result}


@router.post("/patients", response_model=PatientOut, status_code=201, tags=["Patients"])
async def create_patient(
    patient_in: PatientCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if patient_in.dni:
        existing = db.query(Patient).filter(Patient.dni == patient_in.dni).first()
        if existing:
            raise HTTPException(400, f"Paciente con DNI {patient_in.dni} ya existe")
    
    patient = Patient(**patient_in.model_dump())
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


@router.get("/patients/{patient_id}", response_model=PatientOut, tags=["Patients"])
async def get_patient(patient_id: int, db: Session = Depends(get_db),
                       current_user: User = Depends(get_current_user)):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(404, "Paciente no encontrado")
    patient_out = PatientOut.model_validate(patient)
    patient_out.triage_count = db.query(Triage).filter(Triage.patient_id == patient_id).count()
    return patient_out


@router.put("/patients/{patient_id}", response_model=PatientOut, tags=["Patients"])
async def update_patient(
    patient_id: int,
    patient_in: PatientUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(404, "Paciente no encontrado")
    
    for field, value in patient_in.model_dump(exclude_unset=True).items():
        setattr(patient, field, value)
    
    db.commit()
    db.refresh(patient)
    return patient


@router.delete("/patients/{patient_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Patients"])
async def delete_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Paciente no encontrado")
    db.query(Triage).filter(Triage.patient_id == patient_id).delete(synchronize_session=False)
    db.delete(patient)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ══════════════════════════════════════════════════════════════════════════════
# TRIAGE
# ══════════════════════════════════════════════════════════════════════════════
@router.post("/triages", response_model=TriageOut, status_code=201, tags=["Triage"])
async def create_triage(
    triage_in: TriageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify patient exists
    patient = db.query(Patient).filter(Patient.id == triage_in.patient_id).first()
    if not patient:
        raise HTTPException(404, "Paciente no encontrado")
    
    # Calculate patient age
    patient_age = None
    if patient.birth_date:
        today = datetime.today()
        patient_age = today.year - patient.birth_date.year - (
            (today.month, today.day) < (patient.birth_date.month, patient.birth_date.day)
        )
    
    # AI Evaluation
    ai_result, raw_response = await evaluate_triage_with_ai(
        symptoms=triage_in.main_symptoms,
        vitals=triage_in.vitals,
        patient_age=patient_age,
        patient_gender=patient.gender.value if patient.gender else None,
        allergies=patient.allergies,
        chronic_conditions=patient.chronic_conditions,
        symptom_duration=triage_in.symptom_duration,
        symptom_history=triage_in.symptom_history
    )
    
    # Create triage record
    triage = Triage(
        patient_id=triage_in.patient_id,
        user_id=current_user.id,
        **triage_in.vitals.model_dump(),
        main_symptoms=triage_in.main_symptoms,
        symptom_duration=triage_in.symptom_duration,
        symptom_history=triage_in.symptom_history,
        urgency_level=ai_result.urgency_level,
        ai_suggested_conduct=ai_result.suggested_conduct,
        ai_differential_diagnosis=ai_result.differential_diagnosis,
        ai_reasoning=ai_result.reasoning,
        ai_confidence=ai_result.confidence,
        ai_raw_response=raw_response
    )
    
    db.add(triage)
    db.commit()
    db.refresh(triage)
    
    # Load relationships
    db.refresh(triage)
    triage_data = {
        "id": triage.id,
        "patient_id": patient.id,
        "patient_name": patient.full_name,
        "patient_dni": patient.dni,
        "patient_birth_date": patient.birth_date.isoformat() if patient.birth_date else None,
        "hce_id": patient.hce_id,
        "urgency_level": ai_result.urgency_level.value,
        "main_symptoms": triage_in.main_symptoms,
        "suggested_conduct": ai_result.suggested_conduct,
        "differential_diagnosis": ai_result.differential_diagnosis,
        "ai_confidence": ai_result.confidence,
        "attending_user": current_user.full_name,
        **triage_in.vitals.model_dump()
    }
    
    # Alertas alto/crítico: correo SMTP al equipo médico (+ webhook n8n opcional)
    if ai_result.urgency_level.value in ["alto", "critico"]:
        alert_ok = await notify_critical_triage(triage_data)
        if alert_ok:
            triage.alert_sent = True
            triage.alert_sent_at = datetime.utcnow()
    
    # HCE Sync
    hce_result = await sync_with_hce(triage_data)
    if hce_result.get("success"):
        triage.hce_synced = True
        triage.hce_sync_at = datetime.utcnow()
        triage.hce_encounter_id = hce_result.get("hce_encounter_id")
    
    db.commit()
    db.refresh(triage)
    
    return triage


@router.get("/triages", response_model=TriagePagination, tags=["Triage"])
async def list_triages(
    patient_id: Optional[int] = None,
    urgency_level: Optional[str] = None,
    triage_status: Optional[str] = Query(None, alias="status"),
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Triage)
    if patient_id:
        query = query.filter(Triage.patient_id == patient_id)
    if urgency_level:
        try:
            ul = UrgencyLevel(urgency_level.lower().strip())
        except ValueError:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="urgency_level inválido")
        query = query.filter(Triage.urgency_level == ul)
    if triage_status:
        try:
            ts = TriageStatus(triage_status.lower().strip())
        except ValueError:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="triage_status inválido")
        query = query.filter(Triage.status == ts)
    if date_from:
        query = query.filter(Triage.created_at >= date_from)
    if date_to:
        query = query.filter(Triage.created_at <= date_to)
    
    total = query.count()
    items = query.order_by(Triage.created_at.desc()).offset(skip).limit(limit).all()
    
    return {"total": total, "items": items}


@router.get("/triages/{triage_id}", response_model=TriageOut, tags=["Triage"])
async def get_triage(triage_id: int, db: Session = Depends(get_db),
                      current_user: User = Depends(get_current_user)):
    triage = db.query(Triage).filter(Triage.id == triage_id).first()
    if not triage:
        raise HTTPException(404, "Triaje no encontrado")
    return triage


@router.patch("/triages/{triage_id}", response_model=TriageOut, tags=["Triage"])
async def update_triage(
    triage_id: int,
    triage_update: TriageUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    triage = db.query(Triage).filter(Triage.id == triage_id).first()
    if not triage:
        raise HTTPException(404, "Triaje no encontrado")
    
    for field, value in triage_update.model_dump(exclude_unset=True).items():
        setattr(triage, field, value)
    
    db.commit()
    db.refresh(triage)
    return triage


@router.delete("/triages/{triage_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Triage"])
async def delete_triage(
    triage_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    triage = db.query(Triage).filter(Triage.id == triage_id).first()
    if not triage:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Triaje no encontrado")
    db.delete(triage)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ══════════════════════════════════════════════════════════════════════════════
# STATISTICS
# ══════════════════════════════════════════════════════════════════════════════
@router.get("/stats/operational", tags=["Statistics"])
async def get_operational_stats(
    date_from: Optional[date] = Query(None, alias="target_date"),
    date_to: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not date_from:
        date_from = date.today()
    if not date_to:
        date_to = date_from
    
    start_dt = datetime.combine(date_from, datetime.min.time())
    end_dt = datetime.combine(date_to, datetime.max.time())
    
    triages_period = db.query(Triage).filter(
        Triage.created_at >= start_dt,
        Triage.created_at <= end_dt
    ).order_by(Triage.created_at).all()
    
    total = len(triages_period)
    
    # Avg time between triages
    avg_time = 0
    if total > 1:
        times = [t.created_at for t in triages_period]
        diffs = [(times[i+1] - times[i]).total_seconds() / 60 for i in range(len(times)-1)]
        avg_time = sum(diffs) / len(diffs)
    
    # Urgency distribution
    urgency_dist = {"bajo": 0, "moderado": 0, "alto": 0, "critico": 0}
    for t in triages_period:
        urgency_dist[t.urgency_level.value] = urgency_dist.get(t.urgency_level.value, 0) + 1
    
    # Triages by hour
    by_hour = {}
    for t in triages_period:
        h = str(t.created_at.hour)
        by_hour[h] = by_hour.get(h, 0) + 1
    
    # Top symptoms
    all_symptoms = " ".join([t.main_symptoms.lower() for t in triages_period])
    # Simple word frequency
    words = re.findall(r'\b[a-záéíóúñ]{4,}\b', all_symptoms)
    stop_words = {"para", "como", "está", "este", "esta", "pero", "cual", "desde", 
                  "tiene", "hace", "hace", "días", "horas", "leve", "fuerte"}
    filtered = [w for w in words if w not in stop_words]
    word_counts = Counter(filtered).most_common(10)
    top_symptoms = [{"symptom": w, "count": c} for w, c in word_counts]
    
    return {
        "date": date_from.isoformat(),
        "date_to": date_to.isoformat(),
        "total_triages": total,
        "avg_time_between_triages": round(avg_time, 1),
        "urgency_distribution": urgency_dist,
        "triages_by_hour": by_hour,
        "top_symptoms": top_symptoms
    }


@router.get("/stats/management", tags=["Statistics"])
async def get_management_stats(
    months: int = 12,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cutoff = datetime.utcnow() - timedelta(days=months*30)
    
    # Monthly evolution
    all_triages = db.query(Triage).filter(Triage.created_at >= cutoff).all()
    
    monthly = {}
    for t in all_triages:
        key = t.created_at.strftime("%Y-%m")
        if key not in monthly:
            monthly[key] = {"month": t.created_at.strftime("%b %Y"), "total": 0, "critical": 0, "high": 0}
        monthly[key]["total"] += 1
        if t.urgency_level.value == "critico":
            monthly[key]["critical"] += 1
        elif t.urgency_level.value == "alto":
            monthly[key]["high"] += 1
    
    monthly_evolution = sorted(monthly.values(), key=lambda x: x.get("month", ""))
    
    # Triages by user
    user_counts = {}
    for t in all_triages:
        user_name = t.user.full_name if t.user else "Desconocido"
        user_counts[user_name] = user_counts.get(user_name, 0) + 1
    triages_by_user = [{"user": k, "count": v} for k, v in sorted(user_counts.items(), key=lambda x: -x[1])]
    
    # Global urgency distribution
    urgency_global = {"bajo": 0, "moderado": 0, "alto": 0, "critico": 0}
    for t in all_triages:
        urgency_global[t.urgency_level.value] = urgency_global.get(t.urgency_level.value, 0) + 1
    
    # Top 10 patients
    patient_counts = {}
    for t in all_triages:
        pid = t.patient_id
        pname = t.patient.full_name if t.patient else "Desconocido"
        if pid not in patient_counts:
            patient_counts[pid] = {"name": pname, "count": 0, "last_triage": "", "urgencies": []}
        patient_counts[pid]["count"] += 1
        patient_counts[pid]["last_triage"] = t.created_at.strftime("%d/%m/%Y")
        patient_counts[pid]["urgencies"].append(t.urgency_level.value)
    
    top_patients = []
    for pid, data in sorted(patient_counts.items(), key=lambda x: -x[1]["count"])[:10]:
        most_common = Counter(data["urgencies"]).most_common(1)[0][0] if data["urgencies"] else "N/A"
        top_patients.append({
            "name": data["name"],
            "count": data["count"],
            "last_triage": data["last_triage"],
            "most_common_urgency": most_common
        })
    
    # Conduct compliance (simulated - triages with actual_conduct matching ai suggestion)
    with_conduct = sum(1 for t in all_triages if t.actual_conduct)
    compliance = (with_conduct / max(len(all_triages), 1)) * 100
    
    return {
        "monthly_evolution": monthly_evolution,
        "triages_by_user": triages_by_user,
        "urgency_distribution": urgency_global,
        "urgency_global_distribution": urgency_global,
        "top_patients": top_patients,
        "conduct_compliance": round(compliance, 1),
        "avg_attention_time": 18.5,  # simulated minutes
        "total_patients": db.query(Patient).count(),
        "total_triages": len(all_triages),
    }


# ══════════════════════════════════════════════════════════════════════════════
# PDF REPORTS
# ══════════════════════════════════════════════════════════════════════════════
@router.post("/reports/pdf", tags=["Reports"])
async def generate_pdf_report(
    req: ReportRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if req.report_type == "operational":
        stats = await get_operational_stats(
            date_from=req.date_from.date(), 
            date_to=req.date_to.date(), 
            db=db, 
            current_user=current_user
        )
    else:
        stats = await get_management_stats(12, db, current_user)
    
    pdf_buffer = build_pdf_report(req.report_type, req.date_from, req.date_to, stats)
    
    filename = f"reporte_{req.report_type}_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
    
    return Response(
        content=pdf_buffer.read(),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@router.get("/reports/patients/pdf", tags=["Reports"])
async def export_patients_pdf(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    patients = db.query(Patient).all()
    
    patient_list = []
    for p in patients:
        p_dict = {
            "dni": p.dni,
            "full_name": p.full_name,
            "age": (datetime.now().year - p.birth_date.year) if p.birth_date else "—",
            "gender": p.gender.value if p.gender else "—",
            "hce_id": p.hce_id,
            "triage_count": db.query(Triage).filter(Triage.patient_id == p.id).count()
        }
        patient_list.append(p_dict)
    
    pdf_buffer = build_patients_pdf(patient_list)
    filename = f"pacientes_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
    
    return Response(
        content=pdf_buffer.read(),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@router.get("/reports/history/pdf", tags=["Reports"])
async def export_history_pdf(
    patient_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Triage)
    if patient_id:
        query = query.filter(Triage.patient_id == patient_id)
    
    triages = query.order_by(Triage.created_at.desc()).all()
    
    pdf_buffer = build_history_pdf(triages)
    filename = f"historial_triajes_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
    
    return Response(
        content=pdf_buffer.read(),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
