"""
Schemas de brechas de recursos.

Define los datos que recibe y responde la API de brechas.
"""

from app.models.enums import ResourceGapPriority, ResourceGapStatus
from app.schemas.base import IdMixin, ORMBaseModel, TimestampMixin


class ResourceGapBase(ORMBaseModel):
    """
    Datos principales de una brecha.
    """

    resource_id: int
    title: str
    description: str | None = None
    impact: str | None = None
    priority: ResourceGapPriority = ResourceGapPriority.MEDIUM
    status: ResourceGapStatus = ResourceGapStatus.OPEN


class ResourceGapCreate(ResourceGapBase):
    """
    Datos necesarios para crear una brecha.
    """

    pass


class ResourceGapUpdate(ORMBaseModel):
    """
    Datos opcionales para actualizar una brecha.
    """

    resource_id: int | None = None
    title: str | None = None
    description: str | None = None
    impact: str | None = None
    priority: ResourceGapPriority | None = None
    status: ResourceGapStatus | None = None


class ResourceGapResponse(ResourceGapBase, IdMixin, TimestampMixin):
    """
    Respuesta de una brecha.
    """

    pass


class ResourceGapListResponse(ORMBaseModel):
    """
    Respuesta con una lista de brechas.
    """

    items: list[ResourceGapResponse]
    total: int
