"""
Servicio de key results.

Agrupa las operaciones basicas para key results.
"""

from app.models.key_result import KeyResult
from app.repositories.key_result_repository import key_result_repository
from app.schemas.key_result import KeyResultCreate, KeyResultUpdate
from app.services.base_service import BaseService


class KeyResultService(BaseService[KeyResult, KeyResultCreate, KeyResultUpdate]):
    """
    Maneja la logica basica de key results.
    """

    def __init__(self) -> None:
        super().__init__(key_result_repository)


key_result_service = KeyResultService()
