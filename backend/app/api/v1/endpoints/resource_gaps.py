"""
Endpoints de brechas de recursos.

Permite consultar y mantener las brechas de los recursos.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.resource_gap import ResourceGapCreate, ResourceGapResponse, ResourceGapUpdate
from app.services.resource_gap_service import resource_gap_service

router = APIRouter()


@router.get("/", response_model=list[ResourceGapResponse])
def list_resource_gaps(db: Annotated[Session, Depends(get_db)], skip: int = 0, limit: int = 100):
    """
    Lista las brechas registradas.
    """
    return resource_gap_service.get_multi(db, skip=skip, limit=limit)


@router.get("/by-resource/{resource_id}", response_model=list[ResourceGapResponse])
def list_resource_gaps_by_resource(resource_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Lista brechas por recurso.
    """
    return resource_gap_service.get_by_resource(db, resource_id)


@router.get("/open", response_model=list[ResourceGapResponse])
def list_open_resource_gaps(db: Annotated[Session, Depends(get_db)]):
    """
    Lista brechas que siguen abiertas.
    """
    return resource_gap_service.get_open_gaps(db)


@router.get("/{resource_gap_id}", response_model=ResourceGapResponse)
def get_resource_gap(resource_gap_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Busca una brecha por su id.
    """
    resource_gap = resource_gap_service.get(db, resource_gap_id)
    if resource_gap is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource gap not found")
    return resource_gap


@router.post("/", response_model=ResourceGapResponse, status_code=status.HTTP_201_CREATED)
def create_resource_gap(resource_gap_in: ResourceGapCreate, db: Annotated[Session, Depends(get_db)]):
    """
    Crea una brecha nueva.
    """
    return resource_gap_service.create(db, resource_gap_in)


@router.put("/{resource_gap_id}", response_model=ResourceGapResponse)
def update_resource_gap(
    resource_gap_id: int,
    resource_gap_in: ResourceGapUpdate,
    db: Annotated[Session, Depends(get_db)],
):
    """
    Actualiza una brecha existente.
    """
    resource_gap = resource_gap_service.get(db, resource_gap_id)
    if resource_gap is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource gap not found")
    return resource_gap_service.update(db, resource_gap, resource_gap_in)


@router.delete("/{resource_gap_id}", response_model=ResourceGapResponse)
def delete_resource_gap(resource_gap_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Elimina una brecha por su id.
    """
    resource_gap = resource_gap_service.delete(db, resource_gap_id)
    if resource_gap is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource gap not found")
    return resource_gap
