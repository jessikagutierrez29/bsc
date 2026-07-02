"""
Servicio de perspectivas.

Agrupa las operaciones basicas para perspectivas.
"""

from app.models.perspective import Perspective
from app.repositories.perspective_repository import perspective_repository
from app.schemas.perspective import PerspectiveCreate, PerspectiveUpdate
from app.services.base_service import BaseService


class PerspectiveService(BaseService[Perspective, PerspectiveCreate, PerspectiveUpdate]):
    """
    Maneja la logica basica de perspectivas.
    """

    def __init__(self) -> None:
        super().__init__(perspective_repository)


perspective_service = PerspectiveService()
