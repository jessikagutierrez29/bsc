"""
Endpoints de tipos de variable.

Permite consultar y mantener los tipos de variable.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.variable_type import VariableTypeCreate, VariableTypeRead, VariableTypeUpdate
from app.services.variable_type_service import variable_type_service

router = APIRouter()


@router.get("/", response_model=list[VariableTypeRead])
def list_variable_types(db: Annotated[Session, Depends(get_db)], skip: int = 0, limit: int = 100):
    """
    Lista los tipos de variable.
    """
    return variable_type_service.get_multi(db, skip=skip, limit=limit)


@router.get("/{variable_type_id}", response_model=VariableTypeRead)
def get_variable_type(variable_type_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Busca un tipo de variable por su id.
    """
    item = variable_type_service.get(db, variable_type_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Variable type not found")
    return item


@router.post("/", response_model=VariableTypeRead, status_code=status.HTTP_201_CREATED)
def create_variable_type(item_in: VariableTypeCreate, db: Annotated[Session, Depends(get_db)]):
    """
    Crea un tipo de variable nuevo.
    """
    return variable_type_service.create(db, item_in)


@router.put("/{variable_type_id}", response_model=VariableTypeRead)
def update_variable_type(variable_type_id: int, item_in: VariableTypeUpdate, db: Annotated[Session, Depends(get_db)]):
    """
    Actualiza un tipo de variable existente.
    """
    item = variable_type_service.get(db, variable_type_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Variable type not found")
    return variable_type_service.update(db, item, item_in)


@router.delete("/{variable_type_id}", response_model=VariableTypeRead)
def delete_variable_type(variable_type_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Elimina un tipo de variable por su id.
    """
    item = variable_type_service.delete(db, variable_type_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Variable type not found")
    return item
