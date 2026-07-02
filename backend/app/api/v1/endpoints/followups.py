"""
Endpoints de seguimientos.

Permite registrar valores y calcular resultados de indicadores.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.followup import FollowupHistoryRow, FollowupSubmitRequest, FollowupSubmitResponse
from app.services.followup_service import FollowupServiceError, followup_service

router = APIRouter()


@router.post("/{followup_period_id}/submit", response_model=FollowupSubmitResponse, status_code=status.HTTP_201_CREATED)
def submit_followup(
    followup_period_id: int,
    request: FollowupSubmitRequest,
    db: Annotated[Session, Depends(get_db)],
    submitted_by: int = Query(1, description="Usuario que registra el seguimiento. Temporal hasta tener login."),
):
    """
    Registra los valores de un seguimiento y calcula el resultado.
    """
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
def get_indicator_history(indicator_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Consulta el historico reportado de un indicador.
    """
    return followup_service.get_indicator_history(db, indicator_id)
