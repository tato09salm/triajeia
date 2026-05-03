# Sistema de Triaje Clínico Asistido por IA
## Documentación Técnica Completa — v1.0.0

---

## 📋 Tabla de Contenidos

1. [Arquitectura del Sistema](#arquitectura)
2. [Requisitos del Sistema](#requisitos)
3. [Instalación Local](#instalacion-local)
4. [Despliegue con Docker](#despliegue-docker)
5. [Configuración](#configuracion)
6. [API REST — Referencia](#api-rest)
7. [Flujos n8n](#flujos-n8n)
8. [Integración HCE](#integracion-hce)
9. [Seguridad](#seguridad)
10. [Usuarios y Credenciales](#usuarios)
11. [Estructura del Proyecto](#estructura)
12. [Troubleshooting](#troubleshooting)

---

## 1. Arquitectura del Sistema {#arquitectura}

```
┌─────────────────────────────────────────────────────────────────┐
│                    NGINX Reverse Proxy :80                       │
└─────────┬──────────────────┬───────────────────┬───────────────┘
          │                  │                   │
    ┌─────▼──────┐   ┌───────▼──────┐   ┌───────▼──────┐
    │  React SPA │   │ FastAPI :8000│   │   n8n :5678  │
    │   :3000    │   │  (Backend)   │   │ (Automations)│
    └─────┬──────┘   └──────┬───────┘   └──────┬───────┘
          │                 │                   │
          │          ┌──────▼──────┐            │
          │          │ PostgreSQL  │◄───────────┘
          │          │   :5432     │
          │          │ triaje_ia   │
          │          └─────────────┘
          │
          │   ┌─────────────────┐    ┌──────────────────┐
          └──►│  Claude AI API  │    │   HCE Mock :8001 │
              │  (Anthropic)    │    │  (HL7/FHIR)      │
              └─────────────────┘    └──────────────────┘
```

### Stack Tecnológico

| Capa | Tecnología | Versión |
|------|-----------|---------|
| Frontend | React + Recharts | 18.x |
| Backend | FastAPI + SQLAlchemy | 0.111 / 2.0 |
| Base de Datos | PostgreSQL | 16 |
| IA | Claude claude-sonnet-4-20250514 (Anthropic) | API v1 |
| Automatización | n8n | Latest |
| Cache | Redis | 7 |
| Proxy | Nginx | Alpine |
| Contenedores | Docker + Compose | 3.9 |

---

## 2. Requisitos del Sistema {#requisitos}

### Mínimos (Desarrollo)
- CPU: 2 cores
- RAM: 4 GB
- Disco: 10 GB
- SO: Ubuntu 20+, macOS 12+, Windows 11 + WSL2

### Recomendados (Producción)
- CPU: 4 cores
- RAM: 8 GB
- Disco: 50 GB SSD
- SO: Ubuntu 22.04 LTS

### Software Requerido
- Python 3.11+
- Node.js 20+
- PostgreSQL 16
- Docker 24+ y Docker Compose (para despliegue containerizado)
- Redis 7+ (incluido en Docker Compose)

---

## 3. Instalación Local {#instalacion-local}

### Paso 1: Clonar y preparar
```bash
cd triaje-clinico
cp backend/.env.example backend/.env
```

### Paso 2: Configurar variables de entorno
Editar `backend/.env`:
```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=triaje_ia
DB_USER=postgres
DB_PASSWORD=sa
ANTHROPIC_API_KEY=sk-ant-...   # ← Tu API key de Anthropic
```

### Paso 3: Crear base de datos
```bash
psql -U postgres -c "CREATE DATABASE triaje_ia;"
```

### Paso 4: Instalar y arrancar backend
```bash
cd backend
python3 -m venv venv
source venv/bin/activate          # Linux/Mac
# venv\Scripts\activate           # Windows
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

El backend crea las tablas y el usuario admin automáticamente al iniciar.

### Paso 5: Instalar y arrancar frontend
```bash
cd frontend
npm install --legacy-peer-deps
npm start                          # Puerto 3000
```

### Paso 6 (Opcional): Instalar n8n local
```bash
npm install -g n8n
 
# Importar workflows desde n8n-workflows/
```

---

## 4. Despliegue con Docker {#despliegue-docker}

```bash
# 1. Copiar y configurar variables
cp backend/.env .env
# Editar .env con tu ANTHROPIC_API_KEY

# 2. Levantar todos los servicios
docker compose up -d

# 3. Ver logs
docker compose logs -f backend

# 4. Verificar estado
docker compose ps
```

### URLs post-despliegue
| Servicio | URL |
|----------|-----|
| Frontend React | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| Documentación API | http://localhost:8000/api/docs |
| n8n Workflows | http://localhost:5678 |
| HCE Mock | http://localhost:8001 |
| Nginx (todo) | http://localhost:80 |

---

## 5. Configuración {#configuracion}

### Variables de Entorno Críticas

| Variable | Descripción | Ejemplo |
|----------|-------------|---------|
| `ANTHROPIC_API_KEY` | API Key de Claude AI | `sk-ant-api03-...` |
| `SECRET_KEY` | Clave JWT (cambiar en prod) | `supersecret-prod-key` |
| `DB_PASSWORD` | Contraseña PostgreSQL | `sa` |
| `SMTP_USER` | Usuario SMTP (Gmail del emisor) | `thutato09.2003@gmail.com` |
| `SMTP_PASSWORD` | Contraseña de aplicación Gmail (16 caracteres) | (no commitear) |
| `SMTP_FROM` | Remitente visible | `CLINICA Triaje IA <thutato09.2003@gmail.com>` |
| `N8N_WEBHOOK_CRITICAL` | URL webhook alerta crítica | `http://n8n:5678/webhook/triage-critical` |

### Obtener API Key de Anthropic
1. Ir a https://console.anthropic.com
2. Settings → API Keys → Create Key
3. Copiar la key y pegarla en `ANTHROPIC_API_KEY`

---

## 6. API REST — Referencia {#api-rest}

Base URL: `http://localhost:8000/api`
Documentación interactiva: `http://localhost:8000/api/docs`

### Autenticación
```bash
# Login
curl -X POST http://localhost:8000/api/auth/token \
  -F "username=admin" -F "password=admin123"

# Respuesta
{ "access_token": "eyJ...", "token_type": "bearer", "user": {...} }

# Usar el token
curl -H "Authorization: Bearer eyJ..." http://localhost:8000/api/patients
```

### Endpoints Principales

#### Pacientes
```
GET    /api/patients            Listar (query: q, skip, limit)
POST   /api/patients            Crear paciente
GET    /api/patients/{id}       Obtener por ID
PUT    /api/patients/{id}       Actualizar
```

#### Triajes
```
POST   /api/triages             Crear triaje (evalúa con IA)
GET    /api/triages             Listar (filtros: urgency_level, status, date_from, date_to)
GET    /api/triages/{id}        Obtener triaje
PATCH  /api/triages/{id}        Actualizar estado
```

#### Estadísticas
```
GET    /api/stats/operational   Stats del día (param: target_date)
GET    /api/stats/management    Stats históricas (param: months)
```

#### Reportes
```
POST   /api/reports/pdf         Generar PDF (body: report_type, date_from, date_to)
```

### Ejemplo: Crear Triaje
```bash
curl -X POST http://localhost:8000/api/triages \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": 1,
    "main_symptoms": "Dolor torácico opresivo irradiado a brazo izquierdo, diaforesis",
    "symptom_duration": "2 horas",
    "vitals": {
      "bp_systolic": 160,
      "bp_diastolic": 100,
      "heart_rate": 98,
      "temperature": 37.2,
      "oxygen_saturation": 94,
      "pain_scale": 8
    }
  }'
```

### Respuesta del Triaje con IA
```json
{
  "id": 42,
  "urgency_level": "alto",
  "ai_suggested_conduct": "Evaluación cardiológica urgente...",
  "ai_differential_diagnosis": ["SCA", "Angina inestable", "TEP"],
  "ai_confidence": 0.87,
  "alert_sent": true,
  "hce_synced": true,
  "hce_encounter_id": "HCE-A7B2C3D4"
}
```

---

## 7. Flujos n8n {#flujos-n8n}

### Importar Workflows
1. Abrir n8n: http://localhost:5678
2. Settings → Workflows → Import
3. Importar archivos desde `n8n-workflows/`

### Workflow 1: Alerta Crítica (`01_alerta_critica.json`)
- **Trigger:** POST `/webhook/triage-critical`
- **Lógica:** Si urgencia = crítico → email inmediato con todos los datos
- **Destino:** Equipo médico + jefe de urgencias

### Workflow 2: Sincronización HCE (`02_hce_sync.json`)
- **Trigger:** POST `/webhook/hce-sync`
- **Lógica:** Transforma a formato HL7/FHIR y envía a HCE
- **Responde:** `{ encounter_id, success }`

### Workflow 3: Reporte Diario (`03_reporte_diario.json`)
- **Trigger:** Cron `0 8 * * *` (08:00 todos los días)
- **Lógica:** Consulta API de stats → genera HTML → envía email
- **Destino:** Director, jefe de urgencias, calidad

### Credenciales n8n
- **Usuario:** admin
- **Contraseña:** n8n_admin_2024

---

## 8. Integración HCE {#integracion-hce}

El sistema envía datos en formato compatible con **HL7 FHIR R4** vía n8n.

### Estructura FHIR enviada
```json
{
  "resourceType": "Encounter",
  "status": "finished",
  "class": { "code": "EMER", "display": "emergency" },
  "subject": { "reference": "Patient/123" },
  "reasonCode": [{ "text": "síntomas..." }],
  "extension": [
    { "url": ".../triage-urgency", "valueString": "alto" },
    { "url": ".../ai-assessment", "valueString": "{...}" }
  ]
}
```

### Para conectar HCE real
1. Editar `HCE_API_URL` en `.env`
2. Configurar `HCE_API_KEY`
3. Adaptar el nodo "Transformar a FHIR" en n8n según el schema de tu HCE

---

## 9. Seguridad {#seguridad}

- **Autenticación:** JWT con expiración configurable (default: 8h)
- **Contraseñas:** Bcrypt con salt rounds
- **CORS:** Restringido a orígenes configurados
- **Rate limiting:** 60 req/min por IP (Nginx)
- **HTTPS:** Configurar certificados SSL en Nginx para producción

### Para producción, cambiar:
```env
SECRET_KEY=genera-con-openssl-rand-hex-32
ACCESS_TOKEN_EXPIRE_MINUTES=60
APP_ENV=production
```

---

## 10. Usuarios y Credenciales {#usuarios}

| Usuario | Contraseña | Rol |
|---------|-----------|-----|
| `admin` | `admin123` | Administrador |
| `dr_garcia` | `medico123` | Médico |
| `enf_lopez` | `enfermero123` | Enfermero |

Cambiar contraseñas en producción vía API:
```bash
PATCH /api/users/{id}  body: { "password": "nueva_contraseña" }
```

---

## 11. Estructura del Proyecto {#estructura}

```
triaje-clinico/
├── backend/
│   ├── app/
│   │   ├── api/routes.py          # Todos los endpoints REST
│   │   ├── core/
│   │   │   ├── config.py          # Configuración centralizada
│   │   │   ├── database.py        # Conexión SQLAlchemy
│   │   │   └── security.py        # JWT + bcrypt
│   │   ├── models/user.py         # Modelos ORM (User, Patient, Triage)
│   │   ├── schemas/schemas.py     # Pydantic schemas
│   │   └── services/
│   │       ├── ai_service.py      # Integración Claude AI
│   │       ├── notification_service.py  # Webhooks n8n
│   │       └── pdf_service.py     # Generación de reportes PDF
│   ├── main.py                    # Entrada FastAPI
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── App.js                 # Router + AuthContext
│   │   ├── services/api.js        # Cliente HTTP centralizado
│   │   └── pages/
│   │       ├── LoginPage.js
│   │       ├── DashboardLayout.js # Sidebar + topbar
│   │       ├── OperationalDashboard.js
│   │       ├── ManagementDashboard.js
│   │       ├── TriagePage.js      # Formulario triaje + resultado IA
│   │       ├── PatientsPage.js
│   │       ├── TriageHistoryPage.js
│   │       └── ReportsPage.js
│   └── Dockerfile
├── n8n-workflows/
│   ├── 01_alerta_critica.json
│   ├── 02_hce_sync.json
│   └── 03_reporte_diario.json
├── nginx/nginx.conf
├── scripts/
│   ├── init_db.sql
│   └── start_local.sh
├── docker-compose.yml
└── docs/TECHNICAL.md
```

---

## 12. Troubleshooting {#troubleshooting}

### Backend no conecta a PostgreSQL
```bash
# Verificar que PostgreSQL corre
pg_isready -h localhost -U postgres

# Crear BD manualmente
psql -U postgres -c "CREATE DATABASE triaje_ia;"
```

### Error de CORS en el frontend
Asegúrese que `ALLOWED_ORIGINS` en `.env` incluye `http://localhost:3000`.

### IA no responde / fallback por reglas
- Verificar que `ANTHROPIC_API_KEY` está correctamente configurada
- El sistema tiene un fallback automático por reglas clínicas si la IA falla
- Ver logs: `docker compose logs backend | grep "AI"`

### n8n webhooks no reciben datos
- Verificar que n8n corre en puerto 5678
- En Docker: el backend usa `http://n8n:5678`, localmente usa `http://localhost:5678`
- Actualizar `N8N_WEBHOOK_*` en `.env`

### PDF no se genera
```bash
# Instalar dependencias de ReportLab si falta Pillow
pip install Pillow reportlab --break-system-packages
```

---

## Contacto y Soporte

Sistema desarrollado para entornos hospitalarios con estándares de calidad clínica.
Para soporte técnico, revisar logs en `./logs/` o ejecutar `docker compose logs`.

**Versión:** 1.0.0 | **Licencia:** MIT | **Año:** 2024

---

## 13. Ejecución local: entorno virtual, backend y frontend {#ejecucion-local-completa}

Ejecute desde la **raíz del repositorio** `triaje-clinico` (o adapte las rutas `cd`). Requiere PostgreSQL según `backend/.env` y Node.js para el frontend.

### Windows (PowerShell)

**Si el entorno virtual aún no existe** (solo la primera vez), en la carpeta `backend`:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Terminal 1 — Backend (activar venv y arrancar API)**

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
alembic upgrade head
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

- API: `http://localhost:8000` · Swagger: `http://localhost:8000/api/docs`

**Terminal 2 — Frontend**

```powershell
cd frontend
npm install
npm start
```

- App en el navegador: `http://localhost:3000` (al compilar, `react-scripts` suele abrir el navegador solo).

Si `Activate.ps1` falla por política de ejecución: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` (una vez).

Si el **puerto 8000 o 3000** está ocupado, cierre el proceso que lo usa o cambie el puerto en Uvicorn / en la configuración del frontend antes de volver a ejecutar.

### Linux / macOS (bash)

**Crear venv (solo la primera vez):**

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Terminal 1 — Backend**

```bash
cd backend
source .venv/bin/activate
alembic upgrade head
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 — Frontend**

```bash
cd frontend
npm install
npm start
```

### Credenciales por defecto (tras el primer arranque del backend)

| Usuario      | Contraseña     |
|-------------|----------------|
| `admin`     | `admin123`     |
| `dr_garcia` | `medico123`    |
| `enf_lopez` | `enfermero123` |

-----------------------------------------
cd backend
.venv\Scripts\activate
