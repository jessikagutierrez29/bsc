"""
Servicio de objetivos.

Agrupa las operaciones basicas para objetivos.
"""

from app.models.objective import Objective
from app.repositories.objective_repository import objective_repository
from app.schemas.objective import ObjectiveCreate, ObjectiveUpdate
from app.services.base_service import BaseService


class ObjectiveService(BaseService[Objective, ObjectiveCreate, ObjectiveUpdate]):
    """
    Maneja la logica basica de objetivos.
    """

    def __init__(self) -> None:
        super().__init__(objective_repository)


objective_service = ObjectiveService()
