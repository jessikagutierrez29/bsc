from datetime import date
from decimal import Decimal

from app.models.enums import IndicatorTargetDirection
from app.schemas.base import IdMixin, ORMBaseModel, TimestampMixin


class IndicatorPeriodTargetInput(ORMBaseModel):
    period_name: str | None = None
    period_start: date
    period_end: date
    target_value: Decimal | None = None


class IndicatorBase(ORMBaseModel):
    key_result_id: int
    assigned_user_id: int
    name: str
    description: str | None = None
    formula_expression: str
    target_value: Decimal | None = None
    value_type: str | None = None
    value_type_label: str | None = None
    indicator_type_id: int
    periodicity_id: int
    start_date: date | None = None
    end_date: date | None = None
    is_active: bool = True
    target_direction: IndicatorTargetDirection | None = IndicatorTargetDirection.GREATER_IS_BETTER
    allow_multiple_submissions: bool | None = True


class IndicatorCreate(IndicatorBase):
    period_targets: list[IndicatorPeriodTargetInput] = []


class IndicatorUpdate(ORMBaseModel):
    key_result_id: int | None = None
    assigned_user_id: int | None = None
    name: str | None = None
    description: str | None = None
    formula_expression: str | None = None
    target_value: Decimal | None = None
    value_type: str | None = None
    value_type_label: str | None = None
    indicator_type_id: int | None = None
    periodicity_id: int | None = None
    start_date: date | None = None
    end_date: date | None = None
    is_active: bool | None = None
    target_direction: IndicatorTargetDirection | None = None
    allow_multiple_submissions: bool | None = None
    period_targets: list[IndicatorPeriodTargetInput] | None = None


class IndicatorRead(IndicatorBase, IdMixin, TimestampMixin):
    period_targets: list[IndicatorPeriodTargetInput] = []
