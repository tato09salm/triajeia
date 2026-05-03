from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List, Any
from datetime import datetime
from app.models.user import UserRole, Gender, UrgencyLevel, TriageStatus


# ── AUTH ─────────────────────────────────────────────────────────────────────
class Token(BaseModel):
    access_token: str
    token_type: str
    user: "UserOut"

class TokenData(BaseModel):
    username: Optional[str] = None


# ── USER ─────────────────────────────────────────────────────────────────────
class UserBase(BaseModel):
    username: str
    email: str
    full_name: str
    role: UserRole = UserRole.enfermero

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    email: Optional[str] = None
    full_name: Optional[str] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None
    password: Optional[str] = None

class UserOut(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    class Config:
        from_attributes = True


# ── PATIENT ──────────────────────────────────────────────────────────────────
class PatientBase(BaseModel):
    dni: Optional[str] = None
    full_name: str
    birth_date: Optional[datetime] = None
    gender: Optional[Gender] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    blood_type: Optional[str] = None
    allergies: Optional[str] = None
    chronic_conditions: Optional[str] = None

class PatientCreate(PatientBase):
    pass

class PatientUpdate(BaseModel):
    dni: Optional[str] = None
    full_name: Optional[str] = None
    birth_date: Optional[datetime] = None
    gender: Optional[Gender] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    blood_type: Optional[str] = None
    allergies: Optional[str] = None
    chronic_conditions: Optional[str] = None

class PatientOut(PatientBase):
    id: int
    hce_id: Optional[str] = None
    created_at: datetime
    triage_count: Optional[int] = 0
    class Config:
        from_attributes = True


# ── TRIAGE ───────────────────────────────────────────────────────────────────
class VitalSigns(BaseModel):
    bp_systolic: Optional[int] = None
    bp_diastolic: Optional[int] = None
    heart_rate: Optional[int] = None
    temperature: Optional[float] = None
    oxygen_saturation: Optional[float] = None
    respiratory_rate: Optional[int] = None
    weight: Optional[float] = None
    height: Optional[float] = None
    pain_scale: Optional[int] = None

class TriageCreate(BaseModel):
    patient_id: int
    main_symptoms: str
    symptom_duration: Optional[str] = None
    symptom_history: Optional[str] = None
    vitals: VitalSigns

class TriageUpdate(BaseModel):
    status: Optional[TriageStatus] = None
    actual_conduct: Optional[str] = None
    attending_physician: Optional[str] = None
    discharge_notes: Optional[str] = None

class AIResult(BaseModel):
    urgency_level: UrgencyLevel
    suggested_conduct: str
    differential_diagnosis: List[str]
    reasoning: str
    confidence: float
    alert_required: bool

class TriageOut(BaseModel):
    id: int
    patient_id: int
    user_id: int
    bp_systolic: Optional[int] = None
    bp_diastolic: Optional[int] = None
    heart_rate: Optional[int] = None
    temperature: Optional[float] = None
    oxygen_saturation: Optional[float] = None
    respiratory_rate: Optional[int] = None
    weight: Optional[float] = None
    height: Optional[float] = None
    pain_scale: Optional[int] = None
    main_symptoms: str
    symptom_duration: Optional[str] = None
    urgency_level: UrgencyLevel
    ai_suggested_conduct: Optional[str] = None
    ai_differential_diagnosis: Optional[List[str]] = None
    ai_confidence: Optional[float] = None
    status: TriageStatus
    actual_conduct: Optional[str] = None
    attending_physician: Optional[str] = None
    hce_synced: bool
    alert_sent: bool
    created_at: datetime
    patient: Optional[PatientOut] = None
    user: Optional[UserOut] = None
    class Config:
        from_attributes = True


# ── STATS ─────────────────────────────────────────────────────────────────────
class DailyStats(BaseModel):
    date: str
    total_triages: int
    avg_time_between_triages: float
    urgency_distribution: dict
    triages_by_hour: dict
    top_symptoms: List[dict]

class ManagementStats(BaseModel):
    monthly_evolution: List[dict]
    triages_by_user: List[dict]
    urgency_global_distribution: dict
    top_patients: List[dict]
    conduct_compliance: float
    avg_attention_time: float


# ── PDF REPORT ────────────────────────────────────────────────────────────────
class ReportRequest(BaseModel):
    report_type: str  # "operational" | "management"
    date_from: datetime
    date_to: datetime


# ── PAGINATION ───────────────────────────────────────────────────────────────
class PatientPagination(BaseModel):
    total: int
    items: List[PatientOut]

class TriagePagination(BaseModel):
    total: int
    items: List[TriageOut]
