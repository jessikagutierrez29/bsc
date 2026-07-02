"""
Repository de tipos de variable.

Centraliza las consultas basicas de tipos de variable.
"""

from app.models.variable_type import VariableType
from app.repositories.base_repository import BaseRepository
from app.schemas.variable_type import VariableTypeCreate, VariableTypeUpdate


class VariableTypeRepository(BaseRepository[VariableType, VariableTypeCreate, VariableTypeUpdate]):
    """
    Maneja el acceso a datos de tipos de variable.
    """

    def __init__(self) -> None:
        super().__init__(VariableType)


variable_type_repository = VariableTypeRepository()
