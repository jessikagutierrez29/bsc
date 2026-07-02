"""
Endpoints de acciones estrategicas.

Permite consultar y mantener acciones del BSC.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.strategic_action import StrategicActionCreate, StrategicActionResponse, StrategicActionUpdate
from app.services.strategic_action_service import strategic_action_service

router = APIRouter()


@router.get("/", response_model=list[StrategicActionResponse])
def list_strategic_actions(db: Annotated[Session, Depends(get_db)], skip: int = 0, limit: int = 100):
    """
    Lista las acciones registradas.
    """
    return strategic_action_service.get_multi(db, skip=skip, limit=limit)


@router.get("/by-key-result/{key_result_id}", response_model=list[StrategicActionResponse])
def list_actions_by_key_result(key_result_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Lista acciones por key result.
    """
    return strategic_action_service.get_by_key_result(db, key_result_id)


@router.get("/by-gap/{gap_id}", response_model=list[StrategicActionResponse])
def list_actions_by_gap(gap_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Lista acciones por brecha.
    """
    return strategic_action_service.get_by_gap(db, gap_id)


@router.get("/overdue", response_model=list[StrategicActionResponse])
def list_overdue_actions(db: Annotated[Session, Depends(get_db)]):
    """
    Lista acciones vencidas.
    """
    return strategic_action_service.get_overdue_actions(db)


@router.get("/{action_id}", response_model=StrategicActionResponse)
def get_strategic_action(action_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Busca una accion por su id.
    """
    action = strategic_action_service.get(db, action_id)
    if action is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Strategic action not found")
    return action


@router.post("/", response_model=StrategicActionResponse, status_code=status.HTTP_201_CREATED)
def create_strategic_action(action_in: StrategicActionCreate, db: Annotated[Session, Depends(get_db)]):
    """
    Crea una accion nueva.
    """
    try:
        return strategic_action_service.create(db, action_in)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.put("/{action_id}", response_model=StrategicActionResponse)
def update_strategic_action(
    action_id: int,
    action_in: StrategicActionUpdate,
    db: Annotated[Session, Depends(get_db)],
):
    """
    Actualiza una accion existente.
    """
    action = strategic_action_service.get(db, action_id)
    if action is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Strategic action not found")

    try:
        return strategic_action_service.update(db, action, action_in)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.delete("/{action_id}", response_model=StrategicActionResponse)
def delete_strategic_action(action_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Elimina una accion por su id.
    """
    action = strategic_action_service.delete(db, action_id)
    if action is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Strategic action not found")
    return action
