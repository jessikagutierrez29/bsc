"""
Endpoints de variables de indicador.

Permite consultar y mantener las variables de indicador.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.indicator_variable import IndicatorVariableCreate, IndicatorVariableRead, IndicatorVariableUpdate
from app.services.indicator_variable_service import indicator_variable_service

router = APIRouter()


@router.get("/", response_model=list[IndicatorVariableRead])
def list_indicator_variables(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    skip: int = 0,
    limit: int = 100,
):
    """
    Lista las variables de indicador.
    """
    return indicator_variable_service.get_multi_visible_for_user(db, current_user=current_user, skip=skip, limit=limit)


@router.get("/{indicator_variable_id}", response_model=IndicatorVariableRead)
def get_indicator_variable(
    indicator_variable_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    Busca una variable de indicador por su id.
    """
    item = indicator_variable_service.get_visible_for_user(db, indicator_variable_id, current_user)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Indicator variable not found")
    return item


@router.post("/", response_model=IndicatorVariableRead, status_code=status.HTTP_201_CREATED)
def create_indicator_variable(item_in: IndicatorVariableCreate, db: Annotated[Session, Depends(get_db)]):
    """
    Crea una variable de indicador nueva.
    """
    return indicator_variable_service.create(db, item_in)


@router.put("/{indicator_variable_id}", response_model=IndicatorVariableRead)
def update_indicator_variable(
    indicator_variable_id: int,
    item_in: IndicatorVariableUpdate,
    db: Annotated[Session, Depends(get_db)],
):
    """
    Actualiza una variable de indicador existente.
    """
    item = indicator_variable_service.get(db, indicator_variable_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Indicator variable not found")
    return indicator_variable_service.update(db, item, item_in)


@router.delete("/{indicator_variable_id}", response_model=IndicatorVariableRead)
def delete_indicator_variable(indicator_variable_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Elimina una variable de indicador por su id.
    """
    item = indicator_variable_service.delete(db, indicator_variable_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Indicator variable not found")
    return item
