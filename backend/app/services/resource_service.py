"""
Servicio de recursos.

Agrupa las operaciones basicas para recursos.
"""

from sqlalchemy.orm import Session

from app.models.resource import Resource
from app.repositories.resource_repository import resource_repository
from app.schemas.resource import ResourceCreate, ResourceUpdate
from app.services.base_service import BaseService


class ResourceService(BaseService[Resource, ResourceCreate, ResourceUpdate]):
    """
    Maneja la logica basica de recursos.
    """

    def __init__(self) -> None:
        super().__init__(resource_repository)

    def get_by_key_result(self, db: Session, key_result_id: int) -> list[Resource]:
        """
        Busca recursos por key result.
        """
        return resource_repository.get_by_key_result(db, key_result_id)

    def get_by_responsible_user(self, db: Session, responsible_user_id: int) -> list[Resource]:
        """
        Busca recursos por responsable.
        """
        return resource_repository.get_by_responsible_user(db, responsible_user_id)


resource_service = ResourceService()
