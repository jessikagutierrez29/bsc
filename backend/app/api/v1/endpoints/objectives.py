"""
Endpoints de objetivos.

Permite consultar y mantener los objetivos.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.objective import ObjectiveCreate, ObjectiveRead, ObjectiveUpdate
from app.services.objective_service import objective_service

router = APIRouter()


@router.get("/", response_model=list[ObjectiveRead])
def list_objectives(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    skip: int = 0,
    limit: int = 100,
):
    """
    Lista los objetivos.
    """
    return objective_service.get_multi_visible_for_user(db, current_user=current_user, skip=skip, limit=limit)


@router.get("/{objective_id}", response_model=ObjectiveRead)
def get_objective(
    objective_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    Busca un objetivo por su id.
    """
    item = objective_service.get_visible_for_user(db, objective_id, current_user)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Objective not found")
    return item


@router.post("/", response_model=ObjectiveRead, status_code=status.HTTP_201_CREATED)
def create_objective(item_in: ObjectiveCreate, db: Annotated[Session, Depends(get_db)]):
    """
    Crea un objetivo nuevo.
    """
    return objective_service.create(db, item_in)


@router.put("/{objective_id}", response_model=ObjectiveRead)
def update_objective(objective_id: int, item_in: ObjectiveUpdate, db: Annotated[Session, Depends(get_db)]):
    """
    Actualiza un objetivo existente.
    """
    item = objective_service.get(db, objective_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Objective not found")
    return objective_service.update(db, item, item_in)


@router.delete("/{objective_id}", response_model=ObjectiveRead)
def delete_objective(objective_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Elimina un objetivo por su id.
    """
    item = objective_service.delete(db, objective_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Objective not found")
    return item
