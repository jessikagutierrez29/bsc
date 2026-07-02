"""
Funciones de seguridad.

Contiene utilidades para contrasenas y tokens JWT.
"""

from datetime import datetime, timedelta, timezone
from typing import Any

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import get_settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    Genera el hash de una contrasena.
    """
    return pwd_context.hash(password)


def get_password_hash(password: str) -> str:
    """
    Mantiene compatibilidad con codigo anterior.
    """
    return hash_password(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifica una contrasena contra su hash.
    """
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except Exception:
        # Permite validar usuarios antiguos que quedaron con contrasena plana.
        return plain_password == hashed_password


def create_access_token(subject: str | int, expires_delta: timedelta | None = None, extra_data: dict[str, Any] | None = None) -> str:
    """
    Crea un token JWT para un usuario.
    """
    settings = get_settings()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    payload: dict[str, Any] = {"sub": str(subject), "exp": expire}
    if extra_data:
        payload.update(extra_data)
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_access_token(token: str) -> dict[str, Any] | None:
    """
    Decodifica un token JWT.
    """
    settings = get_settings()
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        return None
