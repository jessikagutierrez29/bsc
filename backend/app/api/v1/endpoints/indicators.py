"""
Endpoints de indicadores.

Permite consultar y mantener los indicadores.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.indicator import IndicatorCreate, IndicatorRead, IndicatorUpdate
from app.services.indicator_service import indicator_service

router = APIRouter()


@router.get("/", response_model=list[IndicatorRead])
def list_indicators(db: Annotated[Session, Depends(get_db)], skip: int = 0, limit: int = 100):
    """
    Lista los indicadores.
    """
    return indicator_service.get_multi(db, skip=skip, limit=limit)


@router.get("/{indicator_id}", response_model=IndicatorRead)
def get_indicator(indicator_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Busca un indicador por su id.
    """
    item = indicator_service.get(db, indicator_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Indicator not found")
    return item


@router.post("/", response_model=IndicatorRead, status_code=status.HTTP_201_CREATED)
def create_indicator(item_in: IndicatorCreate, db: Annotated[Session, Depends(get_db)]):
    """
    Crea un indicador nuevo.
    """
    return indicator_service.create(db, item_in)


@router.put("/{indicator_id}", response_model=IndicatorRead)
def update_indicator(indicator_id: int, item_in: IndicatorUpdate, db: Annotated[Session, Depends(get_db)]):
    """
    Actualiza un indicador existente.
    """
    item = indicator_service.get(db, indicator_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Indicator not found")
    return indicator_service.update(db, item, item_in)


@router.delete("/{indicator_id}", response_model=IndicatorRead)
def delete_indicator(indicator_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Elimina un indicador por su id.
    """
    item = indicator_service.delete(db, indicator_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Indicator not found")
    return item
