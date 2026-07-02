from app.schemas.base import IdMixin, ORMBaseModel


class PeriodicityBase(ORMBaseModel):
    name: str
    days_interval: int


class PeriodicityCreate(PeriodicityBase):
    pass


class PeriodicityUpdate(ORMBaseModel):
    name: str | None = None
    days_interval: int | None = None


class PeriodicityRead(PeriodicityBase, IdMixin):
    pass
