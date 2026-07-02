"""
Repository de envios de seguimiento.

Centraliza las consultas basicas de envios de seguimiento.
"""

from app.models.followup_submission import FollowupSubmission
from app.repositories.base_repository import BaseRepository
from app.schemas.followup_submission import FollowupSubmissionCreate, FollowupSubmissionUpdate


class FollowupSubmissionRepository(BaseRepository[FollowupSubmission, FollowupSubmissionCreate, FollowupSubmissionUpdate]):
    """
    Maneja el acceso a datos de envios de seguimiento.
    """

    def __init__(self) -> None:
        super().__init__(FollowupSubmission)


followup_submission_repository = FollowupSubmissionRepository()
