"""
Prueba de envío SMTP (Gmail). Uso desde la carpeta backend:
  python scripts/test_smtp_send.py

Lee credenciales de .env (SMTP_USER, SMTP_PASSWORD, SMTP_FROM, SMTP_HOST, SMTP_PORT).
"""
from __future__ import annotations

import os
import smtplib
import sys
from email.mime.text import MIMEText
from pathlib import Path

# Cargar backend/.env antes de importar settings
os.chdir(Path(__file__).resolve().parents[1])
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dotenv import load_dotenv

load_dotenv()

from app.core.config import settings  # noqa: E402


def main() -> int:
    to_addr = "salopezma@unitru.edu.pe"
    body = "esta es una prueba de conexion de la clinica IA"
    subject = "Prueba de conexión — CLINICA Triaje IA"

    if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
        print("ERROR: SMTP_USER o SMTP_PASSWORD vacíos en .env", file=sys.stderr)
        return 1

    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = settings.SMTP_FROM or settings.SMTP_USER
    msg["To"] = to_addr

    print(f"Conectando a {settings.SMTP_HOST}:{settings.SMTP_PORT}...")
    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=30) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
    except smtplib.SMTPAuthenticationError as e:
        print("ERROR de autenticación SMTP (revisa contraseña de aplicación Gmail):", e, file=sys.stderr)
        return 2
    except OSError as e:
        print("ERROR de red o conexión:", e, file=sys.stderr)
        return 3
    except smtplib.SMTPException as e:
        print("ERROR SMTP:", e, file=sys.stderr)
        return 4

    print(f"OK: correo enviado de {settings.SMTP_USER} a {to_addr}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
