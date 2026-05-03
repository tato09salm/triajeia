"""
Inserta 7 pacientes de ejemplo (idempotente por DNI).
Uso: desde la carpeta backend →  python scripts/seed_7_patients.py
"""
from __future__ import annotations

import os
import sys
from datetime import datetime

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.getcwd())

from sqlalchemy.orm import Session  # noqa: E402

from app.core.database import SessionLocal  # noqa: E402
from app.models.user import Patient, Gender  # noqa: E402


SEED = [
    {
        "dni": "78202001",
        "full_name": "Rosa Elena Quispe Mamani",
        "birth_date": datetime(1988, 6, 12),
        "gender": Gender.femenino,
        "phone": "51988776601",
        "email": "rquispe@ejemplo.pe",
        "address": "Jr. Los Olivos 120, Trujillo",
        "blood_type": "O+",
        "allergies": "Penicilina",
        "chronic_conditions": "Asma leve",
    },
    {
        "dni": "78202002",
        "full_name": "Jorge Luis Paredes Ríos",
        "birth_date": datetime(1975, 11, 3),
        "gender": Gender.masculino,
        "phone": "51988776602",
        "email": "jparedes@ejemplo.pe",
        "address": "Av. Mansiche 450, Trujillo",
        "blood_type": "A+",
        "allergies": None,
        "chronic_conditions": "Hipertensión arterial",
    },
    {
        "dni": "78202003",
        "full_name": "María Fernanda Castro Díaz",
        "birth_date": datetime(1992, 1, 25),
        "gender": Gender.femenino,
        "phone": "51988776603",
        "email": "mcastro@ejemplo.pe",
        "address": "Calle Bolognesi 88, La Libertad",
        "blood_type": "B+",
        "allergies": "Mariscos",
        "chronic_conditions": None,
    },
    {
        "dni": "78202004",
        "full_name": "Pedro Antonio Vásquez Luna",
        "birth_date": datetime(1963, 9, 8),
        "gender": Gender.masculino,
        "phone": "51988776604",
        "email": None,
        "address": "Mz. C Lt. 15, El Porvenir",
        "blood_type": "AB+",
        "allergies": None,
        "chronic_conditions": "DM2, dislipidemia",
    },
    {
        "dni": "78202005",
        "full_name": "Ana Lucía Herrera Salazar",
        "birth_date": datetime(2001, 4, 17),
        "gender": Gender.femenino,
        "phone": "51988776605",
        "email": "aherrera@ejemplo.pe",
        "address": "Urbanización San Andrés Mz. A Lt. 3",
        "blood_type": "O-",
        "allergies": "Látex",
        "chronic_conditions": None,
    },
    {
        "dni": "78202006",
        "full_name": "Carlos Alberto Mendoza Ruiz",
        "birth_date": datetime(1980, 7, 30),
        "gender": Gender.masculino,
        "phone": "51988776606",
        "email": "cmendoza@ejemplo.pe",
        "address": "Av. Larco 2100, Trujillo",
        "blood_type": "A-",
        "allergies": None,
        "chronic_conditions": "EPOC leve",
    },
    {
        "dni": "78202007",
        "full_name": "Juliana Torres Vega",
        "birth_date": datetime(1996, 12, 5),
        "gender": Gender.femenino,
        "phone": "51988776607",
        "email": "jtorres@ejemplo.pe",
        "address": "Psje. Las Gardenias 45, Florencia de Mora",
        "blood_type": "B-",
        "allergies": "Ibuprofeno",
        "chronic_conditions": "Hipotiroidismo",
    },
]


def run(db: Session) -> tuple[int, int]:
    inserted = 0
    skipped = 0
    for row in SEED:
        exists = db.query(Patient).filter(Patient.dni == row["dni"]).first()
        if exists:
            skipped += 1
            continue
        p = Patient(**row)
        db.add(p)
        inserted += 1
    db.commit()
    return inserted, skipped


def main() -> int:
    db = SessionLocal()
    try:
        ins, sk = run(db)
        print(f"Pacientes insertados: {ins} | ya existían (omitidos): {sk}")
    except Exception as e:
        db.rollback()
        print("Error:", e, file=sys.stderr)
        return 1
    finally:
        db.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
