"""
Endpoints de perspectivas.

Permite consultar y mantener las perspectivas.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.perspective import PerspectiveCreate, PerspectiveRead, PerspectiveUpdate
from app.services.perspective_service import perspective_service

router = APIRouter()


@router.get("/", response_model=list[PerspectiveRead])
def list_perspectives(db: Annotated[Session, Depends(get_db)], skip: int = 0, limit: int = 100):
    """
    Lista las perspectivas.
    """
    return perspective_service.get_multi(db, skip=skip, limit=limit)


@router.get("/{perspective_id}", response_model=PerspectiveRead)
def get_perspective(perspective_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Busca una perspectiva por su id.
    """
    item = perspective_service.get(db, perspective_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Perspective not found")
    return item


@router.post("/", response_model=PerspectiveRead, status_code=status.HTTP_201_CREATED)
def create_perspective(item_in: PerspectiveCreate, db: Annotated[Session, Depends(get_db)]):
    """
    Crea una perspectiva nueva.
    """
    return perspective_service.create(db, item_in)


@router.put("/{perspective_id}", response_model=PerspectiveRead)
def update_perspective(perspective_id: int, item_in: PerspectiveUpdate, db: Annotated[Session, Depends(get_db)]):
    """
    Actualiza una perspectiva existente.
    """
    item = perspective_service.get(db, perspective_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Perspective not found")
    return perspective_service.update(db, item, item_in)


@router.delete("/{perspective_id}", response_model=PerspectiveRead)
def delete_perspective(perspective_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Elimina una perspectiva por su id.
    """
    item = perspective_service.delete(db, perspective_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Perspective not found")
    return item
