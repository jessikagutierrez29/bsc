from datetime import datetime
from decimal import Decimal

from app.models.enums import FollowupSubmissionStatus
from app.schemas.base import IdMixin, ORMBaseModel, TimestampMixin


class FollowupSubmissionBase(ORMBaseModel):
    followup_period_id: int
    submitted_by: int
    version_number: int = 1
    calculated_result: Decimal | None = None
    compliance_percentage: Decimal | None = None
    status: FollowupSubmissionStatus | None = FollowupSubmissionStatus.SUBMITTED
    comments: str | None = None
    submitted_at: datetime | None = None


class FollowupSubmissionCreate(FollowupSubmissionBase):
    pass


class FollowupSubmissionUpdate(ORMBaseModel):
    followup_period_id: int | None = None
    submitted_by: int | None = None
    version_number: int | None = None
    calculated_result: Decimal | None = None
    compliance_percentage: Decimal | None = None
    status: FollowupSubmissionStatus | None = None
    comments: str | None = None
    submitted_at: datetime | None = None


class FollowupSubmissionRead(FollowupSubmissionBase, IdMixin, TimestampMixin):
    pass
