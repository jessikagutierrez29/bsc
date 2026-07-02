"""
Servicio de autenticacion.

Valida credenciales y obtiene el usuario actual.
"""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, decode_access_token, verify_password
from app.models.user import User
from app.repositories.user_repository import user_repository
from app.schemas.auth import LoginRequest, TokenResponse


class AuthService:
    """
    Maneja la logica basica de autenticacion.
    """

    def authenticate_user(self, db: Session, email: str, password: str) -> User | None:
        """
        Valida correo y contrasena.
        """
        user = user_repository.get_by_email(db, email)
        if user is None:
            return None
        if not user.is_active:
            return None
        if not verify_password(password, user.password):
            return None
        return user

    def login(self, db: Session, login_data: LoginRequest) -> TokenResponse:
        """
        Genera un token si las credenciales son validas.
        """
        user = self.authenticate_user(db, login_data.email, login_data.password)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Credenciales invalidas",
                headers={"WWW-Authenticate": "Bearer"},
            )

        token = create_access_token(subject=user.id, extra_data={"role": user.role.value})
        return TokenResponse(access_token=token)

    def get_current_user(self, db: Session, token: str) -> User:
        """
        Obtiene el usuario autenticado desde el token.
        """
        payload = decode_access_token(token)
        if payload is None or payload.get("sub") is None:
            raise self._credentials_exception()

        try:
            user_id = int(payload["sub"])
        except (TypeError, ValueError) as exc:
            raise self._credentials_exception() from exc

        user = user_repository.get(db, user_id)
        if user is None or not user.is_active:
            raise self._credentials_exception()
        return user

    def _credentials_exception(self) -> HTTPException:
        """
        Retorna el error usado cuando el token no es valido.
        """
        return HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No se pudo validar la autenticacion",
            headers={"WWW-Authenticate": "Bearer"},
        )


auth_service = AuthService()
