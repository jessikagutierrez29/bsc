"""
Endpoints de tipos de indicador.

Permite consultar y mantener los tipos de indicador.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.indicator_type import IndicatorTypeCreate, IndicatorTypeRead, IndicatorTypeUpdate
from app.services.indicator_type_service import indicator_type_service

router = APIRouter()


@router.get("/", response_model=list[IndicatorTypeRead])
def list_indicator_types(db: Annotated[Session, Depends(get_db)], skip: int = 0, limit: int = 100):
    """
    Lista los tipos de indicador.
    """
    return indicator_type_service.get_multi(db, skip=skip, limit=limit)


@router.get("/{indicator_type_id}", response_model=IndicatorTypeRead)
def get_indicator_type(indicator_type_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Busca un tipo de indicador por su id.
    """
    item = indicator_type_service.get(db, indicator_type_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Indicator type not found")
    return item


@router.post("/", response_model=IndicatorTypeRead, status_code=status.HTTP_201_CREATED)
def create_indicator_type(item_in: IndicatorTypeCreate, db: Annotated[Session, Depends(get_db)]):
    """
    Crea un tipo de indicador nuevo.
    """
    return indicator_type_service.create(db, item_in)


@router.put("/{indicator_type_id}", response_model=IndicatorTypeRead)
def update_indicator_type(
    indicator_type_id: int,
    item_in: IndicatorTypeUpdate,
    db: Annotated[Session, Depends(get_db)],
):
    """
    Actualiza un tipo de indicador existente.
    """
    item = indicator_type_service.get(db, indicator_type_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Indicator type not found")
    return indicator_type_service.update(db, item, item_in)


@router.delete("/{indicator_type_id}", response_model=IndicatorTypeRead)
def delete_indicator_type(indicator_type_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Elimina un tipo de indicador por su id.
    """
    item = indicator_type_service.delete(db, indicator_type_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Indicator type not found")
    return item
