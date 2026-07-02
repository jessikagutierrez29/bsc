"""
Servicio de variables de indicadores.

Agrupa las operaciones basicas para variables de indicadores.
"""

from app.models.indicator_variable import IndicatorVariable
from app.repositories.indicator_variable_repository import indicator_variable_repository
from app.schemas.indicator_variable import IndicatorVariableCreate, IndicatorVariableUpdate
from app.services.base_service import BaseService


class IndicatorVariableService(BaseService[IndicatorVariable, IndicatorVariableCreate, IndicatorVariableUpdate]):
    """
    Maneja la logica basica de variables de indicadores.
    """

    def __init__(self) -> None:
        super().__init__(indicator_variable_repository)


indicator_variable_service = IndicatorVariableService()
