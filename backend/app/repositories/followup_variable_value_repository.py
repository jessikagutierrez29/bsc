"""
Repository de valores de variables.

Centraliza las consultas basicas de valores capturados en seguimientos.
"""

from app.models.followup_variable_value import FollowupVariableValue
from app.repositories.base_repository import BaseRepository
from app.schemas.followup_variable_value import FollowupVariableValueCreate, FollowupVariableValueUpdate


class FollowupVariableValueRepository(
    BaseRepository[FollowupVariableValue, FollowupVariableValueCreate, FollowupVariableValueUpdate]
):
    """
    Maneja el acceso a datos de valores de variables.
    """

    def __init__(self) -> None:
        super().__init__(FollowupVariableValue)


followup_variable_value_repository = FollowupVariableValueRepository()
