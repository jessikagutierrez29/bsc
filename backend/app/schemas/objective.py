from datetime import date

from app.schemas.base import IdMixin, ORMBaseModel, TimestampMixin


class ObjectiveBase(ORMBaseModel):
    perspective_id: int
    responsible_user_id: int | None = None
    area_id: int | None = None
    title: str
    description: str | None = None
    status: str | None = None
    start_date: date | None = None
    end_date: date | None = None


class ObjectiveCreate(ObjectiveBase):
    pass


class ObjectiveUpdate(ORMBaseModel):
    perspective_id: int | None = None
    responsible_user_id: int | None = None
    area_id: int | None = None
    title: str | None = None
    description: str | None = None
    status: str | None = None
    start_date: date | None = None
    end_date: date | None = None


class ObjectiveRead(ObjectiveBase, IdMixin, TimestampMixin):
    pass
