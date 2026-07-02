from datetime import date
from decimal import Decimal

from sqlalchemy import BigInteger, Boolean, Date, ForeignKey, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel


class FollowupVariableValue(BaseModel):
    __tablename__ = "followup_variable_values"
    __has_updated_at__ = False

    submission_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("followup_submissions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    indicator_variable_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("indicator_variables.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    value_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    value_number: Mapped[Decimal | None] = mapped_column(Numeric(18, 4), nullable=True)
    value_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    value_boolean: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

    submission: Mapped["FollowupSubmission"] = relationship(back_populates="variable_values")
    indicator_variable: Mapped["IndicatorVariable"] = relationship(back_populates="followup_values")
