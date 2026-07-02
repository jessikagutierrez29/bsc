"""
Schemas de recursos.

Define los datos que recibe y responde la API de recursos.
"""

from app.models.enums import ResourceStatus
from app.schemas.base import IdMixin, ORMBaseModel, TimestampMixin


class ResourceBase(ORMBaseModel):
    """
    Datos principales de un recurso.
    """

    key_result_id: int
    name: str
    description: str | None = None
    resource_type: str | None = None
    responsible_user_id: int | None = None
    status: ResourceStatus = ResourceStatus.ACTIVE


class ResourceCreate(ResourceBase):
    """
    Datos necesarios para crear un recurso.
    """

    pass


class ResourceUpdate(ORMBaseModel):
    """
    Datos opcionales para actualizar un recurso.
    """

    key_result_id: int | None = None
    name: str | None = None
    description: str | None = None
    resource_type: str | None = None
    responsible_user_id: int | None = None
    status: ResourceStatus | None = None


class ResourceResponse(ResourceBase, IdMixin, TimestampMixin):
    """
    Respuesta de un recurso.
    """

    pass


class ResourceListResponse(ORMBaseModel):
    """
    Respuesta con una lista de recursos.
    """

    items: list[ResourceResponse]
    total: int
