"""
Pruebas del dashboard.

Verifica que el resumen y los pendientes se calculen bien.
"""

from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.models import Base
from app.models.area import Area
from app.models.enums import FollowupPeriodStatus, IndicatorTargetDirection, StrategicPeriodStatus, UserRole
from app.models.indicator import Indicator
from app.models.indicator_followup_period import IndicatorFollowupPeriod
from app.models.indicator_result import IndicatorResult
from app.models.indicator_type import IndicatorType
from app.models.key_result import KeyResult
from app.models.objective import Objective
from app.models.periodicity import Periodicity
from app.models.perspective import Perspective
from app.models.strategic_period import StrategicPeriod
from app.models.user import User
from app.services.dashboard_service import dashboard_service


def test_dashboard_summary_and_pending_followups() -> None:
    """
    Calcula resumen general y seguimientos pendientes.
    """
    db = _create_session()
    _create_dashboard_data(db)

    summary = dashboard_service.get_summary(db)
    pending = dashboard_service.get_pending_followups(db)

    assert summary.active_strategic_periods == 1
    assert summary.total_indicators == 1
    assert summary.total_followups == 1
    assert summary.pending_followups == 1
    assert summary.overdue_followups == 1
    assert summary.average_compliance == Decimal("80.0000")
    assert summary.overachieved_results == 1
    assert len(pending) == 1
    assert pending[0].days_overdue >= 1
    assert pending[0].period_target_value == Decimal("75")


def test_dashboard_top_performers_returns_podium() -> None:
    """
    Construye el podio con el mejor resultado disponible.
    """
    db = _create_session()
    _create_dashboard_data(db)

    rows = dashboard_service.get_top_performers(db, limit=3)

    assert len(rows) == 1
    assert rows[0].indicator_name == "Rotacion"
    assert rows[0].key_result_name == "Reducir rotacion"
    assert rows[0].objective_name == "Mejorar talento"
    assert rows[0].is_overachieved is True


def test_dashboard_marks_equal_to_target_indicator_below_target_when_value_differs() -> None:
    """
    Trata como incumplido un indicador de igualdad exacta cuando el resultado difiere.
    """
    db = _create_session()
    _create_dashboard_data(db, target_direction=IndicatorTargetDirection.EQUAL_TO_TARGET, result_value=Decimal("80"))

    indicator = db.get(Indicator, 1)

    assert indicator is not None
    assert dashboard_service._indicator_below_target(db, indicator) is True


def test_dashboard_accepts_equal_to_target_indicator_when_value_matches() -> None:
    """
    No marca desviacion cuando el resultado coincide exactamente con la meta.
    """
    db = _create_session()
    _create_dashboard_data(db, target_direction=IndicatorTargetDirection.EQUAL_TO_TARGET, result_value=Decimal("100"))

    indicator = db.get(Indicator, 1)

    assert indicator is not None
    assert dashboard_service._indicator_below_target(db, indicator) is False


def _create_session() -> Session:
    """
    Crea una base en memoria para pruebas.
    """
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(bind=engine)
    return TestingSessionLocal()


def _create_dashboard_data(
    db: Session,
    *,
    target_direction: IndicatorTargetDirection = IndicatorTargetDirection.GREATER_IS_BETTER,
    result_value: Decimal = Decimal("80"),
) -> None:
    """
    Crea datos minimos para probar el dashboard.
    """
    yesterday = date.today() - timedelta(days=1)

    db.add(Area(id=1, name="Calidad"))
    db.add(User(id=1, area_id=1, name="Lider", email="lider@test.com", password="test", role=UserRole.LEADER))
    db.add(StrategicPeriod(id=1, name="2026", year=2026, status=StrategicPeriodStatus.ACTIVE))
    db.add(Perspective(id=1, strategic_period_id=1, name="Talento"))
    db.add(Objective(id=1, perspective_id=1, title="Mejorar talento"))
    db.add(KeyResult(id=1, objective_id=1, title="Reducir rotacion"))
    db.add(IndicatorType(id=1, name="PERCENTAGE"))
    db.add(Periodicity(id=1, name="MONTHLY", days_interval=30))
    db.add(
        Indicator(
            id=1,
            key_result_id=1,
            assigned_user_id=1,
            name="Rotacion",
            formula_expression="a / b",
            target_value=Decimal("100"),
            indicator_type_id=1,
            periodicity_id=1,
            target_direction=target_direction,
        )
    )
    db.add(
        IndicatorFollowupPeriod(
            id=1,
            indicator_id=1,
            period_name="Enero",
            period_start=yesterday,
            period_end=yesterday,
            due_date=yesterday,
            target_value=Decimal("75"),
            status=FollowupPeriodStatus.PENDING,
        )
    )
    db.add(
        IndicatorResult(
            id=1,
            indicator_id=1,
            followup_period_id=1,
            latest_submission_id=1,
            calculated_value=result_value,
            compliance_percentage=Decimal("80"),
            target_value_used=Decimal("75"),
            is_overachieved=True,
        )
    )
    db.commit()
