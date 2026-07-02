from datetime import datetime
from decimal import Decimal

from app.models.enums import IndicatorResultStatus
from app.schemas.base import IdMixin, ORMBaseModel


class IndicatorResultBase(ORMBaseModel):
    indicator_id: int
    followup_period_id: int
    latest_submission_id: int
    calculated_value: Decimal | None = None
    compliance_percentage: Decimal | None = None
    status: IndicatorResultStatus | None = IndicatorResultStatus.WARNING


class IndicatorResultCreate(IndicatorResultBase):
    pass


class IndicatorResultUpdate(ORMBaseModel):
    indicator_id: int | None = None
    followup_period_id: int | None = None
    latest_submission_id: int | None = None
    calculated_value: Decimal | None = None
    compliance_percentage: Decimal | None = None
    status: IndicatorResultStatus | None = None


class IndicatorResultRead(IndicatorResultBase, IdMixin):
    updated_at: datetime | None = None
