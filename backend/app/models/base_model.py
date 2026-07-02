from sqlalchemy import BigInteger, DateTime, Integer
from sqlalchemy.orm import Mapped, declared_attr, mapped_column

from app.models.base import Base


class BaseModel(Base):
    __abstract__ = True
    __has_created_at__ = True
    __has_updated_at__ = True

    id: Mapped[int] = mapped_column(BigInteger().with_variant(Integer, "sqlite"), primary_key=True, autoincrement=True)

    @declared_attr
    def created_at(cls):
        if not cls.__has_created_at__:
            return None
        return mapped_column(DateTime(timezone=True), nullable=True)

    @declared_attr
    def updated_at(cls):
        if not cls.__has_updated_at__:
            return None
        return mapped_column(DateTime(timezone=True), nullable=True)
