"""
Endpoints de alertas.

Permite consultar, crear y cerrar alertas del sistema.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.alert import AlertCreate, AlertResponse, AlertUpdate
from app.services.alert_service import alert_service

router = APIRouter()


@router.get("/", response_model=list[AlertResponse])
def list_alerts(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    skip: int = 0,
    limit: int = 100,
):
    """
    Lista las alertas registradas.
    """
    return alert_service.get_multi_visible_for_user(db, current_user=current_user, skip=skip, limit=limit)


@router.get("/open", response_model=list[AlertResponse])
def list_open_alerts(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    Lista alertas abiertas.
    """
    return alert_service.get_open_alerts_visible_for_user(db, current_user=current_user)


@router.get("/by-user/{user_id}", response_model=list[AlertResponse])
def list_alerts_by_user(
    user_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    Lista alertas por usuario asignado.
    """
    return alert_service.get_by_assigned_user_visible_for_user(db, user_id, current_user)


@router.get("/{alert_id}", response_model=AlertResponse)
def get_alert(
    alert_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    Busca una alerta por su id.
    """
    alert = alert_service.get_visible_for_user(db, alert_id, current_user)
    if alert is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    return alert


@router.post("/", response_model=AlertResponse, status_code=status.HTTP_201_CREATED)
def create_alert(alert_in: AlertCreate, db: Annotated[Session, Depends(get_db)]):
    """
    Crea una alerta nueva.
    """
    try:
        return alert_service.create_alert(db, alert_in)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.put("/{alert_id}", response_model=AlertResponse)
def update_alert(
    alert_id: int,
    alert_in: AlertUpdate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    Actualiza una alerta existente.
    """
    alert = alert_service.get_visible_for_user(db, alert_id, current_user)
    if alert is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    return alert_service.update(db, alert, alert_in)


@router.post("/{alert_id}/resolve", response_model=AlertResponse)
def resolve_alert(
    alert_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    Marca una alerta como resuelta.
    """
    visible_alert = alert_service.get_visible_for_user(db, alert_id, current_user)
    if visible_alert is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    alert = alert_service.resolve_alert(db, alert_id)
    if alert is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    return alert


@router.post("/{alert_id}/dismiss", response_model=AlertResponse)
def dismiss_alert(
    alert_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    Descarta una alerta.
    """
    visible_alert = alert_service.get_visible_for_user(db, alert_id, current_user)
    if visible_alert is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    alert = alert_service.dismiss_alert(db, alert_id)
    if alert is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    return alert


@router.post("/generate", response_model=list[AlertResponse])
def generate_alerts(db: Annotated[Session, Depends(get_db)]):
    """
    Genera alertas automaticas basicas.
    """
    return alert_service.generate_alerts(db)
