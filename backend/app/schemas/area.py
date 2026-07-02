from app.schemas.base import IdMixin, ORMBaseModel, TimestampMixin


class AreaBase(ORMBaseModel):
    name: str
    description: str | None = None
    is_active: bool = True


class AreaCreate(AreaBase):
    pass


class AreaUpdate(ORMBaseModel):
    name: str | None = None
    description: str | None = None
    is_active: bool | None = None


class AreaRead(AreaBase, IdMixin, TimestampMixin):
    pass
