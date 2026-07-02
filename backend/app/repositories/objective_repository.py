"""
Repository de objetivos.

Centraliza las consultas basicas de objetivos.
"""

from app.models.objective import Objective
from app.repositories.base_repository import BaseRepository
from app.schemas.objective import ObjectiveCreate, ObjectiveUpdate


class ObjectiveRepository(BaseRepository[Objective, ObjectiveCreate, ObjectiveUpdate]):
    """
    Maneja el acceso a datos de objetivos.
    """

    def __init__(self) -> None:
        super().__init__(Objective)


objective_repository = ObjectiveRepository()
