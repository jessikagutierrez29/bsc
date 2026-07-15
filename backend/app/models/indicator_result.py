from decimal import Decimal

from sqlalchemy import BigInteger
from sqlalchemy import Enum as SAEnum
from sqlalchemy import ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel
from app.models.enums import IndicatorResultStatus


class IndicatorResult(BaseModel):
    __tablename__ = "indicator_results"
    __has_created_at__ = False

    indicator_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("indicators.id"), nullable=False, index=True)
    followup_period_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("indicator_followup_periods.id"),
        nullable=False,
        index=True,
    )
    latest_submission_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("followup_submissions.id"),
        nullable=False,
        index=True,
    )
    calculated_value: Mapped[Decimal | None] = mapped_column(Numeric(18, 4), nullable=True)
    compliance_percentage: Mapped[Decimal | None] = mapped_column(Numeric(18, 4), nullable=True)
    target_value_used: Mapped[Decimal | None] = mapped_column(Numeric(18, 4), nullable=True)
    is_overachieved: Mapped[bool] = mapped_column(nullable=False, default=False)
    status: Mapped[IndicatorResultStatus] = mapped_column(
        SAEnum(IndicatorResultStatus, name="indicator_result_status"),
        nullable=True,
        default=IndicatorResultStatus.WARNING,
    )

    indicator: Mapped["Indicator"] = relationship(back_populates="results")
    followup_period: Mapped["IndicatorFollowupPeriod"] = relationship(back_populates="results")
    latest_submission: Mapped["FollowupSubmission"] = relationship(back_populates="indicator_results")
