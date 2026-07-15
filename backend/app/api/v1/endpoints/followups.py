"""
Endpoints de seguimientos.

Permite registrar valores y calcular resultados de indicadores.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.enums import UserRole
from app.models.indicator_followup_period import IndicatorFollowupPeriod
from app.models.user import User
from app.schemas.followup import FollowupHistoryRow, FollowupSubmitRequest, FollowupSubmitResponse
from app.services.followup_service import FollowupServiceError, followup_service
from app.services.indicator_service import indicator_service

router = APIRouter()


@router.post("/{followup_period_id}/submit", response_model=FollowupSubmitResponse, status_code=status.HTTP_201_CREATED)
def submit_followup(
    followup_period_id: int,
    request: FollowupSubmitRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    submitted_by: int = Query(1, description="Usuario que registra el seguimiento. Temporal hasta tener login."),
):
    """
    Registra los valores de un seguimiento y calcula el resultado.
    """
    followup_period = db.get(IndicatorFollowupPeriod, followup_period_id)
    if followup_period is None or followup_period.indicator is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Followup not found")

    if current_user.role == UserRole.LEADER:
        if followup_period.indicator.assigned_user_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Followup not found")
        submitted_by = current_user.id

    try:
        return followup_service.create_submission(
            db=db,
            followup_period_id=followup_period_id,
            values=request.values,
            submitted_by=submitted_by,
            comments=request.comments,
            evidence=request.evidence,
        )
    except FollowupServiceError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.get("/indicator/{indicator_id}/history", response_model=list[FollowupHistoryRow])
def get_indicator_history(
    indicator_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    Consulta el historico reportado de un indicador.
    """
    indicator = indicator_service.get_visible_for_user(db, indicator_id, current_user)
    if indicator is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Indicator not found")
    return followup_service.get_indicator_history(db, indicator_id)
