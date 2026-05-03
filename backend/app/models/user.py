from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum, ForeignKey, Text, Float, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class UserRole(str, enum.Enum):
    admin = "admin"
    medico = "medico"
    enfermero = "enfermero"
    recepcion = "recepcion"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    full_name = Column(String(150), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.enfermero)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    triajes = relationship("Triage", back_populates="user")


class Gender(str, enum.Enum):
    masculino = "masculino"
    femenino = "femenino"
    otro = "otro"


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    dni = Column(String(20), unique=True, index=True, nullable=True)
    full_name = Column(String(150), nullable=False, index=True)
    birth_date = Column(DateTime, nullable=True)
    gender = Column(Enum(Gender), nullable=True)
    phone = Column(String(20), nullable=True)
    email = Column(String(100), nullable=True)
    address = Column(String(200), nullable=True)
    blood_type = Column(String(5), nullable=True)
    allergies = Column(Text, nullable=True)
    chronic_conditions = Column(Text, nullable=True)
    hce_id = Column(String(50), nullable=True, comment="ID en historia clínica externa")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    triajes = relationship("Triage", back_populates="patient")


class UrgencyLevel(str, enum.Enum):
    bajo = "bajo"
    moderado = "moderado"
    alto = "alto"
    critico = "critico"


class TriageStatus(str, enum.Enum):
    pendiente = "pendiente"
    en_atencion = "en_atencion"
    atendido = "atendido"
    derivado = "derivado"
    alta = "alta"


class Triage(Base):
    __tablename__ = "triages"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Signos vitales
    bp_systolic = Column(Integer, nullable=True)
    bp_diastolic = Column(Integer, nullable=True)
    heart_rate = Column(Integer, nullable=True)
    temperature = Column(Float, nullable=True)
    oxygen_saturation = Column(Float, nullable=True)
    respiratory_rate = Column(Integer, nullable=True)
    weight = Column(Float, nullable=True)
    height = Column(Float, nullable=True)
    pain_scale = Column(Integer, nullable=True)

    # Síntomas y evaluación clínica
    main_symptoms = Column(Text, nullable=False)
    symptom_duration = Column(String(100), nullable=True)
    symptom_history = Column(Text, nullable=True)

    # Resultado IA
    urgency_level = Column(Enum(UrgencyLevel), nullable=False)
    ai_suggested_conduct = Column(Text, nullable=True)
    ai_differential_diagnosis = Column(JSON, nullable=True)
    ai_reasoning = Column(Text, nullable=True)
    ai_confidence = Column(Float, nullable=True)
    ai_raw_response = Column(Text, nullable=True)

    # Estado del triaje
    status = Column(Enum(TriageStatus), default=TriageStatus.pendiente)
    actual_conduct = Column(Text, nullable=True)
    attending_physician = Column(String(150), nullable=True)
    discharge_notes = Column(Text, nullable=True)

    # Sincronización HCE
    hce_synced = Column(Boolean, default=False)
    hce_sync_at = Column(DateTime(timezone=True), nullable=True)
    hce_encounter_id = Column(String(50), nullable=True)

    # Notificaciones
    alert_sent = Column(Boolean, default=False)
    alert_sent_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    patient = relationship("Patient", back_populates="triajes")
    user = relationship("User", back_populates="triajes")
