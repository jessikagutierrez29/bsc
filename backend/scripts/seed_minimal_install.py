"""
Seed the minimum configuration required to use the app after a local reset.

Run from the backend directory:
    .\.venv\Scripts\python.exe scripts/seed_minimal_install.py
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

from sqlalchemy import func, select, text
from sqlalchemy.exc import OperationalError

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.db.database import SessionLocal  # noqa: E402
from app.models import Area, Objective, Perspective, StrategicPeriod, User  # noqa: E402
from app.models.enums import StrategicPeriodStatus, UserRole  # noqa: E402
from app.schemas.auth import LoginRequest  # noqa: E402
from app.schemas.objective import ObjectiveCreate  # noqa: E402
from app.schemas.user import UserCreate  # noqa: E402
from app.services.auth_service import auth_service  # noqa: E402
from app.services.objective_service import objective_service  # noqa: E402
from app.services.user_service import user_service  # noqa: E402


ADMIN_EMAIL = "admin@bsc.local"
ADMIN_PASSWORD = "Admin123456!"
ADMIN_NAME = "Administrador Inicial"

BASE_AREAS = [
    ("Direccion General", "Area base para la administracion inicial del sistema."),
    ("Planeacion Estrategica", "Area base para parametrizacion y despliegue del BSC."),
    ("Operaciones", "Area base para futura asignacion de responsables."),
]

BASE_PERSPECTIVES = [
    ("Financiera", "Perspectiva financiera base del Balanced Scorecard."),
    ("Cliente", "Perspectiva de cliente base del Balanced Scorecard."),
    ("Procesos Internos", "Perspectiva de procesos internos base del Balanced Scorecard."),
    ("Aprendizaje y Crecimiento", "Perspectiva de aprendizaje y crecimiento base del Balanced Scorecard."),
]


def get_or_create_area(db, name: str, description: str) -> Area:
    area = db.scalar(select(Area).where(Area.name == name))
    if area is None:
        area = Area(name=name, description=description, is_active=True)
        db.add(area)
        db.commit()
        db.refresh(area)
        return area

    updated = False
    if area.description != description:
        area.description = description
        updated = True
    if not area.is_active:
        area.is_active = True
        updated = True
    if updated:
        db.commit()
        db.refresh(area)
    return area


def get_or_create_admin(db, admin_area_id: int) -> User:
    admin = db.scalar(select(User).where(User.email == ADMIN_EMAIL))
    if admin is None:
        return user_service.create(
            db,
            UserCreate(
                area_id=admin_area_id,
                name=ADMIN_NAME,
                email=ADMIN_EMAIL,
                password=ADMIN_PASSWORD,
                role=UserRole.MANAGEMENT,
                is_active=True,
            ),
        )

    update_required = False
    if admin.area_id != admin_area_id:
        admin.area_id = admin_area_id
        update_required = True
    if admin.name != ADMIN_NAME:
        admin.name = ADMIN_NAME
        update_required = True
    if admin.role != UserRole.MANAGEMENT:
        admin.role = UserRole.MANAGEMENT
        update_required = True
    if not admin.is_active:
        admin.is_active = True
        update_required = True

    if update_required:
        db.commit()
        db.refresh(admin)

    return admin


def get_or_create_strategic_period(db) -> StrategicPeriod:
    current_year = date.today().year
    period_name = f"Periodo estrategico inicial {current_year}"
    period = db.scalar(select(StrategicPeriod).where(StrategicPeriod.name == period_name))

    if period is None:
        period = StrategicPeriod(
            name=period_name,
            year=current_year,
            start_date=date(current_year, 1, 1),
            end_date=date(current_year, 12, 31),
            status=StrategicPeriodStatus.ACTIVE,
        )
        db.add(period)
        db.commit()
        db.refresh(period)
        return period

    updated = False
    if period.year != current_year:
        period.year = current_year
        updated = True
    if period.start_date != date(current_year, 1, 1):
        period.start_date = date(current_year, 1, 1)
        updated = True
    if period.end_date != date(current_year, 12, 31):
        period.end_date = date(current_year, 12, 31)
        updated = True
    if period.status != StrategicPeriodStatus.ACTIVE:
        period.status = StrategicPeriodStatus.ACTIVE
        updated = True
    if updated:
        db.commit()
        db.refresh(period)
    return period


def ensure_base_perspectives(db, strategic_period_id: int) -> list[Perspective]:
    created_or_found: list[Perspective] = []
    for name, description in BASE_PERSPECTIVES:
        perspective = db.scalar(
            select(Perspective).where(
                Perspective.strategic_period_id == strategic_period_id,
                Perspective.name == name,
            )
        )
        if perspective is None:
            perspective = Perspective(
                strategic_period_id=strategic_period_id,
                name=name,
                description=description,
            )
            db.add(perspective)
            db.commit()
            db.refresh(perspective)
        elif perspective.description != description:
            perspective.description = description
            db.commit()
            db.refresh(perspective)
        created_or_found.append(perspective)
    return created_or_found


def validate_login(db) -> None:
    auth_service.login(
        db,
        LoginRequest(email=ADMIN_EMAIL, password=ADMIN_PASSWORD),
    )


def validate_user_and_objective_creation(db, admin: User, perspective: Perspective) -> None:
    temp_user = user_service.create(
        db,
        UserCreate(
            area_id=admin.area_id,
            name="Temporal Leader Validation",
            email="temp-leader-validation@bsc.local",
            password="Temp123456!",
            role=UserRole.LEADER,
            is_active=True,
        ),
    )

    objective = objective_service.create(
        db,
        ObjectiveCreate(
            perspective_id=perspective.id,
            responsible_user_id=temp_user.id,
            area_id=admin.area_id,
            title="Objetivo temporal de validacion",
            description="Registro temporal para validar precondiciones del sistema.",
            status="BORRADOR",
            start_date=date.today(),
            end_date=date.today(),
        ),
    )

    db.delete(objective)
    db.delete(temp_user)
    db.commit()


def collect_counts(db) -> dict[str, int]:
    tables = [
        "objectives",
        "key_results",
        "indicators",
        "indicator_variables",
        "indicator_followup_periods",
        "followup_submissions",
        "indicator_results",
        "evidences",
        "alerts",
        "audit_logs",
        "strategic_actions",
        "strategic_action_updates",
        "resources",
        "resource_gaps",
    ]
    return {
        table: db.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar_one()
        for table in tables
    }


def collect_catalog_counts(db) -> dict[str, int]:
    return {
        "periodicities": db.execute(text("SELECT COUNT(*) FROM periodicities")).scalar_one(),
        "indicator_types": db.execute(text("SELECT COUNT(*) FROM indicator_types")).scalar_one(),
        "variable_types": db.execute(text("SELECT COUNT(*) FROM variable_types")).scalar_one(),
        "users": db.scalar(select(func.count(User.id))) or 0,
        "areas": db.scalar(select(func.count(Area.id))) or 0,
        "strategic_periods": db.scalar(select(func.count(StrategicPeriod.id))) or 0,
        "perspectives": db.scalar(select(func.count(Perspective.id))) or 0,
    }


def seed_minimal_install() -> dict[str, object]:
    with SessionLocal() as db:
        areas = [get_or_create_area(db, name, description) for name, description in BASE_AREAS]
        admin = get_or_create_admin(db, areas[0].id)
        strategic_period = get_or_create_strategic_period(db)
        perspectives = ensure_base_perspectives(db, strategic_period.id)
        validate_login(db)
        validate_user_and_objective_creation(db, admin, perspectives[0])
        operational_counts = collect_counts(db)
        catalog_counts = collect_catalog_counts(db)
        area_names = [area.name for area in areas]
        perspective_names = [perspective.name for perspective in perspectives]
        strategic_period_name = strategic_period.name

    return {
        "admin_email": ADMIN_EMAIL,
        "admin_password": ADMIN_PASSWORD,
        "areas": area_names,
        "perspectives": perspective_names,
        "strategic_period": strategic_period_name,
        "catalog_counts": catalog_counts,
        "operational_counts": operational_counts,
    }


def print_summary(summary: dict[str, object]) -> None:
    print("Minimal install seed completed.")
    print(f"Admin user: {summary['admin_email']}")
    print(f"Temporary password: {summary['admin_password']}")
    print("Areas:")
    for area_name in summary["areas"]:
        print(f"  - {area_name}")
    print("Perspectives:")
    for perspective_name in summary["perspectives"]:
        print(f"  - {perspective_name}")
    print(f"Strategic period: {summary['strategic_period']}")
    print("Catalogs:")
    for name, total in summary["catalog_counts"].items():
        print(f"  - {name}: {total}")
    print("Operational data:")
    for name, total in summary["operational_counts"].items():
        print(f"  - {name}: {total}")


if __name__ == "__main__":
    try:
        print_summary(seed_minimal_install())
    except OperationalError as exc:
        raise SystemExit(
            "Could not connect to the configured PostgreSQL database. "
            "Review backend/.env DATABASE_URL or local PostgreSQL availability before running this seed."
        ) from exc
