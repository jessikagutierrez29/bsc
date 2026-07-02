"""
Endpoints de areas.

Permite consultar y mantener las areas del sistema.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.area import AreaCreate, AreaRead, AreaUpdate
from app.services.area_service import area_service

router = APIRouter()


@router.get("/", response_model=list[AreaRead])
def list_areas(db: Annotated[Session, Depends(get_db)], skip: int = 0, limit: int = 100):
    """
    Lista las areas registradas.
    """
    return area_service.get_multi(db, skip=skip, limit=limit)


@router.get("/{area_id}", response_model=AreaRead)
def get_area(area_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Busca un area por su id.
    """
    area = area_service.get(db, area_id)
    if area is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Area not found")
    return area


@router.post("/", response_model=AreaRead, status_code=status.HTTP_201_CREATED)
def create_area(area_in: AreaCreate, db: Annotated[Session, Depends(get_db)]):
    """
    Crea un area nueva.
    """
    return area_service.create(db, area_in)


@router.put("/{area_id}", response_model=AreaRead)
def update_area(area_id: int, area_in: AreaUpdate, db: Annotated[Session, Depends(get_db)]):
    """
    Actualiza un area existente.
    """
    area = area_service.get(db, area_id)
    if area is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Area not found")
    return area_service.update(db, area, area_in)


@router.delete("/{area_id}", response_model=AreaRead)
def delete_area(area_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Elimina un area por su id.
    """
    area = area_service.delete(db, area_id)
    if area is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Area not found")
    return area
