"""
Endpoints de recursos.

Permite consultar y mantener los recursos de los key results.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.resource import ResourceCreate, ResourceResponse, ResourceUpdate
from app.services.resource_service import resource_service

router = APIRouter()


@router.get("/", response_model=list[ResourceResponse])
def list_resources(db: Annotated[Session, Depends(get_db)], skip: int = 0, limit: int = 100):
    """
    Lista los recursos registrados.
    """
    return resource_service.get_multi(db, skip=skip, limit=limit)


@router.get("/by-key-result/{key_result_id}", response_model=list[ResourceResponse])
def list_resources_by_key_result(key_result_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Lista recursos por key result.
    """
    return resource_service.get_by_key_result(db, key_result_id)


@router.get("/{resource_id}", response_model=ResourceResponse)
def get_resource(resource_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Busca un recurso por su id.
    """
    resource = resource_service.get(db, resource_id)
    if resource is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource not found")
    return resource


@router.post("/", response_model=ResourceResponse, status_code=status.HTTP_201_CREATED)
def create_resource(resource_in: ResourceCreate, db: Annotated[Session, Depends(get_db)]):
    """
    Crea un recurso nuevo.
    """
    return resource_service.create(db, resource_in)


@router.put("/{resource_id}", response_model=ResourceResponse)
def update_resource(resource_id: int, resource_in: ResourceUpdate, db: Annotated[Session, Depends(get_db)]):
    """
    Actualiza un recurso existente.
    """
    resource = resource_service.get(db, resource_id)
    if resource is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource not found")
    return resource_service.update(db, resource, resource_in)


@router.delete("/{resource_id}", response_model=ResourceResponse)
def delete_resource(resource_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Elimina un recurso por su id.
    """
    resource = resource_service.delete(db, resource_id)
    if resource is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource not found")
    return resource
