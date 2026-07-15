"""
Endpoints de indicadores.

Permite consultar y mantener los indicadores.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.indicator import IndicatorCreate, IndicatorRead, IndicatorUpdate
from app.services.indicator_service import IndicatorServiceError, indicator_service

router = APIRouter()


@router.get("/", response_model=list[IndicatorRead])
def list_indicators(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    skip: int = 0,
    limit: int = 100,
):
    """
    Lista los indicadores.
    """
    return indicator_service.get_multi_visible_for_user(db, current_user=current_user, skip=skip, limit=limit)


@router.get("/{indicator_id}", response_model=IndicatorRead)
def get_indicator(
    indicator_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    Busca un indicador por su id.
    """
    item = indicator_service.get_visible_for_user(db, indicator_id, current_user)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Indicator not found")
    return item


@router.post("/", response_model=IndicatorRead, status_code=status.HTTP_201_CREATED)
def create_indicator(item_in: IndicatorCreate, db: Annotated[Session, Depends(get_db)]):
    """
    Crea un indicador nuevo.
    """
    try:
        return indicator_service.create(db, item_in)
    except IndicatorServiceError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.put("/{indicator_id}", response_model=IndicatorRead)
def update_indicator(indicator_id: int, item_in: IndicatorUpdate, db: Annotated[Session, Depends(get_db)]):
    """
    Actualiza un indicador existente.
    """
    item = indicator_service.get(db, indicator_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Indicator not found")
    try:
        return indicator_service.update(db, item, item_in)
    except IndicatorServiceError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.delete("/{indicator_id}", response_model=IndicatorRead)
def delete_indicator(indicator_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Elimina un indicador por su id.
    """
    item = indicator_service.delete(db, indicator_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Indicator not found")
    return item
