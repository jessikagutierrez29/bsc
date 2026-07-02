"""
Endpoints de periodos estrategicos.

Permite consultar y mantener los periodos estrategicos.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.strategic_period import StrategicPeriodCreate, StrategicPeriodRead, StrategicPeriodUpdate
from app.services.strategic_period_service import strategic_period_service

router = APIRouter()


@router.get("/", response_model=list[StrategicPeriodRead])
def list_strategic_periods(db: Annotated[Session, Depends(get_db)], skip: int = 0, limit: int = 100):
    """
    Lista los periodos estrategicos.
    """
    return strategic_period_service.get_multi(db, skip=skip, limit=limit)


@router.get("/{strategic_period_id}", response_model=StrategicPeriodRead)
def get_strategic_period(strategic_period_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Busca un periodo estrategico por su id.
    """
    item = strategic_period_service.get(db, strategic_period_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Strategic period not found")
    return item


@router.post("/", response_model=StrategicPeriodRead, status_code=status.HTTP_201_CREATED)
def create_strategic_period(item_in: StrategicPeriodCreate, db: Annotated[Session, Depends(get_db)]):
    """
    Crea un periodo estrategico nuevo.
    """
    return strategic_period_service.create(db, item_in)


@router.put("/{strategic_period_id}", response_model=StrategicPeriodRead)
def update_strategic_period(
    strategic_period_id: int,
    item_in: StrategicPeriodUpdate,
    db: Annotated[Session, Depends(get_db)],
):
    """
    Actualiza un periodo estrategico existente.
    """
    item = strategic_period_service.get(db, strategic_period_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Strategic period not found")
    return strategic_period_service.update(db, item, item_in)


@router.delete("/{strategic_period_id}", response_model=StrategicPeriodRead)
def delete_strategic_period(strategic_period_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Elimina un periodo estrategico por su id.
    """
    item = strategic_period_service.delete(db, strategic_period_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Strategic period not found")
    return item
