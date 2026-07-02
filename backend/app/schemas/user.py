from app.models.enums import UserRole
from app.schemas.base import IdMixin, ORMBaseModel, TimestampMixin


class UserBase(ORMBaseModel):
    area_id: int | None = None
    name: str
    email: str
    role: UserRole
    is_active: bool = True


class UserCreate(UserBase):
    password: str


class UserUpdate(ORMBaseModel):
    area_id: int | None = None
    name: str | None = None
    email: str | None = None
    password: str | None = None
    role: UserRole | None = None
    is_active: bool | None = None


class UserRead(UserBase, IdMixin, TimestampMixin):
    pass
