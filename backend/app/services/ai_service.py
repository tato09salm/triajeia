import json
import unicodedata
import anthropic
from typing import Optional
from app.core.config import settings
from app.schemas.schemas import AIResult, VitalSigns
from app.models.user import UrgencyLevel
import logging

logger = logging.getLogger(__name__)

client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)


def _normalize_urgency_token(raw: str) -> str:
    s = "".join(
        c
        for c in unicodedata.normalize("NFD", raw.lower().strip())
        if unicodedata.category(c) != "Mn"
    )
    return s


TRIAGE_SYSTEM_PROMPT = """Eres un sistema experto de triaje clínico de emergencias médicas. 
Tu función es evaluar signos vitales y síntomas para determinar el nivel de urgencia y proporcionar 
recomendaciones clínicas basadas en evidencia.

NIVELES DE URGENCIA (Escala Manchester adaptada):
- CRÍTICO (rojo): Riesgo inmediato de vida. Atención en < 0 minutos.
- ALTO (naranja): Riesgo potencial de vida. Atención en < 10 minutos.  
- MODERADO (amarillo): Urgente pero estable. Atención en < 30 minutos.
- BAJO (verde): No urgente. Atención en < 120 minutos.

PARÁMETROS DE SIGNOS VITALES DE REFERENCIA:
- PA sistólica: normal 90-140 mmHg. Crítico: <70 o >220
- FC: normal 60-100 lpm. Crítico: <40 o >150
- Temperatura: normal 36-37.5°C. Crítico: <35 o >40
- SatO2: normal >95%. Crítico: <85%
- FR: normal 12-20 rpm. Crítico: <8 o >30

RESPONDE ÚNICAMENTE en formato JSON válido con esta estructura exacta:
{
  "urgency_level": "critico|alto|moderado|bajo",
  "suggested_conduct": "Descripción detallada de la conducta médica recomendada",
  "differential_diagnosis": ["diagnóstico 1", "diagnóstico 2", "diagnóstico 3"],
  "reasoning": "Explicación clínica del razonamiento diagnóstico",
  "confidence": 0.85,
  "alert_required": true|false
}

NO incluyas texto adicional, solo el JSON."""


def build_clinical_context(
    symptoms: str,
    vitals: VitalSigns,
    patient_age: Optional[int] = None,
    patient_gender: Optional[str] = None,
    allergies: Optional[str] = None,
    chronic_conditions: Optional[str] = None,
    symptom_duration: Optional[str] = None,
    symptom_history: Optional[str] = None
) -> str:
    context_parts = ["=== DATOS DEL PACIENTE ==="]
    
    if patient_age:
        context_parts.append(f"Edad: {patient_age} años")
    if patient_gender:
        context_parts.append(f"Género: {patient_gender}")
    if allergies:
        context_parts.append(f"Alergias conocidas: {allergies}")
    if chronic_conditions:
        context_parts.append(f"Condiciones crónicas: {chronic_conditions}")
    
    context_parts.append("\n=== SIGNOS VITALES ===")
    if vitals.bp_systolic and vitals.bp_diastolic:
        context_parts.append(f"Presión arterial: {vitals.bp_systolic}/{vitals.bp_diastolic} mmHg")
    if vitals.heart_rate:
        context_parts.append(f"Frecuencia cardíaca: {vitals.heart_rate} lpm")
    if vitals.temperature:
        context_parts.append(f"Temperatura: {vitals.temperature}°C")
    if vitals.oxygen_saturation:
        context_parts.append(f"Saturación O2: {vitals.oxygen_saturation}%")
    if vitals.respiratory_rate:
        context_parts.append(f"Frecuencia respiratoria: {vitals.respiratory_rate} rpm")
    if vitals.pain_scale is not None:
        context_parts.append(f"Escala de dolor: {vitals.pain_scale}/10")
    if vitals.weight and vitals.height:
        bmi = vitals.weight / ((vitals.height/100) ** 2)
        context_parts.append(f"IMC: {bmi:.1f} (peso: {vitals.weight}kg, talla: {vitals.height}cm)")
    
    context_parts.append(f"\n=== MOTIVO DE CONSULTA ===")
    context_parts.append(f"Síntomas principales: {symptoms}")
    if symptom_duration:
        context_parts.append(f"Duración de síntomas: {symptom_duration}")
    if symptom_history:
        context_parts.append(f"Historia del síntoma: {symptom_history}")
    
    return "\n".join(context_parts)


