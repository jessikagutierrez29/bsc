"""
Prueba integral del flujo BSC.

Valida el flujo principal desde la creacion del BSC hasta el dashboard.
"""

from collections.abc import AsyncGenerator, Generator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps import get_db
from app.main import app
from app.models import Base
from app.models.indicator_followup_period import IndicatorFollowupPeriod


@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    """
    Crea una base en memoria para probar el flujo completo.
    """
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as session:
        yield session


@pytest.fixture
async def client(db_session: Session) -> AsyncGenerator[AsyncClient, None]:
    """
    Crea un cliente HTTP usando la base de prueba.
    """

    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_complete_bsc_flow(client: AsyncClient, db_session: Session) -> None:
    """
    Ejecuta el flujo principal del BSC de punta a punta.
    """
    area_id = await _create_area(client)
    user_id = await _create_user(client, area_id)
    strategic_period_id = await _create_strategic_period(client)
    perspective_id = await _create_perspective(client, strategic_period_id)
    objective_id = await _create_objective(client, perspective_id)
    key_result_id = await _create_key_result(client, objective_id)
    indicator_type_id = await _create_indicator_type(client)
    variable_type_id = await _create_variable_type(client)
    periodicity_id = await _create_periodicity(client)
    indicator_id = await _create_indicator(client, key_result_id, user_id, indicator_type_id, periodicity_id)

    await _create_indicator_variable(client, indicator_id, variable_type_id, "colaboradores_retirados", "Retirados")
    await _create_indicator_variable(client, indicator_id, variable_type_id, "colaboradores_contratados", "Contratados")

    followups = db_session.scalars(
        select(IndicatorFollowupPeriod)
        .where(IndicatorFollowupPeriod.indicator_id == indicator_id)
        .order_by(IndicatorFollowupPeriod.period_start)
    ).all()

    assert len(followups) == 12
    assert followups[0].period_name == "Enero 2026"

    response = await client.post(
        f"/api/v1/followups/{followups[0].id}/submit",
        params={"submitted_by": user_id},
        json={
            "values": {
                "colaboradores_retirados": 10,
                "colaboradores_contratados": 50,
            }
        },
    )

    assert response.status_code == 201
    submission_data = response.json()
    assert submission_data["followup_id"] == followups[0].id
    assert submission_data["version"] == 1
    assert float(submission_data["result"]) == 20.0

    dashboard_response = await client.get("/api/v1/dashboard/summary")

    assert dashboard_response.status_code == 200
    dashboard_data = dashboard_response.json()
    assert dashboard_data["active_strategic_periods"] == 1
    assert dashboard_data["total_indicators"] == 1
    assert dashboard_data["total_followups"] == 12
    assert dashboard_data["reported_followups"] == 1
    assert float(dashboard_data["average_compliance"]) == 100.0


@pytest.fixture
def anyio_backend() -> str:
    """
    Usa asyncio para las pruebas async.
    """
    return "asyncio"


async def _create_area(client: AsyncClient) -> int:
    response = await client.post("/api/v1/areas/", json={"name": "Talento Humano", "description": None})
    assert response.status_code == 201
    return response.json()["id"]


async def _create_user(client: AsyncClient, area_id: int) -> int:
    response = await client.post(
        "/api/v1/users/",
        json={
            "area_id": area_id,
            "name": "Lider Talento Humano",
            "email": "lider.talento@test.com",
            "password": "test",
            "role": "LEADER",
            "is_active": True,
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


async def _create_strategic_period(client: AsyncClient) -> int:
    response = await client.post(
        "/api/v1/strategic-periods/",
        json={
            "name": "BSC 2026",
            "year": 2026,
            "start_date": "2026-01-01",
            "end_date": "2026-12-31",
            "status": "ACTIVE",
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


async def _create_perspective(client: AsyncClient, strategic_period_id: int) -> int:
    response = await client.post(
        "/api/v1/perspectives/",
        json={
            "strategic_period_id": strategic_period_id,
            "name": "Aprendizaje y Crecimiento",
            "description": None,
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


async def _create_objective(client: AsyncClient, perspective_id: int) -> int:
    response = await client.post(
        "/api/v1/objectives/",
        json={
            "perspective_id": perspective_id,
            "title": "Fortalecer la gestion del talento humano",
            "description": None,
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


async def _create_key_result(client: AsyncClient, objective_id: int) -> int:
    response = await client.post(
        "/api/v1/key-results/",
        json={
            "objective_id": objective_id,
            "title": "Reducir la rotacion de personal",
            "description": None,
            "target_date": "2026-12-31",
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


async def _create_indicator_type(client: AsyncClient) -> int:
    response = await client.post("/api/v1/indicator-types/", json={"name": "PERCENTAGE"})
    assert response.status_code == 201
    return response.json()["id"]


async def _create_variable_type(client: AsyncClient) -> int:
    response = await client.post("/api/v1/variable-types/", json={"name": "DECIMAL"})
    assert response.status_code == 201
    return response.json()["id"]


async def _create_periodicity(client: AsyncClient) -> int:
    response = await client.post("/api/v1/periodicities/", json={"name": "MONTHLY", "days_interval": 30})
    assert response.status_code == 201
    return response.json()["id"]


async def _create_indicator(
    client: AsyncClient,
    key_result_id: int,
    user_id: int,
    indicator_type_id: int,
    periodicity_id: int,
) -> int:
    response = await client.post(
        "/api/v1/indicators/",
        json={
            "key_result_id": key_result_id,
            "assigned_user_id": user_id,
            "name": "Rotacion de Personal",
            "description": None,
            "formula_expression": "(colaboradores_retirados / colaboradores_contratados) * 100",
            "target_value": 20,
            "indicator_type_id": indicator_type_id,
            "periodicity_id": periodicity_id,
            "start_date": "2026-01-01",
            "end_date": "2026-12-31",
            "is_active": True,
            "target_direction": "GREATER_IS_BETTER",
            "allow_multiple_submissions": True,
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


async def _create_indicator_variable(
    client: AsyncClient,
    indicator_id: int,
    variable_type_id: int,
    code: str,
    name: str,
) -> int:
    response = await client.post(
        "/api/v1/indicator-variables/",
        json={
            "indicator_id": indicator_id,
            "code": code,
            "name": name,
            "description": None,
            "variable_type_id": variable_type_id,
            "default_value": None,
            "is_required": True,
        },
    )
    assert response.status_code == 201
    return response.json()["id"]
