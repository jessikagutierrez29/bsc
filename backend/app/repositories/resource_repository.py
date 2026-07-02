"""
Repository de recursos.

Centraliza las consultas de recursos en la base de datos.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.resource import Resource
from app.repositories.base_repository import BaseRepository
from app.schemas.resource import ResourceCreate, ResourceUpdate


class ResourceRepository(BaseRepository[Resource, ResourceCreate, ResourceUpdate]):
    """
    Maneja el acceso a datos de recursos.
    """

    def __init__(self) -> None:
        super().__init__(Resource)

    def get_by_key_result(self, db: Session, key_result_id: int) -> list[Resource]:
        """
        Busca recursos por key result.
        """
        statement = select(Resource).where(Resource.key_result_id == key_result_id)
        return list(db.scalars(statement).all())

    def get_by_responsible_user(self, db: Session, responsible_user_id: int) -> list[Resource]:
        """
        Busca recursos por usuario responsable.
        """
        statement = select(Resource).where(Resource.responsible_user_id == responsible_user_id)
        return list(db.scalars(statement).all())


resource_repository = ResourceRepository()
