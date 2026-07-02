"""
Repository de periodos de seguimiento.

Centraliza las consultas basicas de periodos de seguimiento.
"""

from app.models.indicator_followup_period import IndicatorFollowupPeriod
from app.repositories.base_repository import BaseRepository
from app.schemas.indicator_followup_period import IndicatorFollowupPeriodCreate, IndicatorFollowupPeriodUpdate


class IndicatorFollowupPeriodRepository(
    BaseRepository[IndicatorFollowupPeriod, IndicatorFollowupPeriodCreate, IndicatorFollowupPeriodUpdate]
):
    """
    Maneja el acceso a datos de periodos de seguimiento.
    """

    def __init__(self) -> None:
        super().__init__(IndicatorFollowupPeriod)


indicator_followup_period_repository = IndicatorFollowupPeriodRepository()
