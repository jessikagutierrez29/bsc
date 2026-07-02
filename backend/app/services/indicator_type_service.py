"""
Servicio de tipos de indicador.

Agrupa las operaciones basicas para tipos de indicador.
"""

from app.models.indicator_type import IndicatorType
from app.repositories.indicator_type_repository import indicator_type_repository
from app.schemas.indicator_type import IndicatorTypeCreate, IndicatorTypeUpdate
from app.services.base_service import BaseService


class IndicatorTypeService(BaseService[IndicatorType, IndicatorTypeCreate, IndicatorTypeUpdate]):
    """
    Maneja la logica basica de tipos de indicador.
    """

    def __init__(self) -> None:
        super().__init__(indicator_type_repository)


indicator_type_service = IndicatorTypeService()
