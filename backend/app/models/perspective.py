from sqlalchemy import BigInteger, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel


class Perspective(BaseModel):
    __tablename__ = "perspectives"

    strategic_period_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("strategic_periods.id"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    strategic_period: Mapped["StrategicPeriod"] = relationship(back_populates="perspectives")
    objectives: Mapped[list["Objective"]] = relationship(back_populates="perspective")
