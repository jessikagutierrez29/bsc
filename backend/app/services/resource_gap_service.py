"""
Servicio de brechas de recursos.

Agrupa las operaciones basicas para brechas.
"""

from sqlalchemy.orm import Session

from app.models.enums import ResourceGapPriority
from app.models.resource_gap import ResourceGap
from app.repositories.resource_gap_repository import resource_gap_repository
from app.schemas.resource_gap import ResourceGapCreate, ResourceGapUpdate
from app.services.base_service import BaseService


class ResourceGapService(BaseService[ResourceGap, ResourceGapCreate, ResourceGapUpdate]):
    """
    Maneja la logica basica de brechas.
    """

    def __init__(self) -> None:
        super().__init__(resource_gap_repository)

    def get_by_resource(self, db: Session, resource_id: int) -> list[ResourceGap]:
        """
        Busca brechas por recurso.
        """
        return resource_gap_repository.get_by_resource(db, resource_id)

    def get_open_gaps(self, db: Session) -> list[ResourceGap]:
        """
        Busca brechas abiertas.
        """
        return resource_gap_repository.get_open_gaps(db)

    def get_by_priority(self, db: Session, priority: ResourceGapPriority) -> list[ResourceGap]:
        """
        Busca brechas por prioridad.
        """
        return resource_gap_repository.get_by_priority(db, priority)


resource_gap_service = ResourceGapService()
