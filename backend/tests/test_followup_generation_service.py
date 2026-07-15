"""
Pruebas de generacion de seguimientos.

Verifica que los indicadores creen sus periodos automaticamente.
"""

from datetime import date
from decimal import Decimal

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from app.models import Base
from app.models.area import Area
from app.models.enums import UserRole
from app.models.indicator_followup_period import IndicatorFollowupPeriod
from app.models.indicator_type import IndicatorType
from app.models.key_result import KeyResult
from app.models.objective import Objective
from app.models.periodicity import Periodicity
from app.models.perspective import Perspective
from app.models.strategic_period import StrategicPeriod
from app.models.user import User
from app.schemas.indicator import IndicatorCreate
from app.services.followup_generation_service import followup_generation_service
from app.services.indicator_service import indicator_service


def test_monthly_indicator_generates_12_followups() -> None:
    """
    Crea un indicador mensual y valida sus 12 seguimientos.
    """
    db = _create_session()
    _create_base_data(db)

    indicator = indicator_service.create(db, _indicator_in(periodicity_id=3))

    followups = _get_followups(db, indicator.id)
    assert len(followups) == 12
    assert followups[0].period_name == "Enero 2026"
    assert followups[-1].period_name == "Diciembre 2026"


def test_quarterly_indicator_generates_4_followups() -> None:
    """
    Crea un indicador trimestral y valida sus 4 seguimientos.
    """
    db = _create_session()
    _create_base_data(db)

    indicator = indicator_service.create(db, _indicator_in(periodicity_id=5))

    followups = _get_followups(db, indicator.id)
    assert len(followups) == 4
    assert [item.period_name for item in followups] == ["T1 2026", "T2 2026", "T3 2026", "T4 2026"]


def test_generation_does_not_duplicate_followups() -> None:
    """
    Evita crear seguimientos duplicados.
    """
    db = _create_session()
    _create_base_data(db)

    indicator = indicator_service.create(db, _indicator_in(periodicity_id=3))
    followup_generation_service.generate_followups_for_indicator(db, indicator)
    db.commit()

    followups = _get_followups(db, indicator.id)
    assert len(followups) == 12


def test_indicator_applies_period_targets_to_generated_followups() -> None:
    """
    Guarda metas por periodo sobre los seguimientos generados.
    """
    db = _create_session()
    _create_base_data(db)

    indicator = indicator_service.create(
        db,
        IndicatorCreate(
            **_indicator_in(periodicity_id=3).model_dump(exclude={"period_targets"}),
            period_targets=[
                {
                    "period_name": "Enero 2026",
                    "period_start": date(2026, 1, 1),
                    "period_end": date(2026, 1, 31),
                    "target_value": Decimal("10"),
                },
                {
                    "period_name": "Febrero 2026",
                    "period_start": date(2026, 2, 1),
                    "period_end": date(2026, 2, 28),
                    "target_value": Decimal("12"),
                },
            ],
        ),
    )

    followups = _get_followups(db, indicator.id)
    assert followups[0].target_value == Decimal("10")
    assert followups[1].target_value == Decimal("12")
    assert followups[2].target_value is None


def _create_session() -> Session:
    """
    Crea una base en memoria para pruebas.
    """
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(bind=engine)
    return TestingSessionLocal()


def _create_base_data(db: Session) -> None:
    """
    Crea datos minimos para crear indicadores.
    """
    db.add(Area(id=1, name="Calidad"))
    db.add(User(id=1, area_id=1, name="Admin", email="admin@test.com", password="test", role=UserRole.QUALITY))
    db.add(StrategicPeriod(id=1, name="2026", year=2026))
    db.add(Perspective(id=1, strategic_period_id=1, name="Talento"))
    db.add(Objective(id=1, perspective_id=1, title="Mejorar talento"))
    db.add(KeyResult(id=1, objective_id=1, title="Reducir rotacion"))
    db.add(IndicatorType(id=1, name="PERCENTAGE"))
    db.add(Periodicity(id=3, name="MONTHLY", days_interval=30))
    db.add(Periodicity(id=5, name="QUARTERLY", days_interval=90))
    db.commit()


def _indicator_in(periodicity_id: int) -> IndicatorCreate:
    """
    Crea el schema usado para registrar un indicador.
    """
    return IndicatorCreate(
        key_result_id=1,
        assigned_user_id=1,
        name="Rotacion de Personal",
        formula_expression="(colaboradores_retirados / colaboradores_contratados) * 100",
        target_value=Decimal("20"),
        indicator_type_id=1,
        periodicity_id=periodicity_id,
        start_date=date(2026, 1, 1),
        end_date=date(2026, 12, 31),
    )


def _get_followups(db: Session, indicator_id: int) -> list[IndicatorFollowupPeriod]:
    """
    Obtiene los seguimientos del indicador.
    """
    statement = (
        select(IndicatorFollowupPeriod)
        .where(IndicatorFollowupPeriod.indicator_id == indicator_id)
        .order_by(IndicatorFollowupPeriod.period_start)
    )
    return list(db.scalars(statement).all())
