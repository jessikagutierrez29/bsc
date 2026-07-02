"""
Repository de perspectivas.

Centraliza las consultas basicas de perspectivas.
"""

from app.models.perspective import Perspective
from app.repositories.base_repository import BaseRepository
from app.schemas.perspective import PerspectiveCreate, PerspectiveUpdate


class PerspectiveRepository(BaseRepository[Perspective, PerspectiveCreate, PerspectiveUpdate]):
    """
    Maneja el acceso a datos de perspectivas.
    """

    def __init__(self) -> None:
        super().__init__(Perspective)


perspective_repository = PerspectiveRepository()
