"""
Repository de areas.

Centraliza las consultas basicas de areas.
"""

from app.models.area import Area
from app.repositories.base_repository import BaseRepository
from app.schemas.area import AreaCreate, AreaUpdate


class AreaRepository(BaseRepository[Area, AreaCreate, AreaUpdate]):
    """
    Maneja el acceso a datos de areas.
    """

    def __init__(self) -> None:
        super().__init__(Area)


area_repository = AreaRepository()
