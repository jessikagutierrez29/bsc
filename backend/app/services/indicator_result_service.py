"""
Servicio de resultados de indicadores.

Agrupa las operaciones basicas para resultados de indicadores.
"""

from decimal import Decimal

from app.models.indicator import Indicator
from app.models.indicator_result import IndicatorResult
from app.repositories.indicator_result_repository import indicator_result_repository
from app.schemas.indicator_result import IndicatorResultCreate, IndicatorResultUpdate
from app.services.base_service import BaseService
from app.utils.formula_engine import evaluate_formula


class IndicatorResultService(BaseService[IndicatorResult, IndicatorResultCreate, IndicatorResultUpdate]):
    """
    Maneja la logica basica de resultados de indicadores.
    """

    def __init__(self) -> None:
        super().__init__(indicator_result_repository)

    def calculate_value(self, indicator: Indicator, values: dict[str, Decimal | int | float | str]) -> Decimal:
        """
        Calcula el resultado de un indicador usando su formula.
        """
        return evaluate_formula(indicator.formula_expression, values)


indicator_result_service = IndicatorResultService()
