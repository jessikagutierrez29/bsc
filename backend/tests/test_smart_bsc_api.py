"""
Pruebas de la API funcional SMART del BSC.
"""

from collections.abc import AsyncGenerator, Generator
from datetime import date, datetime, timezone
from decimal import Decimal

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps import get_db
from app.main import app
from app.models import Base
from app.models.area import Area
from app.models.evidence import Evidence
from app.models.enums import FollowupPeriodStatus, IndicatorResultStatus, UserRole
from app.models.followup_submission import FollowupSubmission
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


@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as session:
        _create_smart_bsc_data(session)
        yield session


@pytest.fixture
async def client(db_session: Session) -> AsyncGenerator[AsyncClient, None]:
    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.mark.anyio
async def test_list_smart_objectives_returns_tree(client: AsyncClient) -> None:
    response = await client.get("/api/v1/smart-bsc/objectives")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Incrementar satisfaccion"
    assert len(data[0]["key_results"]) == 2


@pytest.mark.anyio
async def test_objective_detail_includes_key_results_and_measurement(client: AsyncClient) -> None:
    response = await client.get("/api/v1/smart-bsc/objectives/1")

    assert response.status_code == 200
    data = response.json()
    first_key_result = data["key_results"][0]
    second_key_result = data["key_results"][1]

    assert first_key_result["title"] == "Elevar recomendacion"
    assert "measurement" in first_key_result
    assert "indicator" not in first_key_result
    assert first_key_result["measurement"]["id"] == 2
    assert "measurement_type_id" in first_key_result["measurement"]
    assert "indicator_type_id" not in first_key_result["measurement"]
    assert second_key_result["measurement"] is None


@pytest.mark.anyio
async def test_key_result_detail_exposes_history_and_evidences(client: AsyncClient) -> None:
    response = await client.get("/api/v1/smart-bsc/key-results/1")

    assert response.status_code == 200
    data = response.json()
    measurement = data["measurement"]

    assert measurement["name"] == "NPS actualizado"
    assert Decimal(measurement["latest_result"]) == Decimal("85.0000")
    assert Decimal(measurement["latest_compliance"]) == Decimal("106.2500")
    assert len(measurement["variables"]) == 1
    assert len(measurement["followups"]) == 1
    assert measurement["followups"][0]["latest_submission_id"] == 1
    assert measurement["followups"][0]["evidences"][0]["file_name"] == "nps.pdf"
    assert measurement["followups"][0]["period_target_value"] == "70.0000"
    assert measurement["followups"][0]["target_value_used"] == "70.0000"
    assert measurement["followups"][0]["is_overachieved"] is True


@pytest.mark.anyio
async def test_current_indicator_relationship_is_not_broken(client: AsyncClient, db_session: Session) -> None:
    response = await client.get("/api/v1/smart-bsc/key-results/1")
    indicators = db_session.scalars(select(Indicator).where(Indicator.key_result_id == 1).order_by(Indicator.id)).all()

    assert response.status_code == 200
    assert [indicator.id for indicator in indicators] == [1, 2]
    assert all(indicator.key_result_id == 1 for indicator in indicators)


def _create_smart_bsc_data(db: Session) -> None:
    db.add(Area(id=1, name="Calidad"))
    db.add(User(id=1, area_id=1, name="Lider", email="lider@test.com", password="test", role=UserRole.LEADER))
    db.add(StrategicPeriod(id=1, name="2026", year=2026))
    db.add(Perspective(id=1, strategic_period_id=1, name="Cliente"))
    db.add(Objective(id=1, perspective_id=1, title="Incrementar satisfaccion", status="ACTIVE"))
    db.add(KeyResult(id=1, objective_id=1, title="Elevar recomendacion", weight_percentage=Decimal("60")))
    db.add(KeyResult(id=2, objective_id=1, title="Reducir quejas", weight_percentage=Decimal("40")))
    db.add(IndicatorType(id=1, name="PERCENTAGE"))
    db.add(Periodicity(id=1, name="MONTHLY", days_interval=30))
    db.add(VariableType(id=1, name="DECIMAL"))
    db.add(
        Indicator(
            id=1,
            key_result_id=1,
            assigned_user_id=1,
            name="NPS anterior",
            formula_expression="nps",
            target_value=Decimal("80"),
            indicator_type_id=1,
            periodicity_id=1,
            is_active=True,
        )
    )
    db.add(
        Indicator(
            id=2,
            key_result_id=1,
            assigned_user_id=1,
            name="NPS actualizado",
            formula_expression="nps",
            target_value=Decimal("80"),
            indicator_type_id=1,
            periodicity_id=1,
            is_active=True,
        )
    )
    db.add(IndicatorVariable(id=1, indicator_id=2, code="nps", name="NPS", variable_type_id=1))
    db.add(
        IndicatorFollowupPeriod(
            id=1,
            indicator_id=2,
            period_name="Enero",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31),
            due_date=date(2026, 2, 5),
            target_value=Decimal("70"),
            status=FollowupPeriodStatus.COMPLETED,
        )
    )
    db.add(
        FollowupSubmission(
            id=1,
            followup_period_id=1,
            submitted_by=1,
            version_number=1,
            calculated_result=Decimal("85"),
            compliance_percentage=Decimal("106.25"),
            submitted_at=datetime(2026, 2, 1, tzinfo=timezone.utc),
        )
    )
    db.add(
        IndicatorResult(
            id=1,
            indicator_id=2,
            followup_period_id=1,
            latest_submission_id=1,
            calculated_value=Decimal("85"),
            compliance_percentage=Decimal("106.25"),
            target_value_used=Decimal("70"),
            is_overachieved=True,
            status=IndicatorResultStatus.SUCCESS,
            updated_at=datetime(2026, 2, 1, tzinfo=timezone.utc),
        )
    )
    db.add(
        Evidence(
            id=1,
            submission_id=1,
            file_name="nps.pdf",
            file_path="/evidences/nps.pdf",
            mime_type="application/pdf",
            file_size=1000,
            uploaded_by=1,
        )
    )
    db.commit()
