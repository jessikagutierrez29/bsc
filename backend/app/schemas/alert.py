"""
Schemas de alertas.

Define los datos que recibe y responde la API de alertas.
"""

from datetime import datetime

from app.models.enums import AlertSeverity, AlertStatus, AlertType
from app.schemas.base import IdMixin, ORMBaseModel, TimestampMixin


class AlertBase(ORMBaseModel):
    """
    Datos principales de una alerta.
    """

    alert_type: AlertType
    title: str
    message: str | None = None
    severity: AlertSeverity = AlertSeverity.MEDIUM
    status: AlertStatus = AlertStatus.OPEN
    indicator_id: int | None = None
    followup_period_id: int | None = None
    strategic_action_id: int | None = None
    resource_gap_id: int | None = None
    assigned_user_id: int | None = None
    generated_at: datetime | None = None
    resolved_at: datetime | None = None


class AlertCreate(AlertBase):
    """
    Datos necesarios para crear una alerta.
    """

    pass


class AlertUpdate(ORMBaseModel):
    """
    Datos opcionales para actualizar una alerta.
    """

    alert_type: AlertType | None = None
    title: str | None = None
    message: str | None = None
    severity: AlertSeverity | None = None
    status: AlertStatus | None = None
    indicator_id: int | None = None
    followup_period_id: int | None = None
    strategic_action_id: int | None = None
    resource_gap_id: int | None = None
    assigned_user_id: int | None = None
    generated_at: datetime | None = None
    resolved_at: datetime | None = None


class AlertResponse(AlertBase, IdMixin, TimestampMixin):
    """
    Respuesta de una alerta.
    """

    generated_at: datetime


class AlertListResponse(ORMBaseModel):
    """
    Respuesta con una lista de alertas.
    """

    items: list[AlertResponse]
    total: int