async def evaluate_triage_with_ai(
    symptoms: str,
    vitals: VitalSigns,
    patient_age: Optional[int] = None,
    patient_gender: Optional[str] = None,
    allergies: Optional[str] = None,
    chronic_conditions: Optional[str] = None,
    symptom_duration: Optional[str] = None,
    symptom_history: Optional[str] = None
) -> tuple[AIResult, str]:
    """
    Returns (AIResult, raw_response_str)
    """
    clinical_context = build_clinical_context(
        symptoms=symptoms,
        vitals=vitals,
        patient_age=patient_age,
        patient_gender=patient_gender,
        allergies=allergies,
        chronic_conditions=chronic_conditions,
        symptom_duration=symptom_duration,
        symptom_history=symptom_history
    )
    
    raw_response = ""
    try:
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            system=TRIAGE_SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": f"Evalúa el siguiente caso clínico:\n\n{clinical_context}"}
            ]
        )
        
        raw_response = message.content[0].text
        logger.info(f"AI raw response: {raw_response}")
        
        # Parse JSON response
        ai_data = json.loads(raw_response)
        urgency_token = _normalize_urgency_token(str(ai_data["urgency_level"]))
        
        result = AIResult(
            urgency_level=UrgencyLevel(urgency_token),
            suggested_conduct=ai_data["suggested_conduct"],
            differential_diagnosis=ai_data["differential_diagnosis"],
            reasoning=ai_data["reasoning"],
            confidence=float(ai_data["confidence"]),
            alert_required=bool(ai_data["alert_required"])
        )
        
        return result, raw_response
        
    except json.JSONDecodeError as e:
        logger.error(f"Error parsing AI JSON: {e}. Raw: {raw_response}")
        # Fallback con evaluación por reglas
        return _rule_based_fallback(vitals, symptoms), raw_response
    except Exception as e:
        logger.error(f"AI evaluation error: {e}")
        return _rule_based_fallback(vitals, symptoms), str(e)


def _rule_based_fallback(vitals: VitalSigns, symptoms: str) -> AIResult:
    """Evaluación por reglas cuando la IA no está disponible"""
    urgency = UrgencyLevel.moderado
    alert = False
    reasons = []
    
    # Reglas críticas
    if vitals.oxygen_saturation and vitals.oxygen_saturation < 85:
        urgency = UrgencyLevel.critico
        alert = True
        reasons.append("SatO2 crítica")
    elif vitals.heart_rate and (vitals.heart_rate < 40 or vitals.heart_rate > 150):
        urgency = UrgencyLevel.critico
        alert = True
        reasons.append("FC crítica")
    elif vitals.bp_systolic and vitals.bp_systolic < 80:
        urgency = UrgencyLevel.critico
        alert = True
        reasons.append("Hipotensión severa")
    elif vitals.temperature and vitals.temperature > 40:
        urgency = UrgencyLevel.alto
        alert = True
        reasons.append("Fiebre alta")
    
    # Keywords críticos en síntomas
    critical_keywords = ["dolor pecho", "dificultad respirar", "pérdida conciencia", 
                        "convulsion", "hemorragia", "trauma craneal", "no responde"]
    for kw in critical_keywords:
        if kw.lower() in symptoms.lower():
            urgency = UrgencyLevel.critico
            alert = True
            reasons.append(f"Síntoma crítico: {kw}")
            break
    
    return AIResult(
        urgency_level=urgency,
        suggested_conduct="[Evaluación automática por reglas - verificar con médico] " + 
                         "Evaluación clínica inmediata requerida.",
        differential_diagnosis=["Requiere evaluación médica presencial"],
        reasoning=f"Evaluación automática basada en reglas. Factores: {', '.join(reasons) if reasons else 'ninguno crítico identificado'}",
        confidence=0.5,
        alert_required=alert
    )
