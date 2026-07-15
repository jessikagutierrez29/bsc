"""
Pruebas de alertas.

Valida creacion, cierre y generacion automatica de alertas.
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
    Crea una base en memoria para probar alertas.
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
async def test_create_alert_and_list_open_alerts(client: AsyncClient) -> None:
    """
    Crea una alerta y consulta las abiertas.
    """
    indicator_id, _, user_id, _, _ = await _create_indicator_flow(client, "2026-01-01", "2026-01-31")

    response = await client.post(
        "/api/v1/alerts/",
        json={
            "alert_type": "TARGET_NOT_MET",
            "title": "Meta incumplida",
            "message": "El indicador esta por debajo de la meta.",
            "severity": "HIGH",
            "indicator_id": indicator_id,
            "assigned_user_id": user_id,
        },
    )

    assert response.status_code == 201
    alert_data = response.json()
    assert alert_data["status"] == "OPEN"

    open_response = await client.get("/api/v1/alerts/open")

    assert open_response.status_code == 200
    assert len(open_response.json()) == 1


@pytest.mark.anyio
async def test_resolve_and_dismiss_alert(client: AsyncClient) -> None:
    """
    Resuelve y descarta alertas.
    """
    indicator_id, _, user_id, _, _ = await _create_indicator_flow(client, "2026-01-01", "2026-01-31")
    first_alert_id = await _create_manual_alert(client, indicator_id, user_id, "Meta incumplida")
    second_alert_id = await _create_manual_alert(client, indicator_id, user_id, "Indicador vencido", "INDICATOR_EXPIRED")

    resolve_response = await client.post(f"/api/v1/alerts/{first_alert_id}/resolve")
    dismiss_response = await client.post(f"/api/v1/alerts/{second_alert_id}/dismiss")

    assert resolve_response.status_code == 200
    assert resolve_response.json()["status"] == "RESOLVED"
    assert resolve_response.json()["resolved_at"] is not None
    assert dismiss_response.status_code == 200
    assert dismiss_response.json()["status"] == "DISMISSED"
    assert dismiss_response.json()["resolved_at"] is not None


@pytest.mark.anyio
async def test_alerts_avoid_open_duplicates(client: AsyncClient) -> None:
    """
    Evita duplicar alertas abiertas del mismo tipo y origen.
    """
    indicator_id, followup_id, user_id, _, _ = await _create_indicator_flow(client, "2025-01-01", "2025-01-31")

    payload = {
        "alert_type": "FOLLOWUP_OVERDUE",
        "title": "Seguimiento vencido",
        "message": "Seguimiento pendiente.",
        "severity": "HIGH",
        "indicator_id": indicator_id,
        "followup_period_id": followup_id,
        "assigned_user_id": user_id,
    }

    first_response = await client.post("/api/v1/alerts/", json=payload)
    second_response = await client.post("/api/v1/alerts/", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 201
    assert first_response.json()["id"] == second_response.json()["id"]

    open_response = await client.get("/api/v1/alerts/open")
    assert len(open_response.json()) == 1


@pytest.mark.anyio
async def test_generate_followup_overdue_alert(client: AsyncClient) -> None:
    """
    Genera alerta por seguimiento vencido.
    """
    await _create_indicator_flow(client, "2025-01-01", "2025-01-31")

    response = await client.post("/api/v1/alerts/generate")

    assert response.status_code == 200
    alerts = response.json()
    assert any(alert["alert_type"] == "FOLLOWUP_OVERDUE" for alert in alerts)


@pytest.mark.anyio
async def test_generate_strategic_action_overdue_alert(client: AsyncClient) -> None:
    """
    Genera alerta por accion estrategica vencida.
    """
    _, _, user_id, key_result_id, _ = await _create_indicator_flow(client, "2026-01-01", "2026-01-31")
    await _create_overdue_action(client, key_result_id, user_id)

    response = await client.post("/api/v1/alerts/generate")

    assert response.status_code == 200
    alerts = response.json()
    assert any(alert["alert_type"] == "STRATEGIC_ACTION_OVERDUE" for alert in alerts)


@pytest.mark.anyio
async def test_generate_gap_without_action_alert(client: AsyncClient) -> None:
    """
    Genera alerta por brecha sin accion.
    """
    _, _, user_id, key_result_id, _ = await _create_indicator_flow(client, "2026-01-01", "2026-01-31")
    await _create_resource_gap(client, key_result_id, user_id)

    response = await client.post("/api/v1/alerts/generate")

    assert response.status_code == 200
    alerts = response.json()
    assert any(alert["alert_type"] == "GAP_WITHOUT_ACTION" for alert in alerts)


async def _create_indicator_flow(
    client: AsyncClient,
    start_date: str,
    end_date: str,
) -> tuple[int, int, int, int, int]:
    """
    Crea datos minimos para tener un indicador con seguimiento.
    """
    area_response = await client.post("/api/v1/areas/", json={"name": "Talento Humano", "description": None})
    assert area_response.status_code == 201
    area_id = area_response.json()["id"]

    user_response = await client.post(
        "/api/v1/users/",
        json={
            "area_id": area_id,
            "name": "Lider Alertas",
            "email": "lider.alertas@test.com",
            "password": "test",
            "role": "LEADER",
            "is_active": True,
        },
    )
    assert user_response.status_code == 201
    user_id = user_response.json()["id"]

    period_response = await client.post(
        "/api/v1/strategic-periods/",
        json={
            "name": "BSC Alertas",
            "year": 2026,
            "start_date": "2026-01-01",
            "end_date": "2026-12-31",
            "status": "ACTIVE",
        },
    )
    assert period_response.status_code == 201

    perspective_response = await client.post(
        "/api/v1/perspectives/",
        json={"strategic_period_id": period_response.json()["id"], "name": "Aprendizaje", "description": None},
    )
    assert perspective_response.status_code == 201

    objective_response = await client.post(
        "/api/v1/objectives/",
        json={"perspective_id": perspective_response.json()["id"], "title": "Gestionar talento", "description": None},
    )
    assert objective_response.status_code == 201

    key_result_response = await client.post(
        "/api/v1/key-results/",
        json={
            "objective_id": objective_response.json()["id"],
            "title": "Reducir rotacion",
            "description": None,
            "target_date": "2026-12-31",
        },
    )
    assert key_result_response.status_code == 201
    key_result_id = key_result_response.json()["id"]

    indicator_type_response = await client.post("/api/v1/indicator-types/", json={"name": "PERCENTAGE"})
    assert indicator_type_response.status_code == 201

    periodicity_response = await client.post("/api/v1/periodicities/", json={"name": "MONTHLY", "days_interval": 30})
    assert periodicity_response.status_code == 201

    indicator_response = await client.post(
        "/api/v1/indicators/",
        json={
            "key_result_id": key_result_id,
            "assigned_user_id": user_id,
            "name": "Rotacion de Personal",
            "description": None,
            "formula_expression": "(a / b) * 100",
            "target_value": 20,
            "indicator_type_id": indicator_type_response.json()["id"],
            "periodicity_id": periodicity_response.json()["id"],
            "start_date": start_date,
            "end_date": end_date,
            "is_active": True,
            "target_direction": "GREATER_IS_BETTER",
            "allow_multiple_submissions": True,
        },
    )
    assert indicator_response.status_code == 201
    indicator_id = indicator_response.json()["id"]

    token = await _login(client, "lider.alertas@test.com", "test")
    followups_response = await client.get(
        "/api/v1/dashboard/pending-followups",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert followups_response.status_code == 200
    followup_id = followups_response.json()[0]["followup_id"]

    return indicator_id, followup_id, user_id, key_result_id, area_id


async def _create_manual_alert(
    client: AsyncClient,
    indicator_id: int,
    user_id: int,
    title: str,
    alert_type: str = "TARGET_NOT_MET",
) -> int:
    """
    Crea una alerta manual para pruebas.
    """
    response = await client.post(
        "/api/v1/alerts/",
        json={
            "alert_type": alert_type,
            "title": title,
            "message": None,
            "severity": "MEDIUM",
            "indicator_id": indicator_id,
            "assigned_user_id": user_id,
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


async def _create_overdue_action(client: AsyncClient, key_result_id: int, user_id: int) -> int:
    """
    Crea una accion vencida para generar alertas.
    """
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
            "progress_percentage": 0,
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


async def _create_resource_gap(client: AsyncClient, key_result_id: int, user_id: int) -> int:
    """
    Crea una brecha sin accion para generar alertas.
    """
    resource_response = await client.post(
        "/api/v1/resources/",
        json={
            "key_result_id": key_result_id,
            "name": "Sistema de talento",
            "description": None,
            "resource_type": "SYSTEM",
            "responsible_user_id": user_id,
            "status": "ACTIVE",
        },
    )
    assert resource_response.status_code == 201

    gap_response = await client.post(
        "/api/v1/resource-gaps/",
        json={
            "resource_id": resource_response.json()["id"],
            "title": "Brecha sin accion",
            "description": None,
            "impact": "No permite seguimiento.",
            "priority": "HIGH",
            "status": "OPEN",
        },
    )
    assert gap_response.status_code == 201
    return gap_response.json()["id"]


async def _login(client: AsyncClient, email: str, password: str) -> str:
    response = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    return response.json()["access_token"]
