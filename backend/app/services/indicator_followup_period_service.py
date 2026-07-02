"""
Servicio de periodos de seguimiento.

Agrupa las operaciones basicas para periodos de seguimiento.
"""

from app.models.indicator_followup_period import IndicatorFollowupPeriod
from app.repositories.indicator_followup_period_repository import indicator_followup_period_repository
from app.schemas.indicator_followup_period import IndicatorFollowupPeriodCreate, IndicatorFollowupPeriodUpdate
from app.services.base_service import BaseService


class IndicatorFollowupPeriodService(
    BaseService[IndicatorFollowupPeriod, IndicatorFollowupPeriodCreate, IndicatorFollowupPeriodUpdate]
):
    """
    Maneja la logica basica de periodos de seguimiento.
    """

    def __init__(self) -> None:
        super().__init__(indicator_followup_period_repository)


indicator_followup_period_service = IndicatorFollowupPeriodService()
