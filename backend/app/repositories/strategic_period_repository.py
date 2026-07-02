"""
Repository de periodos estrategicos.

Centraliza las consultas basicas de periodos estrategicos.
"""

from app.models.strategic_period import StrategicPeriod
from app.repositories.base_repository import BaseRepository
from app.schemas.strategic_period import StrategicPeriodCreate, StrategicPeriodUpdate


class StrategicPeriodRepository(BaseRepository[StrategicPeriod, StrategicPeriodCreate, StrategicPeriodUpdate]):
    """
    Maneja el acceso a datos de periodos estrategicos.
    """

    def __init__(self) -> None:
        super().__init__(StrategicPeriod)


strategic_period_repository = StrategicPeriodRepository()
