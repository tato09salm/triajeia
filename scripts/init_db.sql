-- Sistema Triaje Clínico IA - Inicialización de Base de Datos
-- PostgreSQL 16+

-- Crear base de datos n8n si no existe
SELECT 'CREATE DATABASE n8n_db OWNER postgres'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'n8n_db')\gexec

-- Configurar extensiones en triaje_ia
\c triaje_ia

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm"; -- Para búsqueda de texto

-- Índice de búsqueda en nombre de pacientes
-- (se crea después de que las tablas sean creadas por SQLAlchemy)

-- Función para calcular edad
CREATE OR REPLACE FUNCTION calculate_age(birth_date DATE)
RETURNS INTEGER AS $$
BEGIN
    RETURN DATE_PART('year', AGE(birth_date));
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- Vista estadísticas diarias
CREATE OR REPLACE VIEW daily_triage_summary AS
SELECT
    DATE(created_at) AS triage_date,
    COUNT(*) AS total_triages,
    COUNT(*) FILTER (WHERE urgency_level = 'critico') AS critical_count,
    COUNT(*) FILTER (WHERE urgency_level = 'alto') AS high_count,
    COUNT(*) FILTER (WHERE urgency_level = 'moderado') AS moderate_count,
    COUNT(*) FILTER (WHERE urgency_level = 'bajo') AS low_count,
    AVG(ai_confidence) AS avg_ai_confidence,
    COUNT(*) FILTER (WHERE hce_synced = true) AS hce_synced_count,
    COUNT(*) FILTER (WHERE alert_sent = true) AS alerts_sent
FROM triages
GROUP BY DATE(created_at)
ORDER BY triage_date DESC;

-- Comentarios de documentación
COMMENT ON TABLE triages IS 'Registro de triajes clínicos con evaluación IA';
COMMENT ON TABLE patients IS 'Registro de pacientes del sistema';
COMMENT ON TABLE users IS 'Usuarios del sistema (médicos, enfermeros, administrativos)';
