from pydantic import model_validator
from pydantic_settings import BaseSettings
from typing import List, Optional
from urllib.parse import quote_plus
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    # DB
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "triaje_ia"
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "sa"
    DATABASE_URL: Optional[str] = None

    # Seguridad
    SECRET_KEY: str = "supersecretkey-triaje-clinico-2024"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480

    # IA
    ANTHROPIC_API_KEY: str = ""

    # n8n
    N8N_WEBHOOK_CRITICAL: str = "http://localhost:5678/webhook/triage-critical"
    N8N_WEBHOOK_HCE: str = "http://localhost:5678/webhook/hce-sync"
    N8N_WEBHOOK_DAILY: str = "http://localhost:5678/webhook/daily-report"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # App
    APP_ENV: str = "development"
    FRONTEND_URL: str = "http://localhost:3000"
    STREAMLIT_URL: str = "http://localhost:8501"

    # Email (Gmail: usar contraseña de aplicación, no la contraseña de la cuenta)
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = "CLINICA Triaje IA <thutato09.2003@gmail.com>"
    # Destinatarios alertas triaje alto/crítico (coma separada)
    MEDICAL_TEAM_EMAILS: str = (
        "salopezma@unitru.edu.pe,gdrojasvi@unitru.edu.pe,"
        "requezadaro@unitru.edu.pe,dalucanoni@unitru.edu.pe"
    )

    # HCE
    HCE_API_URL: str = "http://localhost:8001/api/hce"
    HCE_API_KEY: str = "hce-api-key-simulado"

    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:8501"

    @property
    def allowed_origins_list(self) -> List[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",")]

    @model_validator(mode="after")
    def build_database_url(self) -> "Settings":
        if not self.DATABASE_URL:
            user = quote_plus(self.DB_USER)
            password = quote_plus(self.DB_PASSWORD)
            object.__setattr__(
                self,
                "DATABASE_URL",
                f"postgresql://{user}:{password}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}",
            )
        return self

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
