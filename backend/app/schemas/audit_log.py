"""
Schemas de auditoria.

Define los datos que responde la API de auditoria.
"""

from typing import Any

from app.models.enums import AuditAction
from app.schemas.base import CreatedAtMixin, IdMixin, ORMBaseModel


class AuditLogResponse(ORMBaseModel, IdMixin, CreatedAtMixin):
    """
    Respuesta de un registro de auditoria.
    """

    table_name: str
    record_id: int | None = None
    action: AuditAction
    changed_by_id: int | None = None
    old_values: dict[str, Any] | None = None
    new_values: dict[str, Any] | None = None
    description: str | None = None


class AuditLogListResponse(ORMBaseModel):
    """
    Respuesta con una lista de registros de auditoria.
    """

    items: list[AuditLogResponse]
    total: int
