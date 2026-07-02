"""
Servicio de indicadores.

Agrupa las operaciones basicas para indicadores.
"""

import logging
from typing import Any

from sqlalchemy.orm import Session

from app.models.enums import AuditAction
from app.models.indicator import Indicator
from app.repositories.indicator_repository import indicator_repository
from app.schemas.indicator import IndicatorCreate, IndicatorUpdate
from app.services.audit_log_service import audit_log_service
from app.services.base_service import BaseService
from app.services.followup_generation_service import followup_generation_service

logger = logging.getLogger(__name__)


class IndicatorService(BaseService[Indicator, IndicatorCreate, IndicatorUpdate]):
    """
    Maneja la logica basica de indicadores.
    """

    def __init__(self) -> None:
        super().__init__(indicator_repository)

    def create(self, db: Session, obj_in: IndicatorCreate) -> Indicator:
        """
        Crea un indicador y genera sus seguimientos.
        """
        indicator = self.repository.create(db, obj_in)
        followup_generation_service.generate_followups_for_indicator(db, indicator)
        db.commit()
        db.refresh(indicator)
        audit_log_service.log_action(
            db,
            table_name="indicators",
            record_id=indicator.id,
            action=AuditAction.CREATE,
            new_values=self._indicator_to_dict(indicator),
            description="Se creo un indicador.",
        )
        return indicator

    def update(self, db: Session, db_obj: Indicator, obj_in: IndicatorUpdate | dict[str, Any]) -> Indicator:
        """
        Actualiza un indicador sin regenerar seguimientos.
        """
        update_data = obj_in if isinstance(obj_in, dict) else obj_in.model_dump(exclude_unset=True)
        fields_that_need_regeneration = {"periodicity_id", "start_date", "end_date"}

        if fields_that_need_regeneration.intersection(update_data):
            logger.warning("El indicador cambio fechas o periodicidad. La regeneracion se hara en una fase posterior.")

        old_values = self._indicator_to_dict(db_obj)
        indicator = self.repository.update(db, db_obj, obj_in)
        action = AuditAction.UPDATE

        if "formula_expression" in update_data:
            action = AuditAction.FORMULA_CHANGE
        elif "target_value" in update_data:
            action = AuditAction.TARGET_CHANGE

        audit_log_service.log_action(
            db,
            table_name="indicators",
            record_id=indicator.id,
            action=action,
            old_values=old_values,
            new_values=self._indicator_to_dict(indicator),
            description="Se actualizo un indicador.",
        )
        return indicator

    def _indicator_to_dict(self, indicator: Indicator) -> dict[str, Any]:
        """
        Convierte un indicador a datos simples para auditoria.
        """
        return {
            "id": indicator.id,
            "key_result_id": indicator.key_result_id,
            "assigned_user_id": indicator.assigned_user_id,
            "name": indicator.name,
            "description": indicator.description,
            "formula_expression": indicator.formula_expression,
            "target_value": indicator.target_value,
            "indicator_type_id": indicator.indicator_type_id,
            "periodicity_id": indicator.periodicity_id,
            "start_date": indicator.start_date,
            "end_date": indicator.end_date,
            "is_active": indicator.is_active,
            "target_direction": indicator.target_direction,
            "allow_multiple_submissions": indicator.allow_multiple_submissions,
        }


indicator_service = IndicatorService()
