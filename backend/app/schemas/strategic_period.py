from datetime import date

from app.models.enums import StrategicPeriodStatus
from app.schemas.base import IdMixin, ORMBaseModel, TimestampMixin


class StrategicPeriodBase(ORMBaseModel):
    name: str
    year: int
    start_date: date | None = None
    end_date: date | None = None
    status: StrategicPeriodStatus | None = StrategicPeriodStatus.DRAFT


class StrategicPeriodCreate(StrategicPeriodBase):
    pass


class StrategicPeriodUpdate(ORMBaseModel):
    name: str | None = None
    year: int | None = None
    start_date: date | None = None
    end_date: date | None = None
    status: StrategicPeriodStatus | None = None


class StrategicPeriodRead(StrategicPeriodBase, IdMixin, TimestampMixin):
    pass
