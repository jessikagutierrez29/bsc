"""
Seed the fixed variable type catalog used by indicator parametrization.

Run from the backend directory:
    python scripts/seed_default_variable_types.py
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
from app.models import VariableType  # noqa: E402


DEFAULT_VARIABLE_TYPES = ["Número", "Porcentaje", "Moneda", "Texto", "Fecha", "Booleano"]


def seed_default_variable_types() -> None:
    created: list[str] = []
    existing: list[str] = []

    with SessionLocal() as db:
        for name in DEFAULT_VARIABLE_TYPES:
            variable_type = db.scalar(select(VariableType).where(VariableType.name == name))
            if variable_type:
                existing.append(name)
                continue

            db.add(VariableType(name=name))
            created.append(name)

        db.commit()

    print("Default variable type seed completed.")
    if created:
        print("Created:")
        for name in created:
            print(f"  - {name}")
    if existing:
        print("Already existed:")
        for name in existing:
            print(f"  - {name}")


if __name__ == "__main__":
    try:
        seed_default_variable_types()
    except OperationalError as exc:
        raise SystemExit(
            "Could not connect to the configured PostgreSQL database. "
            "Review backend/.env DATABASE_URL before running this seed."
        ) from exc
