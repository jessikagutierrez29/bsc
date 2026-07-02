"""
Servicio de periodos estrategicos.

Agrupa las operaciones basicas para periodos estrategicos.
"""

from app.models.strategic_period import StrategicPeriod
from app.repositories.strategic_period_repository import strategic_period_repository
from app.schemas.strategic_period import StrategicPeriodCreate, StrategicPeriodUpdate
from app.services.base_service import BaseService


class StrategicPeriodService(BaseService[StrategicPeriod, StrategicPeriodCreate, StrategicPeriodUpdate]):
    """
    Maneja la logica basica de periodos estrategicos.
    """

    def __init__(self) -> None:
        super().__init__(strategic_period_repository)


strategic_period_service = StrategicPeriodService()
