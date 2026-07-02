"""
Servicio de evidencias.

Agrupa las operaciones basicas para evidencias.
"""

from app.models.evidence import Evidence
from app.repositories.evidence_repository import evidence_repository
from app.schemas.evidence import EvidenceCreate, EvidenceUpdate
from app.services.base_service import BaseService


class EvidenceService(BaseService[Evidence, EvidenceCreate, EvidenceUpdate]):
    """
    Maneja la logica basica de evidencias.
    """

    def __init__(self) -> None:
        super().__init__(evidence_repository)


evidence_service = EvidenceService()
