"""
Servicio de areas.

Agrupa las operaciones basicas para areas.
"""

from app.models.area import Area
from app.repositories.area_repository import area_repository
from app.schemas.area import AreaCreate, AreaUpdate
from app.services.base_service import BaseService


class AreaService(BaseService[Area, AreaCreate, AreaUpdate]):
    """
    Maneja la logica basica de areas.
    """

    def __init__(self) -> None:
        super().__init__(area_repository)


area_service = AreaService()
