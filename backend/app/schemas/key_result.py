from datetime import date
from decimal import Decimal

from app.schemas.base import IdMixin, ORMBaseModel, TimestampMixin


class KeyResultBase(ORMBaseModel):
    objective_id: int
    title: str
    description: str | None = None
    target_date: date | None = None
    weight_percentage: Decimal | None = None


class KeyResultCreate(KeyResultBase):
    pass


class KeyResultUpdate(ORMBaseModel):
    objective_id: int | None = None
    title: str | None = None
    description: str | None = None
    target_date: date | None = None
    weight_percentage: Decimal | None = None


class KeyResultRead(KeyResultBase, IdMixin, TimestampMixin):
    pass
