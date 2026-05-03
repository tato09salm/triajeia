from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from contextlib import asynccontextmanager
import logging

from app.core.config import settings
from app.core.database import engine, SessionLocal, Base
from app.api.routes import router
from app.core.security import get_password_hash

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_db():
    """Initialize DB tables and seed default admin user"""
    from app.models.user import Patient, Triage  # noqa: F401 — register metadata

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        from app.models.user import User, UserRole
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin_user = User(
                username="admin",
                email="admin@hospital.com",
                full_name="Administrador del Sistema",
                role=UserRole.admin,
                hashed_password=get_password_hash("admin123"),
                is_active=True
            )
            db.add(admin_user)
            
            # Seed some test users
            test_users = [
                User(username="dr_garcia", email="garcia@hospital.com",
                     full_name="Dr. Carlos García", role=UserRole.medico,
                     hashed_password=get_password_hash("medico123"), is_active=True),
                User(username="enf_lopez", email="lopez@hospital.com",
                     full_name="Enf. María López", role=UserRole.enfermero,
                     hashed_password=get_password_hash("enfermero123"), is_active=True),
            ]
            for u in test_users:
                db.add(u)
            
            db.commit()
            logger.info("✅ Database initialized with default users")
    except Exception:
        logger.exception("DB init error")
        db.rollback()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🏥 Sistema Triaje IA - Iniciando...")
    init_db()
    logger.info(f"✅ Backend listo en http://0.0.0.0:{8000}")
    yield
    logger.info("👋 Sistema Triaje IA - Cerrando...")


app = FastAPI(
    title="Sistema Triaje Clínico IA",
    description="""
    ## 🏥 Sistema de Triaje Clínico Asistido por Inteligencia Artificial
    
    API REST completa para gestión de triajes clínicos con evaluación IA, 
    integración HCE y notificaciones automáticas.
    
    ### Funcionalidades:
    - **Autenticación JWT** - Control de acceso por roles
    - **Gestión de Pacientes** - CRUD completo con historial
    - **Triaje con IA** - Evaluación automática con Claude AI
    - **Estadísticas** - Dashboards operacional y de gestión
    - **Reportes PDF** - Generación automática
    - **Integración n8n** - Webhooks para alertas y HCE
    """,
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    lifespan=lifespan
)

# Middleware
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(router, prefix="/api")


@app.get("/", tags=["Health"])
async def root():
    return {
        "service": "Sistema Triaje Clínico IA",
        "version": "1.0.0",
        "status": "online",
        "docs": "/api/docs"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    from app.core.database import engine
    try:
        with engine.connect() as conn:
            conn.execute(__import__("sqlalchemy").text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {e}"
    
    return {
        "status": "healthy",
        "database": db_status,
        "timestamp": __import__("datetime").datetime.utcnow().isoformat()
    }
