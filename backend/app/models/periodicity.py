from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel


class Periodicity(BaseModel):
    __tablename__ = "periodicities"
    __has_created_at__ = False
    __has_updated_at__ = False

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    days_interval: Mapped[int] = mapped_column(Integer, nullable=False)

    indicators: Mapped[list["Indicator"]] = relationship(back_populates="periodicity")
