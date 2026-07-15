from datetime import date
from decimal import Decimal

from sqlalchemy import BigInteger, Boolean, Date, ForeignKey, Numeric, String, Text
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel
from app.models.enums import IndicatorTargetDirection


class Indicator(BaseModel):
    __tablename__ = "indicators"

    key_result_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("key_results.id"), nullable=False, index=True)
    assigned_user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    formula_expression: Mapped[str] = mapped_column(Text, nullable=False)
    target_value: Mapped[Decimal | None] = mapped_column(Numeric(18, 4), nullable=True)
    value_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    value_type_label: Mapped[str | None] = mapped_column(String(100), nullable=True)
    indicator_type_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("indicator_types.id"),
        nullable=False,
        index=True,
    )
    periodicity_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("periodicities.id"),
        nullable=False,
        index=True,
    )
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    target_direction: Mapped[IndicatorTargetDirection] = mapped_column(
        SAEnum(IndicatorTargetDirection, name="indicator_target_direction"),
        nullable=True,
        default=IndicatorTargetDirection.GREATER_IS_BETTER,
    )
    allow_multiple_submissions: Mapped[bool] = mapped_column(Boolean, nullable=True, default=True)

    key_result: Mapped["KeyResult"] = relationship(back_populates="indicators")
    assigned_user: Mapped["User"] = relationship(back_populates="assigned_indicators")
    indicator_type: Mapped["IndicatorType"] = relationship(back_populates="indicators")
    periodicity: Mapped["Periodicity"] = relationship(back_populates="indicators")
    variables: Mapped[list["IndicatorVariable"]] = relationship(back_populates="indicator")
    followup_periods: Mapped[list["IndicatorFollowupPeriod"]] = relationship(back_populates="indicator")
    results: Mapped[list["IndicatorResult"]] = relationship(back_populates="indicator")
    alerts: Mapped[list["Alert"]] = relationship(back_populates="indicator")

    @property
    def period_targets(self) -> list[dict[str, date | Decimal | str | None]]:
        """
        Expone las metas por periodo como una lista serializable.
        """
        return [
            {
                "period_name": followup.period_name,
                "period_start": followup.period_start,
                "period_end": followup.period_end,
                "target_value": followup.target_value,
            }
            for followup in sorted(self.followup_periods, key=lambda item: (item.period_start, item.id))
        ]
