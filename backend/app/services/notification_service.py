import httpx
import logging
from datetime import datetime

from app.core.config import settings
from app.services.email_service import send_medical_team_alert_email

logger = logging.getLogger(__name__)


async def _notify_n8n_critical_webhook(triage_data: dict) -> bool:
    """Webhook opcional a n8n (correos duplicados o integraciones si n8n está activo)."""
    try:
        payload = {
            "event": "triage_critical",
            "timestamp": datetime.utcnow().isoformat(),
            "triage_id": triage_data.get("id"),
            "patient_name": triage_data.get("patient_name"),
            "urgency_level": triage_data.get("urgency_level"),
            "main_symptoms": triage_data.get("main_symptoms"),
            "suggested_conduct": triage_data.get("suggested_conduct"),
            "vitals": {
                "bp": f"{triage_data.get('bp_systolic')}/{triage_data.get('bp_diastolic')}",
                "heart_rate": triage_data.get("heart_rate"),
                "temperature": triage_data.get("temperature"),
                "spo2": triage_data.get("oxygen_saturation"),
            },
            "attending_user": triage_data.get("attending_user"),
        }

        async with httpx.AsyncClient(timeout=12.0) as client:
            response = await client.post(
                settings.N8N_WEBHOOK_CRITICAL,
                json=payload,
                headers={"Content-Type": "application/json"},
            )
            logger.info("n8n critical webhook: %s", response.status_code)
            return response.status_code == 200
    except Exception as e:
        logger.warning("n8n critical webhook no disponible (opcional): %s", e)
        return False


async def notify_critical_triage(triage_data: dict) -> bool:
    """
    Alerta triaje alto/crítico: envío principal por SMTP al equipo médico.
    Si n8n está levantado, también se dispara el webhook (opcional).
    Retorna True si al menos el correo SMTP se envió correctamente.
    """
    email_ok = await send_medical_team_alert_email(triage_data)
    await _notify_n8n_critical_webhook(triage_data)
    if not email_ok:
        logger.warning(
            "Alerta triaje %s: correo SMTP no enviado (revisar SMTP_* y MEDICAL_TEAM_EMAILS)",
            triage_data.get("id"),
        )
    return email_ok


async def sync_with_hce(triage_data: dict) -> dict:
    """Sincroniza triaje con HCE via n8n"""
    try:
        payload = {
            "event": "hce_sync",
            "timestamp": datetime.utcnow().isoformat(),
            "triage_id": triage_data.get("id"),
            "patient": {
                "id": triage_data.get("patient_id"),
                "name": triage_data.get("patient_name"),
                "dni": triage_data.get("patient_dni"),
                "birth_date": triage_data.get("patient_birth_date"),
                "hce_id": triage_data.get("hce_id"),
            },
            "encounter": {
                "date": datetime.utcnow().isoformat(),
                "type": "urgencias",
                "urgency_level": triage_data.get("urgency_level"),
                "main_symptoms": triage_data.get("main_symptoms"),
                "vital_signs": {
                    "bp_systolic": triage_data.get("bp_systolic"),
                    "bp_diastolic": triage_data.get("bp_diastolic"),
                    "heart_rate": triage_data.get("heart_rate"),
                    "temperature": triage_data.get("temperature"),
                    "oxygen_saturation": triage_data.get("oxygen_saturation"),
                    "respiratory_rate": triage_data.get("respiratory_rate"),
                },
                "ai_assessment": {
                    "urgency": triage_data.get("urgency_level"),
                    "conduct": triage_data.get("suggested_conduct"),
                    "differential": triage_data.get("differential_diagnosis"),
                    "confidence": triage_data.get("ai_confidence"),
                },
            }
        }
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                settings.N8N_WEBHOOK_HCE,
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            if response.status_code == 200:
                result = response.json()
                return {"success": True, "hce_encounter_id": result.get("encounter_id", "HCE-" + str(triage_data.get("id")))}
            return {"success": False, "error": f"HTTP {response.status_code}"}
    except Exception as e:
        logger.warning(f"HCE sync webhook failed (non-blocking): {e}")
        return {"success": False, "error": str(e)}


async def trigger_daily_report(report_data: dict) -> bool:
    """Dispara el reporte diario en n8n"""
    try:
        payload = {
            "event": "daily_report",
            "timestamp": datetime.utcnow().isoformat(),
            "report_date": report_data.get("date"),
            "summary": report_data,
        }
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                settings.N8N_WEBHOOK_DAILY,
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            return response.status_code == 200
    except Exception as e:
        logger.warning(f"Daily report webhook failed: {e}")
        return False
