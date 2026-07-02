"""
Schemas de autenticacion.

Define los datos usados para login y usuario actual.
"""

from app.models.enums import UserRole
from app.schemas.base import ORMBaseModel


class LoginRequest(ORMBaseModel):
    """
    Datos necesarios para iniciar sesion.
    """

    email: str
    password: str


class TokenResponse(ORMBaseModel):
    """
    Respuesta con el token de acceso.
    """

    access_token: str
    token_type: str = "bearer"


class CurrentUserResponse(ORMBaseModel):
    """
    Datos basicos del usuario autenticado.
    """

    id: int
    area_id: int | None = None
    name: str
    email: str
    role: UserRole
    is_active: bool
