"""
Pruebas de acciones estrategicas.

Valida el flujo basico para crear acciones y registrar avances.
"""

from collections.abc import AsyncGenerator, Generator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps import get_db
from app.main import app
from app.models import Base


@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    """
    Crea una base en memoria para probar acciones.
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


@pytest.fixture
def anyio_backend() -> str:
    """
    Usa asyncio para las pruebas async.
    """
    return "asyncio"


@pytest.mark.anyio
async def test_create_strategic_action_from_key_result(client: AsyncClient) -> None:
    """
    Crea una accion originada desde un KR.
    """
    key_result_id, user_id = await _create_base_bsc_data(client)

    response = await client.post(
        "/api/v1/strategic-actions/",
        json={
            "title": "Implementar plan de retencion",
            "description": "Plan inicial para reducir rotacion.",
            "origin_type": "KEY_RESULT",
            "key_result_id": key_result_id,
            "resource_gap_id": None,
            "responsible_user_id": user_id,
            "start_date": "2026-01-01",
            "due_date": "2026-03-31",
            "status": "PENDING",
            "priority": "HIGH",
            "progress_percentage": 0,
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["key_result_id"] == key_result_id
    assert data["resource_gap_id"] is None
    assert data["origin_type"] == "KEY_RESULT"


@pytest.mark.anyio
async def test_create_strategic_action_from_gap(client: AsyncClient) -> None:
    """
    Crea una accion originada desde una brecha.
    """
    key_result_id, user_id = await _create_base_bsc_data(client)
    gap_id = await _create_resource_gap(client, key_result_id, user_id)

    response = await client.post(
        "/api/v1/strategic-actions/",
        json={
            "title": "Centralizar informacion de rotacion",
            "description": None,
            "origin_type": "GAP",
            "key_result_id": None,
            "resource_gap_id": gap_id,
            "responsible_user_id": user_id,
            "start_date": "2026-01-01",
            "due_date": "2026-02-28",
            "status": "IN_PROGRESS",
            "priority": "CRITICAL",
            "progress_percentage": 20,
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["resource_gap_id"] == gap_id
    assert data["key_result_id"] is None
    assert data["origin_type"] == "GAP"


@pytest.mark.anyio
async def test_action_rejects_two_origins(client: AsyncClient) -> None:
    """
    Valida error cuando se envian dos origenes.
    """
    key_result_id, user_id = await _create_base_bsc_data(client)
    gap_id = await _create_resource_gap(client, key_result_id, user_id)

    response = await client.post(
        "/api/v1/strategic-actions/",
        json={
            "title": "Accion invalida",
            "origin_type": "KEY_RESULT",
            "key_result_id": key_result_id,
            "resource_gap_id": gap_id,
            "responsible_user_id": user_id,
            "status": "PENDING",
            "priority": "MEDIUM",
            "progress_percentage": 0,
        },
    )

    assert response.status_code == 400


@pytest.mark.anyio
async def test_action_rejects_missing_origin(client: AsyncClient) -> None:
    """
    Valida error cuando no se envia origen.
    """
    _, user_id = await _create_base_bsc_data(client)

    response = await client.post(
        "/api/v1/strategic-actions/",
        json={
            "title": "Accion sin origen",
            "origin_type": "KEY_RESULT",
            "key_result_id": None,
            "resource_gap_id": None,
            "responsible_user_id": user_id,
            "status": "PENDING",
            "priority": "MEDIUM",
            "progress_percentage": 0,
        },
    )

    assert response.status_code == 400


@pytest.mark.anyio
async def test_create_strategic_action_update(client: AsyncClient) -> None:
    """
    Crea una actualizacion de avance para una accion.
    """
    key_result_id, user_id = await _create_base_bsc_data(client)
    action_id = await _create_action_from_key_result(client, key_result_id, user_id)

    response = await client.post(
        "/api/v1/strategic-action-updates/",
        json={
            "strategic_action_id": action_id,
            "updated_by_id": user_id,
            "progress_percentage": 50,
            "comment": "Avance inicial registrado.",
            "status": "IN_PROGRESS",
        },
    )

    assert response.status_code == 201
    update_data = response.json()
    assert update_data["strategic_action_id"] == action_id
    assert update_data["progress_percentage"] == "50.00"

    by_action_response = await client.get(f"/api/v1/strategic-action-updates/by-action/{action_id}")
    assert by_action_response.status_code == 200
    assert len(by_action_response.json()) == 1


@pytest.mark.anyio
async def test_get_overdue_strategic_actions(client: AsyncClient) -> None:
    """
    Consulta acciones vencidas.
    """
    key_result_id, user_id = await _create_base_bsc_data(client)

    response = await client.post(
        "/api/v1/strategic-actions/",
        json={
            "title": "Accion vencida",
            "origin_type": "KEY_RESULT",
            "key_result_id": key_result_id,
            "resource_gap_id": None,
            "responsible_user_id": user_id,
            "start_date": "2025-01-01",
            "due_date": "2025-01-31",
            "status": "PENDING",
            "priority": "HIGH",
            "progress_percentage": 10,
        },
    )
    assert response.status_code == 201

    overdue_response = await client.get("/api/v1/strategic-actions/overdue")

    assert overdue_response.status_code == 200
    overdue_actions = overdue_response.json()
    assert len(overdue_actions) == 1
    assert overdue_actions[0]["title"] == "Accion vencida"


async def _create_base_bsc_data(client: AsyncClient) -> tuple[int, int]:
    """
    Crea los datos minimos para asociar acciones a un KR.
    """
    area_response = await client.post("/api/v1/areas/", json={"name": "Talento Humano", "description": None})
    assert area_response.status_code == 201
    area_id = area_response.json()["id"]

    user_response = await client.post(
        "/api/v1/users/",
        json={
            "area_id": area_id,
            "name": "Lider Talento Humano",
            "email": "lider.acciones@test.com",
            "password": "test",
            "role": "LEADER",
            "is_active": True,
        },
    )
    assert user_response.status_code == 201
    user_id = user_response.json()["id"]

    strategic_period_response = await client.post(
        "/api/v1/strategic-periods/",
        json={
            "name": "BSC 2026",
            "year": 2026,
            "start_date": "2026-01-01",
            "end_date": "2026-12-31",
            "status": "ACTIVE",
        },
    )
    assert strategic_period_response.status_code == 201
    strategic_period_id = strategic_period_response.json()["id"]

    perspective_response = await client.post(
        "/api/v1/perspectives/",
        json={
            "strategic_period_id": strategic_period_id,
            "name": "Aprendizaje y Crecimiento",
            "description": None,
        },
    )
    assert perspective_response.status_code == 201
    perspective_id = perspective_response.json()["id"]

    objective_response = await client.post(
        "/api/v1/objectives/",
        json={
            "perspective_id": perspective_id,
            "title": "Fortalecer la gestion del talento humano",
            "description": None,
        },
    )
    assert objective_response.status_code == 201
    objective_id = objective_response.json()["id"]

    key_result_response = await client.post(
        "/api/v1/key-results/",
        json={
            "objective_id": objective_id,
            "title": "Reducir la rotacion de personal",
            "description": None,
            "target_date": "2026-12-31",
        },
    )
    assert key_result_response.status_code == 201

    return key_result_response.json()["id"], user_id


async def _create_resource_gap(client: AsyncClient, key_result_id: int, user_id: int) -> int:
    """
    Crea una brecha para usarla como origen de una accion.
    """
    resource_response = await client.post(
        "/api/v1/resources/",
        json={
            "key_result_id": key_result_id,
            "name": "Sistema de gestion de talento humano",
            "description": None,
            "resource_type": "SYSTEM",
            "responsible_user_id": user_id,
            "status": "ACTIVE",
        },
    )
    assert resource_response.status_code == 201
    resource_id = resource_response.json()["id"]

    gap_response = await client.post(
        "/api/v1/resource-gaps/",
        json={
            "resource_id": resource_id,
            "title": "Informacion dispersa",
            "description": None,
            "impact": "Dificulta el seguimiento.",
            "priority": "HIGH",
            "status": "OPEN",
        },
    )
    assert gap_response.status_code == 201
    return gap_response.json()["id"]


async def _create_action_from_key_result(client: AsyncClient, key_result_id: int, user_id: int) -> int:
    """
    Crea una accion desde un KR para pruebas de actualizaciones.
    """
    response = await client.post(
        "/api/v1/strategic-actions/",
        json={
            "title": "Implementar plan de retencion",
            "origin_type": "KEY_RESULT",
            "key_result_id": key_result_id,
            "resource_gap_id": None,
            "responsible_user_id": user_id,
            "status": "PENDING",
            "priority": "MEDIUM",
            "progress_percentage": 0,
        },
    )
    assert response.status_code == 201
    return response.json()["id"]
