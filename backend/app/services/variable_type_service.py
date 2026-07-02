"""
Servicio de tipos de variable.

Agrupa las operaciones basicas para tipos de variable.
"""

from app.models.variable_type import VariableType
from app.repositories.variable_type_repository import variable_type_repository
from app.schemas.variable_type import VariableTypeCreate, VariableTypeUpdate
from app.services.base_service import BaseService


class VariableTypeService(BaseService[VariableType, VariableTypeCreate, VariableTypeUpdate]):
    """
    Maneja la logica basica de tipos de variable.
    """

    def __init__(self) -> None:
        super().__init__(variable_type_repository)


variable_type_service = VariableTypeService()
