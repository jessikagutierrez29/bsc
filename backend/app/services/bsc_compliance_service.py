"""
Servicio interno para calcular cumplimiento en la jerarquia BSC.
"""

from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.indicator import Indicator
from app.models.indicator_result import IndicatorResult
from app.models.key_result import KeyResult


class BscComplianceService:
    """
    Calcula cumplimiento agregado sin cambiar endpoints existentes.

    weight_percentage queda preparado en base de datos, pero no se usa todavia
    para no alterar el comportamiento funcional actual.
    """

    def get_latest_indicator_compliance(self, db: Session, indicator_id: int) -> Decimal | None:
        result = db.scalars(
            select(IndicatorResult)
            .where(IndicatorResult.indicator_id == indicator_id)
            .order_by(IndicatorResult.updated_at.desc(), IndicatorResult.id.desc())
            .limit(1)
        ).first()

        if result is None:
            return None

        return result.compliance_percentage

    def calculate_key_result_compliance(self, db: Session, key_result_id: int) -> Decimal | None:
        indicator_ids = db.scalars(
            select(Indicator.id).where(Indicator.key_result_id == key_result_id).order_by(Indicator.id)
        ).all()
        values = [
            compliance
            for indicator_id in indicator_ids
            if (compliance := self.get_latest_indicator_compliance(db, indicator_id)) is not None
        ]

        return self._average(values)

    def calculate_objective_compliance(self, db: Session, objective_id: int) -> Decimal | None:
        key_result_ids = db.scalars(
            select(KeyResult.id).where(KeyResult.objective_id == objective_id).order_by(KeyResult.id)
        ).all()
        values = [
            compliance
            for key_result_id in key_result_ids
            if (compliance := self.calculate_key_result_compliance(db, key_result_id)) is not None
        ]

        return self._average(values)

    def _average(self, values: list[Decimal]) -> Decimal | None:
        if not values:
            return None

        return sum(values, Decimal("0")) / Decimal(len(values))


bsc_compliance_service = BscComplianceService()
