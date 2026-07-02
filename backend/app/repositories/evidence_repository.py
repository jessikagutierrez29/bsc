"""
Repository de evidencias.

Centraliza las consultas basicas de evidencias.
"""

from app.models.evidence import Evidence
from app.repositories.base_repository import BaseRepository
from app.schemas.evidence import EvidenceCreate, EvidenceUpdate


class EvidenceRepository(BaseRepository[Evidence, EvidenceCreate, EvidenceUpdate]):
    """
    Maneja el acceso a datos de evidencias.
    """

    def __init__(self) -> None:
        super().__init__(Evidence)


evidence_repository = EvidenceRepository()
