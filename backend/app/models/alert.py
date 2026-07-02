"""
Modelo de alertas.

Representa avisos importantes que el sistema genera para hacer seguimiento.
"""

from datetime import datetime

from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, String, Text
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel
from app.models.enums import AlertSeverity, AlertStatus, AlertType


class Alert(BaseModel):
    """
    Guarda una alerta persistente del sistema.
    """

    __tablename__ = "alerts"
    __table_args__ = (
        CheckConstraint(
            "indicator_id IS NOT NULL "
            "OR followup_period_id IS NOT NULL "
            "OR strategic_action_id IS NOT NULL "
            "OR resource_gap_id IS NOT NULL",
            name="ck_alerts_has_origin",
        ),
    )

    alert_type: Mapped[AlertType] = mapped_column(
        SAEnum(AlertType, name="alert_type"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    message: Mapped[str | None] = mapped_column(Text, nullable=True)
    severity: Mapped[AlertSeverity] = mapped_column(
        SAEnum(AlertSeverity, name="alert_severity"),
        nullable=False,
        default=AlertSeverity.MEDIUM,
        index=True,
    )
    status: Mapped[AlertStatus] = mapped_column(
        SAEnum(AlertStatus, name="alert_status"),
        nullable=False,
        default=AlertStatus.OPEN,
        index=True,
    )
    indicator_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("indicators.id"), nullable=True, index=True)
    followup_period_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("indicator_followup_periods.id"),
        nullable=True,
        index=True,
    )
    strategic_action_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("strategic_actions.id"),
        nullable=True,
        index=True,
    )
    resource_gap_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("resource_gaps.id"),
        nullable=True,
        index=True,
    )
    assigned_user_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=True, index=True)
    generated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    indicator: Mapped["Indicator | None"] = relationship(back_populates="alerts")
    followup_period: Mapped["IndicatorFollowupPeriod | None"] = relationship(back_populates="alerts")
    strategic_action: Mapped["StrategicAction | None"] = relationship(back_populates="alerts")
    resource_gap: Mapped["ResourceGap | None"] = relationship(back_populates="alerts")
    assigned_user: Mapped["User | None"] = relationship(back_populates="alerts")
