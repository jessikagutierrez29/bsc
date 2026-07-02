"""
Pruebas de preparacion para la arquitectura Objective -> KeyResult -> Indicator.
"""

from datetime import date, datetime, timezone
from decimal import Decimal

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.models import Base
from app.models.area import Area
from app.models.enums import UserRole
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
from app.services.bsc_compliance_service import bsc_compliance_service
from app.services.bsc_hierarchy_service import bsc_hierarchy_service


def test_objective_key_result_indicator_hierarchy_and_compliance() -> None:
    db = _create_session()
    _create_bsc_data(db)

    tree = bsc_hierarchy_service.get_objective_tree(db, 1)
    key_result_compliance = bsc_compliance_service.calculate_key_result_compliance(db, 1)
    objective_compliance = bsc_compliance_service.calculate_objective_compliance(db, 1)

    assert tree is not None
    assert tree["id"] == 1
    assert tree["status"] == "ACTIVE"
    assert tree["start_date"] == date(2026, 1, 1)
    assert tree["end_date"] == date(2026, 12, 31)
    assert len(tree["key_results"]) == 1
    assert tree["key_results"][0]["weight_percentage"] == Decimal("40.00")
    assert len(tree["key_results"][0]["indicators"]) == 2
    assert [indicator["name"] for indicator in tree["key_results"][0]["indicators"]] == [
        "Cumplimiento comercial",
        "Calidad comercial",
    ]
    assert key_result_compliance == Decimal("85.0000")
    assert objective_compliance == Decimal("85.0000")


def test_compliance_returns_none_without_results() -> None:
    db = _create_session()
    _create_bsc_data(db, with_results=False)

    assert bsc_compliance_service.calculate_key_result_compliance(db, 1) is None
    assert bsc_compliance_service.calculate_objective_compliance(db, 1) is None


def _create_session() -> Session:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(bind=engine)
    return TestingSessionLocal()


def _create_bsc_data(db: Session, with_results: bool = True) -> None:
    db.add(Area(id=1, name="Calidad"))
    db.add(User(id=1, area_id=1, name="Lider", email="lider@test.com", password="test", role=UserRole.LEADER))
    db.add(StrategicPeriod(id=1, name="2026", year=2026))
    db.add(Perspective(id=1, strategic_period_id=1, name="Cliente"))
    db.add(
        Objective(
            id=1,
            perspective_id=1,
            title="Incrementar satisfaccion del cliente",
            status="ACTIVE",
            start_date=date(2026, 1, 1),
            end_date=date(2026, 12, 31),
        )
    )
    db.add(
        KeyResult(
            id=1,
            objective_id=1,
            title="Elevar desempeno comercial",
            target_date=date(2026, 12, 31),
            weight_percentage=Decimal("40.00"),
        )
    )
    db.add(IndicatorType(id=1, name="PERCENTAGE"))
    db.add(Periodicity(id=1, name="MONTHLY", days_interval=30))
    db.add(
        Indicator(
            id=1,
            key_result_id=1,
            assigned_user_id=1,
            name="Cumplimiento comercial",
            formula_expression="ventas / meta * 100",
            target_value=Decimal("100"),
            indicator_type_id=1,
            periodicity_id=1,
        )
    )
    db.add(
        Indicator(
            id=2,
            key_result_id=1,
            assigned_user_id=1,
            name="Calidad comercial",
            formula_expression="casos_ok / casos * 100",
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
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31),
            due_date=date(2026, 2, 5),
        )
    )
    db.add(
        IndicatorFollowupPeriod(
            id=2,
            indicator_id=2,
            period_name="Enero",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31),
            due_date=date(2026, 2, 5),
        )
    )

    if with_results:
        db.add(
            IndicatorResult(
                id=1,
                indicator_id=1,
                followup_period_id=1,
                latest_submission_id=1,
                calculated_value=Decimal("80"),
                compliance_percentage=Decimal("80.0000"),
                updated_at=datetime(2026, 2, 5, tzinfo=timezone.utc),
            )
        )
        db.add(
            IndicatorResult(
                id=2,
                indicator_id=2,
                followup_period_id=2,
                latest_submission_id=2,
                calculated_value=Decimal("90"),
                compliance_percentage=Decimal("90.0000"),
                updated_at=datetime(2026, 2, 5, tzinfo=timezone.utc),
            )
        )

    db.commit()
