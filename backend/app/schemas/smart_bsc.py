"""
Schemas funcionales para consultar el BSC SMART.

Estos contratos exponen la medicion de un KR sin obligar al cliente a conocer
la entidad tecnica Indicator.
"""

from datetime import date, datetime
from decimal import Decimal
from typing import Any

from app.models.enums import IndicatorTargetDirection
from app.schemas.base import ORMBaseModel
from app.schemas.followup import FollowupEvidenceResponse


class SmartFollowupSummaryRead(ORMBaseModel):
    followup_id: int
    period_name: str
    period_start: date
    period_end: date
    due_date: date
    period_target_value: Decimal | None = None
    target_value_used: Decimal | None = None
    status: str
    latest_submission_id: int | None = None
    submitted_at: datetime | None = None
    result: Decimal | None = None
    compliance: Decimal | None = None
    is_overachieved: bool = False
    result_status: str | None = None
    evidences: list[FollowupEvidenceResponse] = []


class SmartMeasurementRead(ORMBaseModel):
    id: int
    name: str
    description: str | None = None
    formula_expression: str
    target_value: Decimal | None = None
    value_type: str | None = None
    value_type_label: str | None = None
    target_direction: IndicatorTargetDirection | None = None
    assigned_user_id: int
    measurement_type_id: int
    periodicity_id: int
    start_date: date | None = None
    end_date: date | None = None
    is_active: bool
    variables: list[dict[str, Any]] = []
    latest_result: Decimal | None = None
    latest_compliance: Decimal | None = None
    latest_target_value_used: Decimal | None = None
    latest_is_overachieved: bool = False
    followups: list[SmartFollowupSummaryRead] = []


class SmartKeyResultRead(ORMBaseModel):
    id: int
    objective_id: int
    title: str
    description: str | None = None
    target_date: date | None = None
    weight_percentage: Decimal | None = None
    compliance: Decimal | None = None
    measurement: SmartMeasurementRead | None = None


class SmartObjectiveRead(ORMBaseModel):
    id: int
    perspective_id: int
    title: str
    description: str | None = None
    status: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    compliance: Decimal | None = None
    key_results: list[SmartKeyResultRead] = []
