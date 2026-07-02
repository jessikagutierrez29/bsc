"""
Pruebas del registro de seguimientos.

Verifica que se guarden valores y resultados calculados.
"""

from datetime import date
from decimal import Decimal

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from app.models import Base
from app.models.area import Area
from app.models.enums import UserRole
from app.models.followup_submission import FollowupSubmission
from app.models.followup_variable_value import FollowupVariableValue
from app.models.indicator import Indicator
from app.models.indicator_followup_period import IndicatorFollowupPeriod
from app.models.indicator_result import IndicatorResult
from app.models.indicator_type import IndicatorType
from app.models.indicator_variable import IndicatorVariable
from app.models.key_result import KeyResult
from app.models.objective import Objective
from app.models.periodicity import Periodicity
from app.models.perspective import Perspective
from app.models.strategic_period import StrategicPeriod
from app.models.user import User
from app.models.variable_type import VariableType
from app.services.followup_service import followup_service


def test_create_submission_calculates_and_saves_result() -> None:
    """
    Registra un seguimiento completo y valida el resultado.
    """
    engine = create_engine("sqlite+pysqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        _create_base_data(db)

        response = followup_service.create_submission(
            db=db,
            followup_period_id=1,
            submitted_by=1,
            values={
                "colaboradores_retirados": 10,
                "colaboradores_contratados": 50,
            },
        )

        assert response.followup_id == 1
        assert response.submission_id == 1
        assert response.version == 1
        assert response.result == Decimal("20.0")

        submission = db.get(FollowupSubmission, response.submission_id)
        result = db.scalar(select(IndicatorResult).where(IndicatorResult.followup_period_id == 1))
        values = db.scalars(select(FollowupVariableValue).where(FollowupVariableValue.submission_id == 1)).all()

        assert submission is not None
        assert submission.calculated_result == Decimal("20.0000")
        assert result is not None
        assert result.calculated_value == Decimal("20.0000")
        assert len(values) == 2


def _create_base_data(db: Session) -> None:
    """
    Crea los datos minimos para probar un seguimiento.
    """
    db.add(Area(id=1, name="Calidad"))
    db.add(User(id=1, area_id=1, name="Admin", email="admin@test.com", password="test", role=UserRole.QUALITY))
    db.add(StrategicPeriod(id=1, name="2026", year=2026))
    db.add(Perspective(id=1, strategic_period_id=1, name="Talento"))
    db.add(Objective(id=1, perspective_id=1, title="Mejorar talento"))
    db.add(KeyResult(id=1, objective_id=1, title="Reducir rotacion"))
    db.add(IndicatorType(id=1, name="PERCENTAGE"))
    db.add(Periodicity(id=1, name="MONTHLY", days_interval=30))
    db.add(VariableType(id=1, name="DECIMAL"))
    db.add(
        Indicator(
            id=1,
            key_result_id=1,
            assigned_user_id=1,
            name="Rotacion de Personal",
            formula_expression="(colaboradores_retirados / colaboradores_contratados) * 100",
            target_value=Decimal("20"),
            indicator_type_id=1,
            periodicity_id=1,
        )
    )
    db.add(IndicatorVariable(id=1, indicator_id=1, code="colaboradores_retirados", name="Retirados", variable_type_id=1))
    db.add(
        IndicatorVariable(
            id=2,
            indicator_id=1,
            code="colaboradores_contratados",
            name="Contratados",
            variable_type_id=1,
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
    db.commit()
