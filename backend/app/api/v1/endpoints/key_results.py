"""
Endpoints de key results.

Permite consultar y mantener los key results.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.key_result import KeyResultCreate, KeyResultRead, KeyResultUpdate
from app.services.key_result_service import key_result_service

router = APIRouter()


@router.get("/", response_model=list[KeyResultRead])
def list_key_results(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    skip: int = 0,
    limit: int = 100,
):
    """
    Lista los key results.
    """
    return key_result_service.get_multi_visible_for_user(db, current_user=current_user, skip=skip, limit=limit)


@router.get("/{key_result_id}", response_model=KeyResultRead)
def get_key_result(
    key_result_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    Busca un key result por su id.
    """
    item = key_result_service.get_visible_for_user(db, key_result_id, current_user)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Key result not found")
    return item


@router.post("/", response_model=KeyResultRead, status_code=status.HTTP_201_CREATED)
def create_key_result(item_in: KeyResultCreate, db: Annotated[Session, Depends(get_db)]):
    """
    Crea un key result nuevo.
    """
    return key_result_service.create(db, item_in)


@router.put("/{key_result_id}", response_model=KeyResultRead)
def update_key_result(key_result_id: int, item_in: KeyResultUpdate, db: Annotated[Session, Depends(get_db)]):
    """
    Actualiza un key result existente.
    """
    item = key_result_service.get(db, key_result_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Key result not found")
    return key_result_service.update(db, item, item_in)


@router.delete("/{key_result_id}", response_model=KeyResultRead)
def delete_key_result(key_result_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Elimina un key result por su id.
    """
    item = key_result_service.delete(db, key_result_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Key result not found")
    return item
