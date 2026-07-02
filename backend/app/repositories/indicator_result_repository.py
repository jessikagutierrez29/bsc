"""
Repository de resultados de indicadores.

Centraliza las consultas basicas de resultados de indicadores.
"""

from app.models.indicator_result import IndicatorResult
from app.repositories.base_repository import BaseRepository
from app.schemas.indicator_result import IndicatorResultCreate, IndicatorResultUpdate


class IndicatorResultRepository(BaseRepository[IndicatorResult, IndicatorResultCreate, IndicatorResultUpdate]):
    """
    Maneja el acceso a datos de resultados de indicadores.
    """

    def __init__(self) -> None:
        super().__init__(IndicatorResult)


indicator_result_repository = IndicatorResultRepository()
