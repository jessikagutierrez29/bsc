from sqlalchemy import BigInteger, Boolean, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel


class IndicatorVariable(BaseModel):
    __tablename__ = "indicator_variables"

    indicator_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("indicators.id"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(100), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    variable_type_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("variable_types.id"),
        nullable=False,
        index=True,
    )
    default_value: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_required: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    indicator: Mapped["Indicator"] = relationship(back_populates="variables")
    variable_type: Mapped["VariableType"] = relationship(back_populates="indicator_variables")
    followup_values: Mapped[list["FollowupVariableValue"]] = relationship(back_populates="indicator_variable")
