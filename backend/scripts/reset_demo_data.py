"""
Reset local demo data while preserving the minimum catalogs required to test the app.

Run from the backend directory:
    python scripts/reset_demo_data.py
"""

from __future__ import annotations

import sys
from pathlib import Path
from urllib.parse import urlparse

from sqlalchemy import delete, select, text
from sqlalchemy.exc import OperationalError

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.config import get_settings  # noqa: E402
from app.db.database import SessionLocal  # noqa: E402
from app.models import Area, Perspective, StrategicPeriod, User  # noqa: E402
from app.models.enums import StrategicPeriodStatus  # noqa: E402
from scripts.create_demo_users import DEMO_USERS, create_demo_users  # noqa: E402
from scripts.seed_default_indicator_catalogs import seed_default_indicator_catalogs  # noqa: E402


TRANSACTIONAL_TABLES = [
    "audit_logs",
    "notifications",
    "alerts",
    "evidences",
    "followup_variable_values",
    "indicator_results",
    "followup_submissions",
    "indicator_followup_periods",
    "strategic_action_updates",
    "strategic_actions",
    "resource_gaps",
    "resources",
    "indicator_variables",
    "indicators",
    "key_results",
    "objectives",
    "perspectives",
    "strategic_periods",
]

DEFAULT_AREAS = [
    ("Comercial", "Area comercial base para pruebas."),
    ("Juridica", "Area juridica base para pruebas."),
    ("Sistemas", "Area de sistemas base para pruebas."),
]

DEFAULT_STRATEGIC_PERIOD = {
    "name": "Periodo estratégico base 2026",
    "year": 2026,
    "status": StrategicPeriodStatus.ACTIVE,
}

DEFAULT_PERSPECTIVE = {
    "name": "Perspectiva base",
    "description": "Perspectiva técnica mínima para pruebas locales.",
}


def describe_database() -> str:
    parsed = urlparse(get_settings().DATABASE_URL.replace("+psycopg", ""))
    return f"{parsed.scheme}://{parsed.hostname}:{parsed.port}/{parsed.path.lstrip('/')}"


def truncate_transactional_tables() -> None:
    joined_tables = ", ".join(TRANSACTIONAL_TABLES)
    with SessionLocal() as db:
        db.execute(text(f"TRUNCATE TABLE {joined_tables} RESTART IDENTITY CASCADE"))
        db.commit()


def cleanup_users() -> None:
    demo_emails = [user["email"] for user in DEMO_USERS]
    with SessionLocal() as db:
        db.execute(delete(User).where(User.email.not_in(demo_emails)))
        db.commit()


def ensure_areas() -> None:
    with SessionLocal() as db:
        existing_names = {row.name for row in db.scalars(select(Area)).all()}
        created = False
        for name, description in DEFAULT_AREAS:
            if name in existing_names:
                continue
            db.add(Area(name=name, description=description, is_active=True))
            created = True
        if created:
            db.commit()


def ensure_strategic_base() -> None:
    with SessionLocal() as db:
        period = db.scalar(
            select(StrategicPeriod).where(StrategicPeriod.name == DEFAULT_STRATEGIC_PERIOD["name"])
        )
        if not period:
            period = StrategicPeriod(**DEFAULT_STRATEGIC_PERIOD)
            db.add(period)
            db.flush()
        else:
            period.year = DEFAULT_STRATEGIC_PERIOD["year"]
            period.status = DEFAULT_STRATEGIC_PERIOD["status"]

        perspective = db.scalar(
            select(Perspective).where(
                Perspective.strategic_period_id == period.id,
                Perspective.name == DEFAULT_PERSPECTIVE["name"],
            )
        )
        if not perspective:
            db.add(
                Perspective(
                    strategic_period_id=period.id,
                    name=DEFAULT_PERSPECTIVE["name"],
                    description=DEFAULT_PERSPECTIVE["description"],
                )
            )
        else:
            perspective.description = DEFAULT_PERSPECTIVE["description"]

        db.commit()


def print_counts() -> None:
    with SessionLocal() as db:
        counts = {
            "areas": db.scalar(text("SELECT COUNT(*) FROM areas")),
            "users": db.scalar(text("SELECT COUNT(*) FROM users")),
            "strategic_periods": db.scalar(text("SELECT COUNT(*) FROM strategic_periods")),
            "perspectives": db.scalar(text("SELECT COUNT(*) FROM perspectives")),
            "objectives": db.scalar(text("SELECT COUNT(*) FROM objectives")),
            "key_results": db.scalar(text("SELECT COUNT(*) FROM key_results")),
            "indicators": db.scalar(text("SELECT COUNT(*) FROM indicators")),
            "followup_submissions": db.scalar(text("SELECT COUNT(*) FROM followup_submissions")),
            "indicator_results": db.scalar(text("SELECT COUNT(*) FROM indicator_results")),
            "notifications": db.scalar(text("SELECT COUNT(*) FROM notifications")),
            "audit_logs": db.scalar(text("SELECT COUNT(*) FROM audit_logs")),
        }

    print("Remaining rows after reset:")
    for table_name, total in counts.items():
        print(f"  - {table_name}: {total}")


def reset_demo_data() -> None:
    print(f"Active database: {describe_database()}")
    truncate_transactional_tables()
    cleanup_users()
    seed_default_indicator_catalogs()
    ensure_areas()
    create_demo_users()
    ensure_strategic_base()
    print_counts()


if __name__ == "__main__":
    try:
        reset_demo_data()
    except OperationalError as exc:
        raise SystemExit(
            "Could not connect to the configured PostgreSQL database. "
            "Review backend/.env DATABASE_URL or local PostgreSQL availability before running this reset."
        ) from exc
