"""
Schemas de acciones estrategicas.

Define los datos que recibe y responde la API de acciones.
"""

from datetime import date
from decimal import Decimal

from pydantic import Field

from app.models.enums import StrategicActionOriginType, StrategicActionPriority, StrategicActionStatus
from app.schemas.base import IdMixin, ORMBaseModel, TimestampMixin


class StrategicActionBase(ORMBaseModel):
    """
    Datos principales de una accion estrategica.
    """

    title: str
    description: str | None = None
    origin_type: StrategicActionOriginType
    key_result_id: int | None = None
    resource_gap_id: int | None = None
    responsible_user_id: int
    start_date: date | None = None
    due_date: date | None = None
    status: StrategicActionStatus = StrategicActionStatus.PENDING
    priority: StrategicActionPriority = StrategicActionPriority.MEDIUM
    progress_percentage: Decimal = Field(default=Decimal("0"), ge=0, le=100)


class StrategicActionCreate(StrategicActionBase):
    """
    Datos necesarios para crear una accion.
    """

    pass


class StrategicActionUpdate(ORMBaseModel):
    """
    Datos opcionales para actualizar una accion.
    """

    title: str | None = None
    description: str | None = None
    origin_type: StrategicActionOriginType | None = None
    key_result_id: int | None = None
    resource_gap_id: int | None = None
    responsible_user_id: int | None = None
    start_date: date | None = None
    due_date: date | None = None
    status: StrategicActionStatus | None = None
    priority: StrategicActionPriority | None = None
    progress_percentage: Decimal | None = Field(default=None, ge=0, le=100)


class StrategicActionResponse(StrategicActionBase, IdMixin, TimestampMixin):
    """
    Respuesta de una accion estrategica.
    """

    pass


class StrategicActionListResponse(ORMBaseModel):
    """
    Respuesta con una lista de acciones.
    """

    items: list[StrategicActionResponse]
    total: int
