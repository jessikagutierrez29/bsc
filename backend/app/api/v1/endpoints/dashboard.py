"""
Endpoints del dashboard.

Permite consultar informacion general del BSC.
"""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.dashboard import (
    DashboardSummaryResponse,
    IndicatorAtRiskResponse,
    LeaderDashboardResponse,
    PendingFollowupResponse,
    PerspectiveDashboardResponse,
    TopPerformerDashboardResponse,
)
from app.services.dashboard_service import dashboard_service

router = APIRouter()


@router.get("/summary", response_model=DashboardSummaryResponse)
def get_summary(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    Obtiene el resumen general del BSC.
    """
    return dashboard_service.get_summary(db, current_user=current_user)


@router.get("/perspectives", response_model=list[PerspectiveDashboardResponse])
def get_perspectives(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    Obtiene el cumplimiento por perspectiva.
    """
    return dashboard_service.get_perspectives(db, current_user=current_user)


@router.get("/leaders", response_model=list[LeaderDashboardResponse])
def get_leaders(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    Obtiene el cumplimiento por lider.
    """
    return dashboard_service.get_leaders(db, current_user=current_user)


@router.get("/indicators-at-risk", response_model=list[IndicatorAtRiskResponse])
def get_indicators_at_risk(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    Obtiene indicadores en riesgo.
    """
    return dashboard_service.get_indicators_at_risk(db, current_user=current_user)


@router.get("/pending-followups", response_model=list[PendingFollowupResponse])
def get_pending_followups(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """
    Obtiene seguimientos pendientes.
    """
    return dashboard_service.get_pending_followups(db, current_user=current_user)


@router.get("/top-performers", response_model=list[TopPerformerDashboardResponse])
def get_top_performers(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    limit: int = 3,
):
    """
    Obtiene el podio de indicadores con mejor desempeño.
    """
    return dashboard_service.get_top_performers(db, limit=limit, current_user=current_user)
