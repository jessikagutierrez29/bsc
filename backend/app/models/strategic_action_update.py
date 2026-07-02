"""
Modelo de actualizaciones de acciones estrategicas.

Representa un seguimiento realizado sobre una accion.
"""

from decimal import Decimal

from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, Numeric, Text
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel
from app.models.enums import StrategicActionStatus


class StrategicActionUpdate(BaseModel):
    """
    Guarda una actualizacion de avance de una accion.
    """

    __tablename__ = "strategic_action_updates"
    __table_args__ = (
        CheckConstraint(
            "progress_percentage >= 0 AND progress_percentage <= 100",
            name="ck_strategic_action_updates_progress_range",
        ),
    )

    strategic_action_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("strategic_actions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    updated_by_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False, index=True)
    progress_percentage: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[StrategicActionStatus] = mapped_column(
        SAEnum(StrategicActionStatus, name="strategic_action_status"),
        nullable=False,
    )

    strategic_action: Mapped["StrategicAction"] = relationship(back_populates="updates")
    updated_by_user: Mapped["User"] = relationship(back_populates="strategic_action_updates")
