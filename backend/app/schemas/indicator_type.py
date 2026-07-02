from app.schemas.base import IdMixin, ORMBaseModel


class IndicatorTypeBase(ORMBaseModel):
    name: str


class IndicatorTypeCreate(IndicatorTypeBase):
    pass


class IndicatorTypeUpdate(ORMBaseModel):
    name: str | None = None


class IndicatorTypeRead(IndicatorTypeBase, IdMixin):
    pass
