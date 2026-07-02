"""
Endpoints de periodicidades.

Permite consultar y mantener las periodicidades.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.periodicity import PeriodicityCreate, PeriodicityRead, PeriodicityUpdate
from app.services.periodicity_service import periodicity_service

router = APIRouter()


@router.get("/", response_model=list[PeriodicityRead])
def list_periodicities(db: Annotated[Session, Depends(get_db)], skip: int = 0, limit: int = 100):
    """
    Lista las periodicidades.
    """
    return periodicity_service.get_multi(db, skip=skip, limit=limit)


@router.get("/{periodicity_id}", response_model=PeriodicityRead)
def get_periodicity(periodicity_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Busca una periodicidad por su id.
    """
    item = periodicity_service.get(db, periodicity_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Periodicity not found")
    return item


@router.post("/", response_model=PeriodicityRead, status_code=status.HTTP_201_CREATED)
def create_periodicity(item_in: PeriodicityCreate, db: Annotated[Session, Depends(get_db)]):
    """
    Crea una periodicidad nueva.
    """
    return periodicity_service.create(db, item_in)


@router.put("/{periodicity_id}", response_model=PeriodicityRead)
def update_periodicity(periodicity_id: int, item_in: PeriodicityUpdate, db: Annotated[Session, Depends(get_db)]):
    """
    Actualiza una periodicidad existente.
    """
    item = periodicity_service.get(db, periodicity_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Periodicity not found")
    return periodicity_service.update(db, item, item_in)


@router.delete("/{periodicity_id}", response_model=PeriodicityRead)
def delete_periodicity(periodicity_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Elimina una periodicidad por su id.
    """
    item = periodicity_service.delete(db, periodicity_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Periodicity not found")
    return item
