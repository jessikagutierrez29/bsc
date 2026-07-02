"""
Endpoints de autenticacion.

Permite iniciar sesion y consultar el usuario actual.
"""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.auth import CurrentUserResponse, LoginRequest, TokenResponse
from app.services.auth_service import auth_service

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
def login(login_data: LoginRequest, db: Annotated[Session, Depends(get_db)]):
    """
    Inicia sesion y retorna un token.
    """
    return auth_service.login(db, login_data)


@router.get("/me", response_model=CurrentUserResponse)
def get_me(current_user: Annotated[User, Depends(get_current_user)]):
    """
    Retorna el usuario autenticado.
    """
    return current_user
