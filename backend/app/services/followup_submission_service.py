"""
Servicio de envios de seguimiento.

Agrupa las operaciones basicas para envios de seguimiento.
"""

from app.models.followup_submission import FollowupSubmission
from app.repositories.followup_submission_repository import followup_submission_repository
from app.schemas.followup_submission import FollowupSubmissionCreate, FollowupSubmissionUpdate
from app.services.base_service import BaseService


class FollowupSubmissionService(BaseService[FollowupSubmission, FollowupSubmissionCreate, FollowupSubmissionUpdate]):
    """
    Maneja la logica basica de envios de seguimiento.
    """

    def __init__(self) -> None:
        super().__init__(followup_submission_repository)


followup_submission_service = FollowupSubmissionService()
