from datetime import date

from sqlalchemy import Date
from sqlalchemy import Enum as SAEnum
from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel
from app.models.enums import StrategicPeriodStatus


class StrategicPeriod(BaseModel):
    __tablename__ = "strategic_periods"

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[StrategicPeriodStatus] = mapped_column(
        SAEnum(StrategicPeriodStatus, name="strategic_period_status"),
        nullable=True,
        default=StrategicPeriodStatus.DRAFT,
    )

    perspectives: Mapped[list["Perspective"]] = relationship(back_populates="strategic_period")
