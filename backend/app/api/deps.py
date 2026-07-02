"""
Dependencias de la API.

Contiene la sesion de base de datos y dependencias de autenticacion.
"""

from collections.abc import Callable, Generator
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.database import SessionLocal
from app.models.enums import UserRole
from app.models.user import User
from app.services.auth_service import auth_service

settings = get_settings()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")


def get_db() -> Generator[Session, None, None]:
    """
    Entrega una sesion de base de datos por request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    """
    Obtiene el usuario autenticado.
    """
    return auth_service.get_current_user(db, token)


def require_roles(*roles: UserRole) -> Callable[[User], User]:
    """
    Crea una dependencia para validar roles.
    """

    def role_checker(current_user: Annotated[User, Depends(get_current_user)]) -> User:
        """
        Valida que el usuario tenga alguno de los roles permitidos.
        """
        if current_user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No tiene permisos para esta accion")
        return current_user

    return role_checker


def require_quality(current_user: Annotated[User, Depends(require_roles(UserRole.QUALITY))]) -> User:
    """
    Permite acceso solo a calidad.
    """
    return current_user


def require_leader(current_user: Annotated[User, Depends(require_roles(UserRole.LEADER))]) -> User:
    """
    Permite acceso solo a lideres.
    """
    return current_user


def require_management(current_user: Annotated[User, Depends(require_roles(UserRole.MANAGEMENT))]) -> User:
    """
    Permite acceso solo a gerencia.
    """
    return current_user
