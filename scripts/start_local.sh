#!/bin/bash
# ═══════════════════════════════════════════════════════════════════
# Sistema Triaje Clínico IA - Script de Instalación Local
# ═══════════════════════════════════════════════════════════════════

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m'

echo ""
echo -e "${CYAN}${BOLD}"
echo "  ╔══════════════════════════════════════════════════╗"
echo "  ║     SISTEMA TRIAJE CLÍNICO IA - INSTALADOR      ║"
echo "  ║            Versión 1.0.0 | Producción           ║"
echo "  ╚══════════════════════════════════════════════════╝"
echo -e "${NC}"

# ── CHECK PREREQUISITES ──────────────────────────────────────────────────────
echo -e "${BLUE}[1/6] Verificando prerequisitos...${NC}"

command -v python3 >/dev/null 2>&1 || { echo -e "${RED}❌ Python 3 requerido${NC}"; exit 1; }
command -v pip3 >/dev/null 2>&1 || { echo -e "${RED}❌ pip3 requerido${NC}"; exit 1; }
command -v node >/dev/null 2>&1 || { echo -e "${RED}❌ Node.js requerido${NC}"; exit 1; }
command -v npm >/dev/null 2>&1 || { echo -e "${RED}❌ npm requerido${NC}"; exit 1; }
command -v psql >/dev/null 2>&1 || echo -e "${YELLOW}⚠  psql no encontrado (asegúrese que PostgreSQL está corriendo)${NC}"

echo -e "${GREEN}✓ Prerequisitos verificados${NC}"

# ── SETUP ENVIRONMENT ────────────────────────────────────────────────────────
echo ""
echo -e "${BLUE}[2/6] Configurando variables de entorno...${NC}"

if [ ! -f backend/.env ]; then
    cp backend/.env.example backend/.env 2>/dev/null || echo "  Usando .env existente"
fi

# Prompt for API key
if grep -q "your-anthropic-api-key-here" backend/.env; then
    echo -e "${YELLOW}  ⚠  ANTHROPIC_API_KEY no configurada${NC}"
    read -p "  Ingrese su Anthropic API Key (o Enter para omitir): " api_key
    if [ ! -z "$api_key" ]; then
        sed -i "s/your-anthropic-api-key-here/$api_key/" backend/.env
        echo -e "${GREEN}  ✓ API Key configurada${NC}"
    else
        echo -e "${YELLOW}  ⚠  Sistema usará evaluación por reglas (sin IA)${NC}"
    fi
fi

echo -e "${GREEN}✓ Entorno configurado${NC}"

# ── BACKEND SETUP ────────────────────────────────────────────────────────────
echo ""
echo -e "${BLUE}[3/6] Instalando dependencias del backend...${NC}"

cd backend
python3 -m venv venv 2>/dev/null || true
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate 2>/dev/null || true
pip install -r requirements.txt -q
echo -e "${GREEN}✓ Backend instalado${NC}"
cd ..

# ── DATABASE SETUP ───────────────────────────────────────────────────────────
echo ""
echo -e "${BLUE}[4/6] Configurando base de datos...${NC}"

echo "  Intentando crear base de datos 'triaje_ia'..."
psql -U postgres -c "CREATE DATABASE triaje_ia;" 2>/dev/null && \
    echo -e "${GREEN}  ✓ Base de datos creada${NC}" || \
    echo -e "${YELLOW}  ⚠  Base de datos ya existe o error de conexión${NC}"

echo -e "${GREEN}✓ Base de datos lista${NC}"

# ── FRONTEND SETUP ───────────────────────────────────────────────────────────
echo ""
echo -e "${BLUE}[5/6] Instalando dependencias del frontend...${NC}"

cd frontend
npm install --legacy-peer-deps --silent
echo -e "${GREEN}✓ Frontend instalado${NC}"
cd ..

# ── START SERVICES ───────────────────────────────────────────────────────────
echo ""
echo -e "${BLUE}[6/6] Iniciando servicios...${NC}"
echo ""
echo -e "${YELLOW}  Iniciando backend en background (puerto 8000)...${NC}"
cd backend
source venv/bin/activate 2>/dev/null || true
nohup uvicorn main:app --host 0.0.0.0 --port 8000 --reload > ../logs/backend.log 2>&1 &
BACKEND_PID=$!
echo $BACKEND_PID > ../logs/backend.pid
echo -e "${GREEN}  ✓ Backend iniciado (PID: $BACKEND_PID)${NC}"
cd ..

sleep 3

echo -e "${YELLOW}  Iniciando frontend en background (puerto 3000)...${NC}"
cd frontend
mkdir -p ../logs
nohup npm start > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!
echo $FRONTEND_PID > ../logs/frontend.pid
echo -e "${GREEN}  ✓ Frontend iniciado (PID: $FRONTEND_PID)${NC}"
cd ..

echo ""
echo -e "${CYAN}${BOLD}"
echo "  ╔══════════════════════════════════════════════════╗"
echo "  ║              ✅ SISTEMA INICIADO                ║"
echo "  ╠══════════════════════════════════════════════════╣"
echo "  ║  Dashboard React:  http://localhost:3000         ║"
echo "  ║  API Backend:      http://localhost:8000         ║"
echo "  ║  API Docs:         http://localhost:8000/api/docs║"
echo "  ╠══════════════════════════════════════════════════╣"
echo "  ║  Usuario: admin  │  Contraseña: admin123         ║"
echo "  ╚══════════════════════════════════════════════════╝"
echo -e "${NC}"
echo -e "${YELLOW}  Logs: ./logs/backend.log y ./logs/frontend.log${NC}"
echo -e "${YELLOW}  Para detener: kill \$(cat logs/backend.pid logs/frontend.pid)${NC}"
echo ""
