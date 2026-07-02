"""
Endpoints de usuarios.

Permite consultar y mantener los usuarios del sistema.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.user import UserCreate, UserRead, UserUpdate
from app.services.user_service import user_service

router = APIRouter()


@router.get("/", response_model=list[UserRead])
def list_users(db: Annotated[Session, Depends(get_db)], skip: int = 0, limit: int = 100):
    """
    Lista los usuarios registrados.
    """
    return user_service.get_multi(db, skip=skip, limit=limit)


@router.get("/{user_id}", response_model=UserRead)
def get_user(user_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Busca un usuario por su id.
    """
    user = user_service.get(db, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.post("/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(user_in: UserCreate, db: Annotated[Session, Depends(get_db)]):
    """
    Crea un usuario nuevo.
    """
    return user_service.create(db, user_in)


@router.put("/{user_id}", response_model=UserRead)
def update_user(user_id: int, user_in: UserUpdate, db: Annotated[Session, Depends(get_db)]):
    """
    Actualiza un usuario existente.
    """
    user = user_service.get(db, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user_service.update(db, user, user_in)


@router.delete("/{user_id}", response_model=UserRead)
def delete_user(user_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Elimina un usuario por su id.
    """
    user = user_service.delete(db, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user
