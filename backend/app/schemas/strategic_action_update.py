"""
Schemas de actualizaciones de acciones estrategicas.

Define los datos para registrar avances de una accion.
"""

from decimal import Decimal

from pydantic import Field

from app.models.enums import StrategicActionStatus
from app.schemas.base import IdMixin, ORMBaseModel, TimestampMixin


class StrategicActionUpdateBase(ORMBaseModel):
    """
    Datos principales de una actualizacion de accion.
    """

    strategic_action_id: int
    updated_by_id: int
    progress_percentage: Decimal = Field(ge=0, le=100)
    comment: str | None = None
    status: StrategicActionStatus


class StrategicActionUpdateCreate(StrategicActionUpdateBase):
    """
    Datos necesarios para crear una actualizacion.
    """

    pass


class StrategicActionUpdateResponse(StrategicActionUpdateBase, IdMixin, TimestampMixin):
    """
    Respuesta de una actualizacion de accion.
    """

    pass


class StrategicActionUpdateListResponse(ORMBaseModel):
    """
    Respuesta con una lista de actualizaciones.
    """

    items: list[StrategicActionUpdateResponse]
    total: int
