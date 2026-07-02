from datetime import date
from decimal import Decimal

from sqlalchemy import BigInteger, Date, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel


class KeyResult(BaseModel):
    __tablename__ = "key_results"

    objective_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("objectives.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    target_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    weight_percentage: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)

    objective: Mapped["Objective"] = relationship(back_populates="key_results")
    indicators: Mapped[list["Indicator"]] = relationship(back_populates="key_result")
    resources: Mapped[list["Resource"]] = relationship(back_populates="key_result")
    strategic_actions: Mapped[list["StrategicAction"]] = relationship(back_populates="key_result")
