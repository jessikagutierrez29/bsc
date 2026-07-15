"""
Schemas del dashboard.

Define las respuestas usadas por la vista de gerencia.
"""

from decimal import Decimal

from app.schemas.base import ORMBaseModel


class DashboardSummaryResponse(ORMBaseModel):
    """
    Resumen general del BSC.
    """

    active_strategic_periods: int
    total_perspectives: int
    total_objectives: int
    total_key_results: int
    total_indicators: int
    total_followups: int
    pending_followups: int
    reported_followups: int
    overdue_followups: int
    average_compliance: Decimal | None = None
    overachieved_results: int = 0
    overachieved_percentage: Decimal | None = None


class PerspectiveDashboardResponse(ORMBaseModel):
    """
    Resultado agrupado por perspectiva.
    """

    perspective_id: int
    perspective_name: str
    total_objectives: int
    total_key_results: int
    total_indicators: int
    average_compliance: Decimal | None = None
    general_status: str


class LeaderDashboardResponse(ORMBaseModel):
    """
    Resultado agrupado por lider.
    """

    leader_id: int
    leader_name: str
    area_name: str | None = None
    total_assigned_indicators: int
    pending_followups: int
    reported_followups: int
    average_compliance: Decimal | None = None
    overachieved_results: int = 0
    overachieved_percentage: Decimal | None = None


class IndicatorAtRiskResponse(ORMBaseModel):
    """
    Indicador que necesita revision.
    """

    indicator_id: int
    indicator_name: str
    leader_name: str
    overdue_followups: int
    below_target: bool
    without_recent_reports: bool
    average_compliance: Decimal | None = None


class PendingFollowupResponse(ORMBaseModel):
    """
    Seguimiento pendiente para mostrar en dashboard.
    """

    followup_id: int
    indicator_id: int
    indicator_name: str
    leader_id: int
    leader_name: str
    period_name: str
    period_start: str
    period_end: str
    due_date: str
    days_overdue: int
    period_target_value: Decimal | None = None


class TopPerformerDashboardResponse(ORMBaseModel):
    indicator_id: int
    indicator_name: str
    key_result_id: int
    key_result_name: str
    objective_id: int
    objective_name: str
    area_name: str | None = None
    leader_id: int | None = None
    leader_name: str | None = None
    period_name: str | None = None
    compliance: Decimal | None = None
    result: Decimal | None = None
    target_value_used: Decimal | None = None
    is_overachieved: bool = False
