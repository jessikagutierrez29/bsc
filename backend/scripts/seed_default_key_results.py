"""
Seed the fixed KR catalog used by the frontend.

Run from the backend directory:
    python scripts/seed_default_key_results.py

The key_results table requires objective_id, so this script creates a minimal
functional BSC period/perspective/objective container only when no objective exists.
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.exc import OperationalError

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.db.database import SessionLocal  # noqa: E402
from app.models import KeyResult, Objective, Perspective, StrategicPeriod  # noqa: E402
from app.models.enums import StrategicPeriodStatus  # noqa: E402


DEFAULT_KR_TITLES = ["KR 1", "KR 2", "KR 3", "KR 4", "KR 5"]
DEFAULT_BSC_PERSPECTIVES = ["Financiera", "Clientes", "Procesos Internos", "Aprendizaje y Crecimiento"]


def get_or_create_objective(db) -> Objective:
    objective = db.scalar(select(Objective).order_by(Objective.id))
    if objective:
        return objective

    period = StrategicPeriod(
        name="Periodo estrategico inicial",
        year=date.today().year,
        start_date=None,
        end_date=None,
        status=StrategicPeriodStatus.ACTIVE,
    )
    db.add(period)
    db.flush()

    perspectives = []
    for name in DEFAULT_BSC_PERSPECTIVES:
        perspective = Perspective(
            strategic_period_id=period.id,
            name=name,
            description=None,
        )
        db.add(perspective)
        perspectives.append(perspective)
    db.flush()

    objective = Objective(
        perspective_id=perspectives[0].id,
        title="Objetivo estrategico inicial",
        description=None,
    )
    db.add(objective)
    db.flush()
    return objective


def seed_default_key_results() -> None:
    created: list[str] = []
    existing: list[str] = []

    with SessionLocal() as db:
        objective = get_or_create_objective(db)

        for title in DEFAULT_KR_TITLES:
            key_result = db.scalar(select(KeyResult).where(KeyResult.title == title))
            if key_result:
                existing.append(title)
                continue

            db.add(
                KeyResult(
                    objective_id=objective.id,
                    title=title,
                    description=None,
                    target_date=None,
                )
            )
            created.append(title)

        db.commit()

    print("Default KR seed completed.")
    if created:
        print("Created:")
        for title in created:
            print(f"  - {title}")
    if existing:
        print("Already existed:")
        for title in existing:
            print(f"  - {title}")


if __name__ == "__main__":
    try:
        seed_default_key_results()
    except OperationalError as exc:
        raise SystemExit(
            "Could not connect to the configured PostgreSQL database. "
            "Review backend/.env DATABASE_URL before running this seed."
        ) from exc
