"""
Seed fixed catalogs required by indicator parametrization.

Run from the backend directory:
    python scripts/seed_default_indicator_catalogs.py
"""

from __future__ import annotations

import sys
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.exc import OperationalError

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.db.database import SessionLocal  # noqa: E402
from app.models import IndicatorType, Periodicity, VariableType  # noqa: E402


DEFAULT_PERIODICITIES = [
    {"name": "Mensual", "days_interval": 30},
    {"name": "Trimestral", "days_interval": 90},
    {"name": "Semestral", "days_interval": 180},
    {"name": "Anual", "days_interval": 365},
]

DEFAULT_INDICATOR_TYPES = ["Estratégico", "Específico"]

DEFAULT_VARIABLE_TYPES = ["Número", "Porcentaje", "Moneda", "Texto", "Fecha", "Booleano"]


def get_by_normalized_name(db, model, name: str):
    rows = db.scalars(select(model)).all()
    expected = normalize_name(name)
    return next((row for row in rows if normalize_name(row.name) == expected), None)


def normalize_name(value: str) -> str:
    return (
        value.lower()
        .replace("á", "a")
        .replace("é", "e")
        .replace("í", "i")
        .replace("ó", "o")
        .replace("ú", "u")
    )


def seed_default_indicator_catalogs() -> None:
    created: list[str] = []
    existing: list[str] = []

    with SessionLocal() as db:
        for item in DEFAULT_PERIODICITIES:
            periodicity = get_by_normalized_name(db, Periodicity, item["name"])
            if periodicity:
                if periodicity.name != item["name"]:
                    periodicity.name = item["name"]
                if periodicity.days_interval != item["days_interval"]:
                    periodicity.days_interval = item["days_interval"]
                existing.append(f"periodicity: {periodicity.name}")
                continue

            db.add(Periodicity(name=item["name"], days_interval=item["days_interval"]))
            created.append(f"periodicity: {item['name']}")

        for name in DEFAULT_INDICATOR_TYPES:
            indicator_type = get_by_normalized_name(db, IndicatorType, name)
            if indicator_type:
                if indicator_type.name != name:
                    indicator_type.name = name
                existing.append(f"indicator_type: {indicator_type.name}")
                continue

            db.add(IndicatorType(name=name))
            created.append(f"indicator_type: {name}")

        for name in DEFAULT_VARIABLE_TYPES:
            variable_type = get_by_normalized_name(db, VariableType, name)
            if variable_type:
                if variable_type.name != name:
                    variable_type.name = name
                existing.append(f"variable_type: {variable_type.name}")
                continue

            db.add(VariableType(name=name))
            created.append(f"variable_type: {name}")

        db.commit()

    print("Default indicator catalogs seed completed.")
    if created:
        print("Created:")
        for item in created:
            print(f"  - {item}")
    if existing:
        print("Already existed:")
        for item in existing:
            print(f"  - {item}")


if __name__ == "__main__":
    try:
        seed_default_indicator_catalogs()
    except OperationalError as exc:
        raise SystemExit(
            "Could not connect to the configured PostgreSQL database. "
            "Review backend/.env DATABASE_URL before running this seed."
        ) from exc
