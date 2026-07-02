"""
Repository de periodicidades.

Centraliza las consultas basicas de periodicidades.
"""

from app.models.periodicity import Periodicity
from app.repositories.base_repository import BaseRepository
from app.schemas.periodicity import PeriodicityCreate, PeriodicityUpdate


class PeriodicityRepository(BaseRepository[Periodicity, PeriodicityCreate, PeriodicityUpdate]):
    """
    Maneja el acceso a datos de periodicidades.
    """

    def __init__(self) -> None:
        super().__init__(Periodicity)


periodicity_repository = PeriodicityRepository()
