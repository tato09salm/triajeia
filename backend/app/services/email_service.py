"""Envío de alertas por SMTP (Gmail) al equipo médico — no depende de n8n."""
from __future__ import annotations

import asyncio
import html
import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from app.core.config import settings

logger = logging.getLogger(__name__)


def _esc(value: object) -> str:
    if value is None:
        return ""
    return html.escape(str(value), quote=True)


def _build_alert_html(triage_data: dict) -> tuple[str, str]:
    level = (triage_data.get("urgency_level") or "").lower()
    is_crit = level == "critico"
    title = "ALERTA TRIAJE CRÍTICO" if is_crit else "Triaje de alta urgencia"
    color = "#D32F2F" if is_crit else "#F57C00"

    vitals = triage_data.get("vitals") or {}
    if isinstance(vitals, dict) and vitals:
        vrows = "".join(
            f"<tr><td style='padding:8px;border-bottom:1px solid #eee'>{_esc(k)}</td>"
            f"<td style='padding:8px;border-bottom:1px solid #eee'>{_esc(v)}</td></tr>"
            for k, v in vitals.items()
            if v is not None
        )
    else:
        vrows = (
            f"<tr><td style='padding:8px;border-bottom:1px solid #eee'>PA</td>"
            f"<td style='padding:8px;border-bottom:1px solid #eee'>"
            f"{_esc(triage_data.get('bp_systolic'))}/{_esc(triage_data.get('bp_diastolic'))} mmHg</td></tr>"
            f"<tr><td style='padding:8px;border-bottom:1px solid #eee'>FC</td>"
            f"<td style='padding:8px;border-bottom:1px solid #eee'>{_esc(triage_data.get('heart_rate'))} lpm</td></tr>"
            f"<tr><td style='padding:8px;border-bottom:1px solid #eee'>Temp</td>"
            f"<td style='padding:8px;border-bottom:1px solid #eee'>{_esc(triage_data.get('temperature'))} °C</td></tr>"
            f"<tr><td style='padding:8px'>SatO2</td><td style='padding:8px'>"
            f"{_esc(triage_data.get('oxygen_saturation'))} %</td></tr>"
        )

    body_html = f"""<!DOCTYPE html><html><body style="font-family:Arial,sans-serif;background:#f5f5f5;padding:20px">
<div style="max-width:600px;margin:0 auto;background:white;border-radius:8px;overflow:hidden;box-shadow:0 2px 10px rgba(0,0,0,0.1)">
  <div style="background:{color};padding:20px;color:white">
    <h1 style="margin:0;font-size:20px">{title}</h1>
    <p style="margin:8px 0 0;opacity:0.95">Nivel: <strong>{_esc(level).upper() or "—"}</strong></p>
  </div>
  <div style="padding:24px">
    <p><strong>Paciente:</strong> {_esc(triage_data.get("patient_name"))}<br>
    <strong>Triaje ID:</strong> #{_esc(triage_data.get("id"))}<br>
    <strong>Profesional:</strong> {_esc(triage_data.get("attending_user"))}</p>
    <h3 style="color:#333">Síntomas</h3>
    <p style="background:#f9f9f9;padding:12px;border-radius:4px;color:#333">{_esc(triage_data.get("main_symptoms"))}</p>
    <h3 style="color:#333">Signos vitales / datos</h3>
    <table style="width:100%;border-collapse:collapse;font-size:14px">
      <tr style="background:#f0f0f0"><th style="padding:8px;text-align:left">Parámetro</th>
      <th style="padding:8px;text-align:left">Valor</th></tr>{vrows}
    </table>
    <h3 style="color:#333;margin-top:16px">Conducta sugerida (IA)</h3>
    <p style="background:#e8f5e9;padding:12px;border-radius:4px;border-left:4px solid #388E3C;color:#1b5e20">
      {_esc(triage_data.get("suggested_conduct"))}</p>
  </div>
  <div style="background:#f5f5f5;padding:12px;text-align:center;color:#999;font-size:12px">
    CLINICA Triaje IA — notificación automática
  </div>
</div></body></html>"""

    subject = (
        f"[CRÍTICO] Triaje #{triage_data.get('id')} — {triage_data.get('patient_name')}"
        if is_crit
        else f"[ALTO] Triaje #{triage_data.get('id')} — {triage_data.get('patient_name')}"
    )
    return subject, body_html


def _send_alert_sync(to_addrs: list[str], subject: str, html_body: str) -> None:
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = (settings.SMTP_FROM or settings.SMTP_USER).strip('"')
    msg["To"] = ", ".join(to_addrs)
    plain = "Alerta de triaje. Abra el mensaje en HTML para ver el detalle."
    msg.attach(MIMEText(plain, "plain", "utf-8"))
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    with smtplib.SMTP(settings.SMTP_HOST, int(settings.SMTP_PORT), timeout=45) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.sendmail(settings.SMTP_USER, to_addrs, msg.as_string())


async def send_medical_team_alert_email(triage_data: dict) -> bool:
    """
    Envía correo al equipo médico (MEDICAL_TEAM_EMAILS).
    Retorna True si el envío SMTP fue correcto.
    """
    if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
        logger.warning("SMTP_USER/SMTP_PASSWORD no configurados; no se envía correo de alerta.")
        return False

    recipients = [
        e.strip()
        for e in settings.MEDICAL_TEAM_EMAILS.split(",")
        if e.strip()
    ]
    if not recipients:
        logger.warning("MEDICAL_TEAM_EMAILS vacío; no hay destinatarios de alerta.")
        return False

    subject, html_body = _build_alert_html(triage_data)

    try:
        await asyncio.to_thread(_send_alert_sync, recipients, subject, html_body)
    except smtplib.SMTPAuthenticationError as e:
        logger.error("SMTP autenticación fallida: %s", e)
        return False
    except OSError as e:
        logger.error("SMTP red/conexión: %s", e)
        return False
    except smtplib.SMTPException as e:
        logger.error("SMTP error: %s", e)
        return False
    except Exception:
        logger.exception("Error inesperado enviando alerta por correo")
        return False

    logger.info("Alerta triaje enviada por SMTP a: %s", ", ".join(recipients))
    return True
