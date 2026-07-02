"""
Repository de key results.

Centraliza las consultas basicas de key results.
"""

from app.models.key_result import KeyResult
from app.repositories.base_repository import BaseRepository
from app.schemas.key_result import KeyResultCreate, KeyResultUpdate


class KeyResultRepository(BaseRepository[KeyResult, KeyResultCreate, KeyResultUpdate]):
    """
    Maneja el acceso a datos de key results.
    """

    def __init__(self) -> None:
        super().__init__(KeyResult)


key_result_repository = KeyResultRepository()
