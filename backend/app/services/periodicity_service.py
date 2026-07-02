"""
Servicio de periodicidades.

Agrupa las operaciones basicas para periodicidades.
"""

from app.models.periodicity import Periodicity
from app.repositories.periodicity_repository import periodicity_repository
from app.schemas.periodicity import PeriodicityCreate, PeriodicityUpdate
from app.services.base_service import BaseService


class PeriodicityService(BaseService[Periodicity, PeriodicityCreate, PeriodicityUpdate]):
    """
    Maneja la logica basica de periodicidades.
    """

    def __init__(self) -> None:
        super().__init__(periodicity_repository)


periodicity_service = PeriodicityService()
