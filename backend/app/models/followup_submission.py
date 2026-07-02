from datetime import datetime
from decimal import Decimal

from sqlalchemy import BigInteger, DateTime
from sqlalchemy import Enum as SAEnum
from sqlalchemy import ForeignKey, Integer, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel
from app.models.enums import FollowupSubmissionStatus


class FollowupSubmission(BaseModel):
    __tablename__ = "followup_submissions"

    followup_period_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("indicator_followup_periods.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    submitted_by: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False, index=True)
    version_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    calculated_result: Mapped[Decimal | None] = mapped_column(Numeric(18, 4), nullable=True)
    compliance_percentage: Mapped[Decimal | None] = mapped_column(Numeric(18, 4), nullable=True)
    status: Mapped[FollowupSubmissionStatus] = mapped_column(
        SAEnum(FollowupSubmissionStatus, name="followup_submission_status"),
        nullable=True,
        default=FollowupSubmissionStatus.SUBMITTED,
    )
    comments: Mapped[str | None] = mapped_column(Text, nullable=True)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    followup_period: Mapped["IndicatorFollowupPeriod"] = relationship(back_populates="submissions")
    submitted_by_user: Mapped["User"] = relationship(back_populates="followup_submissions")
    variable_values: Mapped[list["FollowupVariableValue"]] = relationship(back_populates="submission")
    evidences: Mapped[list["Evidence"]] = relationship(back_populates="submission")
    indicator_results: Mapped[list["IndicatorResult"]] = relationship(back_populates="latest_submission")
