"""
Endpoints de actualizaciones de acciones.

Permite registrar y consultar avances de acciones.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.strategic_action_update import StrategicActionUpdateCreate, StrategicActionUpdateResponse
from app.services.strategic_action_service import strategic_action_service
from app.services.strategic_action_update_service import strategic_action_update_service

router = APIRouter()


@router.get("/by-action/{action_id}", response_model=list[StrategicActionUpdateResponse])
def list_updates_by_action(action_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Lista actualizaciones por accion.
    """
    return strategic_action_update_service.get_by_action(db, action_id)


@router.post("/", response_model=StrategicActionUpdateResponse, status_code=status.HTTP_201_CREATED)
def create_strategic_action_update(update_in: StrategicActionUpdateCreate, db: Annotated[Session, Depends(get_db)]):
    """
    Crea una actualizacion de accion.
    """
    action = strategic_action_service.get(db, update_in.strategic_action_id)
    if action is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Strategic action not found")

    try:
        update = strategic_action_update_service.create(db, update_in)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    strategic_action_service.update(
        db,
        action,
        {
            "progress_percentage": update.progress_percentage,
            "status": update.status,
        },
    )
    return update
