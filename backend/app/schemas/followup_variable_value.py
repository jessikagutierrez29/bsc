from datetime import date
from decimal import Decimal

from app.schemas.base import CreatedAtMixin, IdMixin, ORMBaseModel


class FollowupVariableValueBase(ORMBaseModel):
    submission_id: int
    indicator_variable_id: int
    value_text: str | None = None
    value_number: Decimal | None = None
    value_date: date | None = None
    value_boolean: bool | None = None


class FollowupVariableValueCreate(FollowupVariableValueBase):
    pass


class FollowupVariableValueUpdate(ORMBaseModel):
    submission_id: int | None = None
    indicator_variable_id: int | None = None
    value_text: str | None = None
    value_number: Decimal | None = None
    value_date: date | None = None
    value_boolean: bool | None = None


class FollowupVariableValueRead(FollowupVariableValueBase, IdMixin, CreatedAtMixin):
    pass
