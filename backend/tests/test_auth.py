"""
Pruebas de autenticacion.

Valida login con JWT y consulta del usuario actual.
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
    Crea una base en memoria para probar autenticacion.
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
async def test_login_and_get_current_user(client: AsyncClient) -> None:
    """
    Inicia sesion y consulta el usuario actual.
    """
    await _create_user(client)

    login_response = await client.post(
        "/api/v1/auth/login",
        json={"email": "calidad@gen.com", "password": "123456"},
    )

    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    assert token

    me_response = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert me_response.status_code == 200
    user_data = me_response.json()
    assert user_data["email"] == "calidad@gen.com"
    assert user_data["role"] == "QUALITY"


@pytest.mark.anyio
async def test_login_rejects_invalid_credentials(client: AsyncClient) -> None:
    """
    Rechaza credenciales incorrectas.
    """
    await _create_user(client)

    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "calidad@gen.com", "password": "bad-password"},
    )

    assert response.status_code == 401


@pytest.mark.anyio
async def test_me_rejects_invalid_token(client: AsyncClient) -> None:
    """
    Rechaza tokens invalidos.
    """
    response = await client.get("/api/v1/auth/me", headers={"Authorization": "Bearer invalid-token"})

    assert response.status_code == 401


async def _create_user(client: AsyncClient) -> int:
    """
    Crea un usuario de calidad para probar login.
    """
    area_response = await client.post("/api/v1/areas/", json={"name": "Calidad", "description": None})
    assert area_response.status_code == 201

    user_response = await client.post(
        "/api/v1/users/",
        json={
            "area_id": area_response.json()["id"],
            "name": "Usuario Calidad",
            "email": "calidad@gen.com",
            "password": "123456",
            "role": "QUALITY",
            "is_active": True,
        },
    )
    assert user_response.status_code == 201
    return user_response.json()["id"]
