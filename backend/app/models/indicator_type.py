from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel


class IndicatorType(BaseModel):
    __tablename__ = "indicator_types"
    __has_created_at__ = False
    __has_updated_at__ = False

    name: Mapped[str] = mapped_column(String(100), nullable=False)

    indicators: Mapped[list["Indicator"]] = relationship(back_populates="indicator_type")
