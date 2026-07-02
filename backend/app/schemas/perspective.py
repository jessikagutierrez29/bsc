from app.schemas.base import IdMixin, ORMBaseModel, TimestampMixin


class PerspectiveBase(ORMBaseModel):
    strategic_period_id: int
    name: str
    description: str | None = None


class PerspectiveCreate(PerspectiveBase):
    pass


class PerspectiveUpdate(ORMBaseModel):
    strategic_period_id: int | None = None
    name: str | None = None
    description: str | None = None


class PerspectiveRead(PerspectiveBase, IdMixin, TimestampMixin):
    pass
