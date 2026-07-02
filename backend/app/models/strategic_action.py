"""
Modelo de acciones estrategicas.

Representa una accion que ayuda a cumplir un KR o cerrar una brecha.
"""

from datetime import date
from decimal import Decimal

from sqlalchemy import BigInteger, CheckConstraint, Date, ForeignKey, Numeric, String, Text
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel
from app.models.enums import StrategicActionOriginType, StrategicActionPriority, StrategicActionStatus


class StrategicAction(BaseModel):
    """
    Guarda una accion estrategica del BSC.
    """

    __tablename__ = "strategic_actions"
    __table_args__ = (
        CheckConstraint(
            "(key_result_id IS NOT NULL AND resource_gap_id IS NULL) "
            "OR (key_result_id IS NULL AND resource_gap_id IS NOT NULL)",
            name="ck_strategic_actions_single_origin",
        ),
        CheckConstraint(
            "progress_percentage >= 0 AND progress_percentage <= 100",
            name="ck_strategic_actions_progress_range",
        ),
    )

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    origin_type: Mapped[StrategicActionOriginType] = mapped_column(
        SAEnum(StrategicActionOriginType, name="strategic_action_origin_type"),
        nullable=False,
        index=True,
    )
    key_result_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("key_results.id"), nullable=True, index=True)
    resource_gap_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("resource_gaps.id"),
        nullable=True,
        index=True,
    )
    responsible_user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False, index=True)
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True, index=True)
    status: Mapped[StrategicActionStatus] = mapped_column(
        SAEnum(StrategicActionStatus, name="strategic_action_status"),
        nullable=False,
        default=StrategicActionStatus.PENDING,
        index=True,
    )
    priority: Mapped[StrategicActionPriority] = mapped_column(
        SAEnum(StrategicActionPriority, name="strategic_action_priority"),
        nullable=False,
        default=StrategicActionPriority.MEDIUM,
        index=True,
    )
    progress_percentage: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=0)

    key_result: Mapped["KeyResult | None"] = relationship(back_populates="strategic_actions")
    resource_gap: Mapped["ResourceGap | None"] = relationship(back_populates="strategic_actions")
    responsible_user: Mapped["User"] = relationship(back_populates="strategic_actions")
    updates: Mapped[list["StrategicActionUpdate"]] = relationship(back_populates="strategic_action")
    alerts: Mapped[list["Alert"]] = relationship(back_populates="strategic_action")
