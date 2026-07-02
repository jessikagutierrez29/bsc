"""
Repository de variables de indicadores.

Centraliza las consultas basicas de variables de indicadores.
"""

from app.models.indicator_variable import IndicatorVariable
from app.repositories.base_repository import BaseRepository
from app.schemas.indicator_variable import IndicatorVariableCreate, IndicatorVariableUpdate


class IndicatorVariableRepository(BaseRepository[IndicatorVariable, IndicatorVariableCreate, IndicatorVariableUpdate]):
    """
    Maneja el acceso a datos de variables de indicadores.
    """

    def __init__(self) -> None:
        super().__init__(IndicatorVariable)


indicator_variable_repository = IndicatorVariableRepository()
