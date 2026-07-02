"""
Servicio de valores de variables.

Agrupa las operaciones basicas para valores capturados.
"""

from app.models.followup_variable_value import FollowupVariableValue
from app.repositories.followup_variable_value_repository import followup_variable_value_repository
from app.schemas.followup_variable_value import FollowupVariableValueCreate, FollowupVariableValueUpdate
from app.services.base_service import BaseService


class FollowupVariableValueService(
    BaseService[FollowupVariableValue, FollowupVariableValueCreate, FollowupVariableValueUpdate]
):
    """
    Maneja la logica basica de valores de variables.
    """

    def __init__(self) -> None:
        super().__init__(followup_variable_value_repository)


followup_variable_value_service = FollowupVariableValueService()
