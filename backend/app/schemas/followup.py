"""
Schemas para registrar seguimientos.

Define el contrato usado cuando un usuario envia valores.
"""

from decimal import Decimal
from datetime import datetime

from app.schemas.base import ORMBaseModel


class FollowupEvidenceInput(ORMBaseModel):
    file_name: str | None = None
    mime_type: str | None = None
    file_size: int | None = None


class FollowupSubmitRequest(ORMBaseModel):
    """
    Datos enviados para registrar un seguimiento.
    """

    values: dict[str, Decimal | int | float | str]
    comments: str | None = None
    evidence: FollowupEvidenceInput | None = None


class FollowupSubmitResponse(ORMBaseModel):
    """
    Respuesta despues de registrar un seguimiento.
    """

    followup_id: int
    submission_id: int
    version: int
    result: Decimal
    compliance: Decimal | None = None
    target_value_used: Decimal | None = None
    is_overachieved: bool = False


class FollowupEvidenceResponse(ORMBaseModel):
    id: int
    file_name: str | None = None
    file_path: str | None = None
    mime_type: str | None = None
    file_size: int | None = None


class FollowupHistoryRow(ORMBaseModel):
    followup_id: int
    period_name: str
    result: Decimal | None = None
    compliance: Decimal | None = None
    period_target_value: Decimal | None = None
    target_value_used: Decimal | None = None
    is_overachieved: bool = False
    status: str
    submitted_at: datetime | None = None
    evidence: FollowupEvidenceResponse | None = None
