from datetime import date
from decimal import Decimal

from sqlalchemy import BigInteger, Date, Numeric
from sqlalchemy import Enum as SAEnum
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel
from app.models.enums import FollowupPeriodStatus


class IndicatorFollowupPeriod(BaseModel):
    __tablename__ = "indicator_followup_periods"

    indicator_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("indicators.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    period_name: Mapped[str] = mapped_column(String(100), nullable=False)
    period_start: Mapped[date] = mapped_column(Date, nullable=False)
    period_end: Mapped[date] = mapped_column(Date, nullable=False)
    due_date: Mapped[date] = mapped_column(Date, nullable=False)
    target_value: Mapped[Decimal | None] = mapped_column(Numeric(18, 4), nullable=True)
    status: Mapped[FollowupPeriodStatus] = mapped_column(
        SAEnum(FollowupPeriodStatus, name="followup_period_status"),
        nullable=True,
        default=FollowupPeriodStatus.PENDING,
    )

    indicator: Mapped["Indicator"] = relationship(back_populates="followup_periods")
    submissions: Mapped[list["FollowupSubmission"]] = relationship(back_populates="followup_period")
    results: Mapped[list["IndicatorResult"]] = relationship(back_populates="followup_period")
    alerts: Mapped[list["Alert"]] = relationship(back_populates="followup_period")
