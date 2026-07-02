"""
Repository de brechas de recursos.

Centraliza las consultas de brechas en la base de datos.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import ResourceGapPriority, ResourceGapStatus
from app.models.resource_gap import ResourceGap
from app.repositories.base_repository import BaseRepository
from app.schemas.resource_gap import ResourceGapCreate, ResourceGapUpdate


class ResourceGapRepository(BaseRepository[ResourceGap, ResourceGapCreate, ResourceGapUpdate]):
    """
    Maneja el acceso a datos de brechas.
    """

    def __init__(self) -> None:
        super().__init__(ResourceGap)

    def get_by_resource(self, db: Session, resource_id: int) -> list[ResourceGap]:
        """
        Busca brechas por recurso.
        """
        statement = select(ResourceGap).where(ResourceGap.resource_id == resource_id)
        return list(db.scalars(statement).all())

    def get_open_gaps(self, db: Session) -> list[ResourceGap]:
        """
        Busca brechas que siguen abiertas.
        """
        statement = select(ResourceGap).where(ResourceGap.status != ResourceGapStatus.CLOSED)
        return list(db.scalars(statement).all())

    def get_by_priority(self, db: Session, priority: ResourceGapPriority) -> list[ResourceGap]:
        """
        Busca brechas por prioridad.
        """
        statement = select(ResourceGap).where(ResourceGap.priority == priority)
        return list(db.scalars(statement).all())


resource_gap_repository = ResourceGapRepository()
