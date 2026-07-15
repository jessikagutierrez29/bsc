"""
Endpoints funcionales SMART del BSC.

Permiten consultar Objetivo SMART -> KR -> medicion sin exponer Indicator como
concepto de negocio.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.smart_bsc import SmartKeyResultRead, SmartObjectiveRead
from app.services.smart_bsc_service import smart_bsc_service

router = APIRouter()

# TODO: aplicar require_roles en una fase posterior cuando se cierre la matriz
# de permisos SMART. En esta fase se conserva el patron actual de endpoints.


@router.get("/objectives", response_model=list[SmartObjectiveRead])
def list_smart_objectives(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    Lista objetivos SMART con sus KR y medicion funcional.
    """
    return smart_bsc_service.get_objectives_tree(db, current_user)


@router.get("/objectives/{objective_id}", response_model=SmartObjectiveRead)
def get_smart_objective(
    objective_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    Obtiene el detalle funcional de un objetivo SMART.
    """
    objective = smart_bsc_service.get_objective_detail(db, objective_id, current_user)
    if objective is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Smart objective not found")
    return objective


@router.get("/key-results/{key_result_id}", response_model=SmartKeyResultRead)
def get_smart_key_result(
    key_result_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    Obtiene el detalle funcional de un KR.
    """
    key_result = smart_bsc_service.get_key_result_detail(db, key_result_id, current_user)
    if key_result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Smart key result not found")
    return key_result
