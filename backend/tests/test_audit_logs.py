"""
Pruebas de auditoria.

Valida creacion interna y consultas de registros de auditoria.
"""

from collections.abc import AsyncGenerator, Generator
from decimal import Decimal

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps import get_db
from app.main import app
from app.models import Base
from app.models.enums import AuditAction
from app.services.audit_log_service import audit_log_service


@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    """
    Crea una base en memoria para probar auditoria.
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


def test_create_audit_log_from_service(db_session: Session) -> None:
    """
    Crea un log desde el service.
    """
    audit_log = audit_log_service.log_action(
        db_session,
        table_name="indicators",
        record_id=1,
        action=AuditAction.CREATE,
        changed_by_id=None,
        new_values={"name": "Rotacion", "password": "secret"},
        description="Se creo un indicador.",
    )

    assert audit_log.id is not None
    assert audit_log.table_name == "indicators"
    assert audit_log.new_values == {"name": "Rotacion"}


def test_audit_log_json_values(db_session: Session) -> None:
    """
    Verifica que old_values y new_values se guardan como JSON.
    """
    audit_log = audit_log_service.log_action(
        db_session,
        table_name="indicators",
        record_id=2,
        action=AuditAction.TARGET_CHANGE,
        old_values={"target_value": Decimal("80.5")},
        new_values={"target_value": Decimal("90.25")},
        description="Se cambio la meta.",
    )

    assert audit_log.old_values == {"target_value": "80.5"}
    assert audit_log.new_values == {"target_value": "90.25"}


@pytest.mark.anyio
async def test_get_audit_logs_by_table(client: AsyncClient, db_session: Session) -> None:
    """
    Consulta logs por tabla.
    """
    audit_log_service.log_action(
        db_session,
        table_name="indicators",
        record_id=1,
        action=AuditAction.CREATE,
        new_values={"name": "Rotacion"},
    )

    response = await client.get("/api/v1/audit-logs/by-table/indicators")

    assert response.status_code == 200
    logs = response.json()
    assert len(logs) == 1
    assert logs[0]["table_name"] == "indicators"


@pytest.mark.anyio
async def test_get_audit_logs_by_user(client: AsyncClient, db_session: Session) -> None:
    """
    Consulta logs por usuario.
    """
    audit_log_service.log_action(
        db_session,
        table_name="followup_submissions",
        record_id=5,
        action=AuditAction.FOLLOWUP_SUBMISSION,
        changed_by_id=10,
        new_values={"version": 1},
    )

    response = await client.get("/api/v1/audit-logs/by-user/10")

    assert response.status_code == 200
    logs = response.json()
    assert len(logs) == 1
    assert logs[0]["changed_by_id"] == 10


@pytest.mark.anyio
async def test_get_audit_logs_by_action(client: AsyncClient, db_session: Session) -> None:
    """
    Consulta logs por accion.
    """
    audit_log_service.log_action(
        db_session,
        table_name="alerts",
        record_id=3,
        action=AuditAction.ALERT_RESOLVED,
        new_values={"status": "RESOLVED"},
    )

    response = await client.get("/api/v1/audit-logs/by-action/ALERT_RESOLVED")

    assert response.status_code == 200
    logs = response.json()
    assert len(logs) == 1
    assert logs[0]["action"] == "ALERT_RESOLVED"
