from app.schemas.base import IdMixin, ORMBaseModel, TimestampMixin


class IndicatorVariableBase(ORMBaseModel):
    indicator_id: int
    code: str
    name: str
    description: str | None = None
    variable_type_id: int
    default_value: str | None = None
    is_required: bool = True


class IndicatorVariableCreate(IndicatorVariableBase):
    pass


class IndicatorVariableUpdate(ORMBaseModel):
    indicator_id: int | None = None
    code: str | None = None
    name: str | None = None
    description: str | None = None
    variable_type_id: int | None = None
    default_value: str | None = None
    is_required: bool | None = None


class IndicatorVariableRead(IndicatorVariableBase, IdMixin, TimestampMixin):
    pass
