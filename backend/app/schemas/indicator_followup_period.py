from datetime import date

from app.models.enums import FollowupPeriodStatus
from app.schemas.base import IdMixin, ORMBaseModel, TimestampMixin


class IndicatorFollowupPeriodBase(ORMBaseModel):
    indicator_id: int
    period_name: str
    period_start: date
    period_end: date
    due_date: date
    status: FollowupPeriodStatus | None = FollowupPeriodStatus.PENDING


class IndicatorFollowupPeriodCreate(IndicatorFollowupPeriodBase):
    pass


class IndicatorFollowupPeriodUpdate(ORMBaseModel):
    indicator_id: int | None = None
    period_name: str | None = None
    period_start: date | None = None
    period_end: date | None = None
    due_date: date | None = None
    status: FollowupPeriodStatus | None = None


class IndicatorFollowupPeriodRead(IndicatorFollowupPeriodBase, IdMixin, TimestampMixin):
    pass
