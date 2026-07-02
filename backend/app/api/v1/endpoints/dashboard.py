"""
Endpoints del dashboard.

Permite consultar informacion general del BSC.
"""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.dashboard import (
    DashboardSummaryResponse,
    IndicatorAtRiskResponse,
    LeaderDashboardResponse,
    PendingFollowupResponse,
    PerspectiveDashboardResponse,
)
from app.services.dashboard_service import dashboard_service

router = APIRouter()


@router.get("/summary", response_model=DashboardSummaryResponse)
def get_summary(db: Annotated[Session, Depends(get_db)]):
    """
    Obtiene el resumen general del BSC.
    """
    return dashboard_service.get_summary(db)


@router.get("/perspectives", response_model=list[PerspectiveDashboardResponse])
def get_perspectives(db: Annotated[Session, Depends(get_db)]):
    """
    Obtiene el cumplimiento por perspectiva.
    """
    return dashboard_service.get_perspectives(db)


@router.get("/leaders", response_model=list[LeaderDashboardResponse])
def get_leaders(db: Annotated[Session, Depends(get_db)]):
    """
    Obtiene el cumplimiento por lider.
    """
    return dashboard_service.get_leaders(db)


@router.get("/indicators-at-risk", response_model=list[IndicatorAtRiskResponse])
def get_indicators_at_risk(db: Annotated[Session, Depends(get_db)]):
    """
    Obtiene indicadores en riesgo.
    """
    return dashboard_service.get_indicators_at_risk(db)


@router.get("/pending-followups", response_model=list[PendingFollowupResponse])
def get_pending_followups(db: Annotated[Session, Depends(get_db)]):
    """
    Obtiene seguimientos pendientes.
    """
    return dashboard_service.get_pending_followups(db)
