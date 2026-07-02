"""
Pruebas de recursos y brechas.

Valida el flujo basico para crear recursos y consultar brechas.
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
    Crea una base en memoria para probar recursos y brechas.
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
async def test_create_resource_and_query_by_key_result(client: AsyncClient) -> None:
    """
    Crea un recurso y lo consulta por key result.
    """
    key_result_id, user_id = await _create_base_bsc_data(client)

    response = await client.post(
        "/api/v1/resources/",
        json={
            "key_result_id": key_result_id,
            "name": "Sistema de gestion de talento humano",
            "description": "Herramienta para consolidar informacion de personal.",
            "resource_type": "SYSTEM",
            "responsible_user_id": user_id,
            "status": "ACTIVE",
        },
    )

    assert response.status_code == 201
    resource_data = response.json()
    assert resource_data["name"] == "Sistema de gestion de talento humano"
    assert resource_data["key_result_id"] == key_result_id

    by_key_result_response = await client.get(f"/api/v1/resources/by-key-result/{key_result_id}")

    assert by_key_result_response.status_code == 200
    resources = by_key_result_response.json()
    assert len(resources) == 1
    assert resources[0]["id"] == resource_data["id"]


@pytest.mark.anyio
async def test_create_resource_gap_and_query_open_gaps(client: AsyncClient) -> None:
    """
    Crea una brecha y valida las consultas principales.
    """
    key_result_id, user_id = await _create_base_bsc_data(client)
    resource_id = await _create_resource(client, key_result_id, user_id)

    response = await client.post(
        "/api/v1/resource-gaps/",
        json={
            "resource_id": resource_id,
            "title": "Informacion dispersa de rotacion",
            "description": "No existe una herramienta centralizada para consolidar informacion de rotacion.",
            "impact": "Dificulta el seguimiento oportuno del indicador.",
            "priority": "HIGH",
            "status": "OPEN",
        },
    )

    assert response.status_code == 201
    gap_data = response.json()
    assert gap_data["resource_id"] == resource_id
    assert gap_data["priority"] == "HIGH"

    by_resource_response = await client.get(f"/api/v1/resource-gaps/by-resource/{resource_id}")

    assert by_resource_response.status_code == 200
    gaps_by_resource = by_resource_response.json()
    assert len(gaps_by_resource) == 1
    assert gaps_by_resource[0]["id"] == gap_data["id"]

    open_response = await client.get("/api/v1/resource-gaps/open")

    assert open_response.status_code == 200
    open_gaps = open_response.json()
    assert len(open_gaps) == 1
    assert open_gaps[0]["status"] == "OPEN"


async def _create_base_bsc_data(client: AsyncClient) -> tuple[int, int]:
    """
    Crea los datos minimos para asociar un recurso a un KR.
    """
    area_response = await client.post("/api/v1/areas/", json={"name": "Talento Humano", "description": None})
    assert area_response.status_code == 201
    area_id = area_response.json()["id"]

    user_response = await client.post(
        "/api/v1/users/",
        json={
            "area_id": area_id,
            "name": "Lider Talento Humano",
            "email": "lider.recursos@test.com",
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


async def _create_resource(client: AsyncClient, key_result_id: int, user_id: int) -> int:
    """
    Crea un recurso para usarlo en pruebas de brechas.
    """
    response = await client.post(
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
    assert response.status_code == 201
    return response.json()["id"]
