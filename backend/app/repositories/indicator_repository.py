"""
Repository de indicadores.

Centraliza las consultas basicas de indicadores.
"""

from app.models.indicator import Indicator
from app.repositories.base_repository import BaseRepository
from app.schemas.indicator import IndicatorCreate, IndicatorUpdate


class IndicatorRepository(BaseRepository[Indicator, IndicatorCreate, IndicatorUpdate]):
    """
    Maneja el acceso a datos de indicadores.
    """

    def __init__(self) -> None:
        super().__init__(Indicator)


indicator_repository = IndicatorRepository()
