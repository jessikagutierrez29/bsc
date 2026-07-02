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
from app.models.enums import FollowupPeriodStatus, StrategicPeriodStatus, UserRole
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
    assert len(pending) == 1
    assert pending[0].days_overdue >= 1


def _create_session() -> Session:
    """
    Crea una base en memoria para pruebas.
    """
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(bind=engine)
    return TestingSessionLocal()


def _create_dashboard_data(db: Session) -> None:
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
            status=FollowupPeriodStatus.PENDING,
        )
    )
    db.add(
        IndicatorResult(
            id=1,
            indicator_id=1,
            followup_period_id=1,
            latest_submission_id=1,
            calculated_value=Decimal("80"),
            compliance_percentage=Decimal("80"),
        )
    )
    db.commit()
