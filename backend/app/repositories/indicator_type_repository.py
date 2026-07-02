"""
Repository de tipos de indicador.

Centraliza las consultas basicas de tipos de indicador.
"""

from app.models.indicator_type import IndicatorType
from app.repositories.base_repository import BaseRepository
from app.schemas.indicator_type import IndicatorTypeCreate, IndicatorTypeUpdate


class IndicatorTypeRepository(BaseRepository[IndicatorType, IndicatorTypeCreate, IndicatorTypeUpdate]):
    """
    Maneja el acceso a datos de tipos de indicador.
    """

    def __init__(self) -> None:
        super().__init__(IndicatorType)


indicator_type_repository = IndicatorTypeRepository()
