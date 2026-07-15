"""
Pruebas de visibilidad de indicadores segun el lider autenticado.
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
    Crea una base en memoria para probar control de acceso.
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
async def test_leader_only_sees_assigned_indicators(client: AsyncClient) -> None:
    leader_one = await _create_user(client, "lider.uno@test.com", "Lider Uno", "LEADER")
    leader_two = await _create_user(client, "lider.dos@test.com", "Lider Dos", "LEADER")
    quality_user = await _create_user(client, "calidad@test.com", "Usuario Calidad", "QUALITY")

    leader_one_indicator = await _create_indicator_for_user(client, leader_one["id"], "Indicador Lider Uno")
    leader_two_indicator = await _create_indicator_for_user(client, leader_two["id"], "Indicador Lider Dos")

    leader_one_headers = await _auth_headers(client, "lider.uno@test.com", "test")
    leader_two_headers = await _auth_headers(client, "lider.dos@test.com", "test")
    quality_headers = await _auth_headers(client, "calidad@test.com", "test")

    leader_one_list = await client.get("/api/v1/indicators/", headers=leader_one_headers)
    leader_two_list = await client.get("/api/v1/indicators/", headers=leader_two_headers)
    quality_list = await client.get("/api/v1/indicators/", headers=quality_headers)

    assert leader_one_list.status_code == 200
    assert [item["id"] for item in leader_one_list.json()] == [leader_one_indicator]

    assert leader_two_list.status_code == 200
    assert [item["id"] for item in leader_two_list.json()] == [leader_two_indicator]

    assert quality_list.status_code == 200
    assert sorted(item["id"] for item in quality_list.json()) == sorted([leader_one_indicator, leader_two_indicator])


@pytest.mark.anyio
async def test_leader_cannot_access_foreign_indicator_detail_history_or_pending_followups(client: AsyncClient) -> None:
    leader_one = await _create_user(client, "lider.historial1@test.com", "Lider Historial Uno", "LEADER")
    leader_two = await _create_user(client, "lider.historial2@test.com", "Lider Historial Dos", "LEADER")

    leader_one_indicator = await _create_indicator_for_user(client, leader_one["id"], "Indicador Propio")
    leader_two_indicator = await _create_indicator_for_user(client, leader_two["id"], "Indicador Ajeno")

    leader_one_headers = await _auth_headers(client, "lider.historial1@test.com", "test")

    own_detail = await client.get(f"/api/v1/indicators/{leader_one_indicator}", headers=leader_one_headers)
    foreign_detail = await client.get(f"/api/v1/indicators/{leader_two_indicator}", headers=leader_one_headers)
    own_history = await client.get(
        f"/api/v1/followups/indicator/{leader_one_indicator}/history",
        headers=leader_one_headers,
    )
    foreign_history = await client.get(
        f"/api/v1/followups/indicator/{leader_two_indicator}/history",
        headers=leader_one_headers,
    )
    pending_followups = await client.get("/api/v1/dashboard/pending-followups", headers=leader_one_headers)

    assert own_detail.status_code == 200
    assert own_detail.json()["id"] == leader_one_indicator

    assert foreign_detail.status_code == 404
    assert own_history.status_code == 200
    assert foreign_history.status_code == 404

    assert pending_followups.status_code == 200
    assert len(pending_followups.json()) == 1
    assert pending_followups.json()[0]["indicator_id"] == leader_one_indicator


@pytest.mark.anyio
async def test_leader_scope_is_consistent_for_objectives_key_results_smart_bsc_variables_alerts_and_dashboard(
    client: AsyncClient,
) -> None:
    leader_one = await _create_user(client, "lider.scope1@test.com", "Lider Scope Uno", "LEADER")
    leader_two = await _create_user(client, "lider.scope2@test.com", "Lider Scope Dos", "LEADER")

    shared_objective = await _create_shared_objective(client, "Objetivo Compartido")
    leader_one_kr, leader_one_indicator = await _create_key_result_with_indicator(
        client,
        shared_objective,
        leader_one["id"],
        "KR Claudia",
        "Indicador Claudia",
    )
    leader_two_kr, leader_two_indicator = await _create_key_result_with_indicator(
        client,
        shared_objective,
        leader_two["id"],
        "KR Pedro",
        "Indicador Pedro",
    )

    leader_one_variable = await _create_indicator_variable(client, leader_one_indicator, "ventas_claudia")
    leader_two_variable = await _create_indicator_variable(client, leader_two_indicator, "ventas_pedro")
    leader_one_alert = await _create_alert(client, leader_one_indicator, leader_one["id"], "Alerta Claudia")
    leader_two_alert = await _create_alert(client, leader_two_indicator, leader_two["id"], "Alerta Pedro")

    leader_one_headers = await _auth_headers(client, "lider.scope1@test.com", "test")

    objectives_response = await client.get("/api/v1/objectives/", headers=leader_one_headers)
    objective_detail_response = await client.get(f"/api/v1/objectives/{shared_objective}", headers=leader_one_headers)
    key_results_response = await client.get("/api/v1/key-results/", headers=leader_one_headers)
    foreign_key_result_response = await client.get(f"/api/v1/key-results/{leader_two_kr}", headers=leader_one_headers)
    variables_response = await client.get("/api/v1/indicator-variables/", headers=leader_one_headers)
    foreign_variable_response = await client.get(
        f"/api/v1/indicator-variables/{leader_two_variable}",
        headers=leader_one_headers,
    )
    smart_objectives_response = await client.get("/api/v1/smart-bsc/objectives", headers=leader_one_headers)
    smart_objective_detail_response = await client.get(
        f"/api/v1/smart-bsc/objectives/{shared_objective}",
        headers=leader_one_headers,
    )
    own_smart_kr_response = await client.get(
        f"/api/v1/smart-bsc/key-results/{leader_one_kr}",
        headers=leader_one_headers,
    )
    foreign_smart_kr_response = await client.get(
        f"/api/v1/smart-bsc/key-results/{leader_two_kr}",
        headers=leader_one_headers,
    )
    alerts_response = await client.get("/api/v1/alerts/", headers=leader_one_headers)
    open_alerts_response = await client.get("/api/v1/alerts/open", headers=leader_one_headers)
    own_alert_response = await client.get(f"/api/v1/alerts/{leader_one_alert}", headers=leader_one_headers)
    foreign_alert_response = await client.get(f"/api/v1/alerts/{leader_two_alert}", headers=leader_one_headers)
    foreign_alerts_by_user_response = await client.get(
        f"/api/v1/alerts/by-user/{leader_two['id']}",
        headers=leader_one_headers,
    )
    dashboard_summary_response = await client.get("/api/v1/dashboard/summary", headers=leader_one_headers)
    dashboard_leaders_response = await client.get("/api/v1/dashboard/leaders", headers=leader_one_headers)
    dashboard_perspectives_response = await client.get("/api/v1/dashboard/perspectives", headers=leader_one_headers)

    assert objectives_response.status_code == 200
    assert [item["id"] for item in objectives_response.json()] == [shared_objective]
    assert objective_detail_response.status_code == 200
    assert objective_detail_response.json()["id"] == shared_objective

    assert key_results_response.status_code == 200
    assert [item["id"] for item in key_results_response.json()] == [leader_one_kr]
    assert foreign_key_result_response.status_code == 404

    assert variables_response.status_code == 200
    assert [item["id"] for item in variables_response.json()] == [leader_one_variable]
    assert foreign_variable_response.status_code == 404

    assert smart_objectives_response.status_code == 200
    assert len(smart_objectives_response.json()) == 1
    assert len(smart_objectives_response.json()[0]["key_results"]) == 1
    assert smart_objectives_response.json()[0]["key_results"][0]["id"] == leader_one_kr

    assert smart_objective_detail_response.status_code == 200
    assert len(smart_objective_detail_response.json()["key_results"]) == 1
    assert smart_objective_detail_response.json()["key_results"][0]["id"] == leader_one_kr
    assert own_smart_kr_response.status_code == 200
    assert own_smart_kr_response.json()["id"] == leader_one_kr
    assert foreign_smart_kr_response.status_code == 404

    assert alerts_response.status_code == 200
    assert [item["id"] for item in alerts_response.json()] == [leader_one_alert]
    assert open_alerts_response.status_code == 200
    assert [item["id"] for item in open_alerts_response.json()] == [leader_one_alert]
    assert own_alert_response.status_code == 200
    assert own_alert_response.json()["id"] == leader_one_alert
    assert foreign_alert_response.status_code == 404
    assert foreign_alerts_by_user_response.status_code == 200
    assert foreign_alerts_by_user_response.json() == []

    assert dashboard_summary_response.status_code == 200
    summary = dashboard_summary_response.json()
    assert summary["total_objectives"] == 1
    assert summary["total_key_results"] == 1
    assert summary["total_indicators"] == 1

    assert dashboard_leaders_response.status_code == 200
    assert len(dashboard_leaders_response.json()) == 1
    assert dashboard_leaders_response.json()[0]["leader_id"] == leader_one["id"]

    assert dashboard_perspectives_response.status_code == 200
    assert len(dashboard_perspectives_response.json()) == 1
    assert dashboard_perspectives_response.json()[0]["total_objectives"] == 1
    assert dashboard_perspectives_response.json()[0]["total_key_results"] == 1
    assert dashboard_perspectives_response.json()[0]["total_indicators"] == 1


async def _create_user(client: AsyncClient, email: str, name: str, role: str) -> dict[str, int | str]:
    area_response = await client.post("/api/v1/areas/", json={"name": f"Area {name}", "description": None})
    assert area_response.status_code == 201

    user_response = await client.post(
        "/api/v1/users/",
        json={
            "area_id": area_response.json()["id"],
            "name": name,
            "email": email,
            "password": "test",
            "role": role,
            "is_active": True,
        },
    )
    assert user_response.status_code == 201
    return user_response.json()


async def _create_indicator_for_user(client: AsyncClient, user_id: int, indicator_name: str) -> int:
    strategic_period_response = await client.post(
        "/api/v1/strategic-periods/",
        json={
            "name": f"BSC {indicator_name}",
            "year": 2026,
            "start_date": "2026-01-01",
            "end_date": "2026-12-31",
            "status": "ACTIVE",
        },
    )
    assert strategic_period_response.status_code == 201

    perspective_response = await client.post(
        "/api/v1/perspectives/",
        json={
            "strategic_period_id": strategic_period_response.json()["id"],
            "name": f"Perspectiva {indicator_name}",
            "description": None,
        },
    )
    assert perspective_response.status_code == 201

    objective_response = await client.post(
        "/api/v1/objectives/",
        json={
            "perspective_id": perspective_response.json()["id"],
            "responsible_user_id": user_id,
            "title": f"Objetivo {indicator_name}",
            "description": None,
        },
    )
    assert objective_response.status_code == 201

    key_result_response = await client.post(
        "/api/v1/key-results/",
        json={
            "objective_id": objective_response.json()["id"],
            "title": f"KR {indicator_name}",
            "description": None,
            "target_date": "2026-12-31",
        },
    )
    assert key_result_response.status_code == 201

    indicator_type_response = await client.post("/api/v1/indicator-types/", json={"name": f"TYPE_{indicator_name}"})
    assert indicator_type_response.status_code == 201

    periodicity_response = await client.post("/api/v1/periodicities/", json={"name": f"PER_{indicator_name}", "days_interval": 30})
    assert periodicity_response.status_code == 201

    indicator_response = await client.post(
        "/api/v1/indicators/",
        json={
            "key_result_id": key_result_response.json()["id"],
            "assigned_user_id": user_id,
            "name": indicator_name,
            "description": None,
            "formula_expression": "(a / b) * 100",
            "target_value": 20,
            "indicator_type_id": indicator_type_response.json()["id"],
            "periodicity_id": periodicity_response.json()["id"],
            "start_date": "2026-01-01",
            "end_date": "2026-12-31",
            "is_active": True,
            "target_direction": "GREATER_IS_BETTER",
            "allow_multiple_submissions": True,
        },
    )
    assert indicator_response.status_code == 201
    return indicator_response.json()["id"]


async def _create_shared_objective(client: AsyncClient, title: str) -> int:
    strategic_period_response = await client.post(
        "/api/v1/strategic-periods/",
        json={
            "name": f"BSC {title}",
            "year": 2026,
            "start_date": "2026-01-01",
            "end_date": "2026-12-31",
            "status": "ACTIVE",
        },
    )
    assert strategic_period_response.status_code == 201

    perspective_response = await client.post(
        "/api/v1/perspectives/",
        json={
            "strategic_period_id": strategic_period_response.json()["id"],
            "name": f"Perspectiva {title}",
            "description": None,
        },
    )
    assert perspective_response.status_code == 201

    objective_response = await client.post(
        "/api/v1/objectives/",
        json={
            "perspective_id": perspective_response.json()["id"],
            "responsible_user_id": None,
            "title": title,
            "description": None,
        },
    )
    assert objective_response.status_code == 201
    return objective_response.json()["id"]


async def _create_key_result_with_indicator(
    client: AsyncClient,
    objective_id: int,
    user_id: int,
    key_result_title: str,
    indicator_name: str,
) -> tuple[int, int]:
    key_result_response = await client.post(
        "/api/v1/key-results/",
        json={
            "objective_id": objective_id,
            "title": key_result_title,
            "description": None,
            "target_date": "2026-12-31",
        },
    )
    assert key_result_response.status_code == 201

    indicator_type_response = await client.post("/api/v1/indicator-types/", json={"name": f"TYPE_{indicator_name}"})
    assert indicator_type_response.status_code == 201

    periodicity_response = await client.post("/api/v1/periodicities/", json={"name": f"PER_{indicator_name}", "days_interval": 30})
    assert periodicity_response.status_code == 201

    indicator_response = await client.post(
        "/api/v1/indicators/",
        json={
            "key_result_id": key_result_response.json()["id"],
            "assigned_user_id": user_id,
            "name": indicator_name,
            "description": None,
            "formula_expression": "(a / b) * 100",
            "target_value": 20,
            "indicator_type_id": indicator_type_response.json()["id"],
            "periodicity_id": periodicity_response.json()["id"],
            "start_date": "2026-01-01",
            "end_date": "2026-12-31",
            "is_active": True,
            "target_direction": "GREATER_IS_BETTER",
            "allow_multiple_submissions": True,
        },
    )
    assert indicator_response.status_code == 201
    return key_result_response.json()["id"], indicator_response.json()["id"]


async def _create_indicator_variable(client: AsyncClient, indicator_id: int, code: str) -> int:
    variable_type_response = await client.post("/api/v1/variable-types/", json={"name": f"VAR_{code}"})
    assert variable_type_response.status_code == 201

    variable_response = await client.post(
        "/api/v1/indicator-variables/",
        json={
            "indicator_id": indicator_id,
            "code": code,
            "name": code,
            "description": None,
            "variable_type_id": variable_type_response.json()["id"],
            "default_value": None,
            "is_required": True,
        },
    )
    assert variable_response.status_code == 201
    return variable_response.json()["id"]


async def _create_alert(client: AsyncClient, indicator_id: int, user_id: int, title: str) -> int:
    response = await client.post(
        "/api/v1/alerts/",
        json={
            "alert_type": "TARGET_NOT_MET",
            "title": title,
            "message": None,
            "severity": "MEDIUM",
            "indicator_id": indicator_id,
            "assigned_user_id": user_id,
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


async def _auth_headers(client: AsyncClient, email: str, password: str) -> dict[str, str]:
    response = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
