"""
Servicio de indicadores.

Agrupa las operaciones basicas para indicadores.
"""

import logging
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import AuditAction
from app.models.enums import UserRole
from app.models.indicator_followup_period import IndicatorFollowupPeriod
from app.models.indicator import Indicator
from app.models.key_result import KeyResult
from app.models.objective import Objective
from app.models.user import User
from app.repositories.indicator_repository import indicator_repository
from app.schemas.indicator import IndicatorCreate, IndicatorPeriodTargetInput, IndicatorUpdate
from app.services.audit_log_service import audit_log_service
from app.services.base_service import BaseService
from app.services.followup_generation_service import followup_generation_service

logger = logging.getLogger(__name__)


class IndicatorServiceError(ValueError):
    """
    Error funcional de indicadores.
    """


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
        payload = obj_in.model_dump()
        period_targets = payload.pop("period_targets", [])
        self._ensure_single_indicator_per_key_result(db, payload["key_result_id"])
        payload["assigned_user_id"] = self._resolve_assigned_user_id(
            db=db,
            key_result_id=payload["key_result_id"],
            fallback_assigned_user_id=payload.get("assigned_user_id"),
        )
        indicator = Indicator(**payload)
        db.add(indicator)
        db.commit()
        db.refresh(indicator)
        followup_generation_service.generate_followups_for_indicator(db, indicator)
        self._apply_period_targets(db, indicator.id, period_targets)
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
        period_targets = update_data.pop("period_targets", None)
        effective_key_result_id = update_data.get("key_result_id", db_obj.key_result_id)
        self._ensure_single_indicator_per_key_result(db, effective_key_result_id, current_indicator_id=db_obj.id)
        update_data["assigned_user_id"] = self._resolve_assigned_user_id(
            db=db,
            key_result_id=effective_key_result_id,
            fallback_assigned_user_id=update_data.get("assigned_user_id", db_obj.assigned_user_id),
        )
        fields_that_need_regeneration = {"periodicity_id", "start_date", "end_date"}

        if fields_that_need_regeneration.intersection(update_data):
            logger.warning("El indicador cambio fechas o periodicidad. La regeneracion se hara en una fase posterior.")

        old_values = self._indicator_to_dict(db_obj)
        indicator = self.repository.update(db, db_obj, update_data)
        if period_targets is not None:
            self._apply_period_targets(db, indicator.id, period_targets)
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

    def get_multi_visible_for_user(
        self,
        db: Session,
        current_user: User,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Indicator]:
        """
        Lista indicadores visibles segun el rol del usuario autenticado.
        """
        statement = select(Indicator).order_by(Indicator.id).offset(skip).limit(limit)

        if current_user.role == UserRole.LEADER:
            statement = (
                select(Indicator)
                .where(Indicator.assigned_user_id == current_user.id)
                .order_by(Indicator.id)
                .offset(skip)
                .limit(limit)
            )

        return list(db.scalars(statement).all())

    def get_visible_for_user(self, db: Session, indicator_id: int, current_user: User) -> Indicator | None:
        """
        Obtiene un indicador visible para el usuario autenticado.
        """
        statement = select(Indicator).where(Indicator.id == indicator_id)

        if current_user.role == UserRole.LEADER:
            statement = statement.where(Indicator.assigned_user_id == current_user.id)

        return db.scalar(statement)

    def _apply_period_targets(
        self,
        db: Session,
        indicator_id: int,
        period_targets: list[IndicatorPeriodTargetInput | dict[str, Any]],
    ) -> None:
        """
        Asigna metas por periodo sobre los seguimientos ya generados.
        """
        if not period_targets:
            return

        followups = db.scalars(
            select(IndicatorFollowupPeriod)
            .where(IndicatorFollowupPeriod.indicator_id == indicator_id)
            .order_by(IndicatorFollowupPeriod.period_start, IndicatorFollowupPeriod.id)
        ).all()
        targets_by_window = {
            (target["period_start"], target["period_end"]): target.get("target_value")
            for target in [
                target.model_dump() if isinstance(target, IndicatorPeriodTargetInput) else target
                for target in period_targets
            ]
        }

        for followup in followups:
            key = (followup.period_start, followup.period_end)
            if key not in targets_by_window:
                continue
            followup.target_value = targets_by_window[key]
            db.add(followup)

        db.flush()

    def _resolve_assigned_user_id(
        self,
        db: Session,
        key_result_id: int,
        fallback_assigned_user_id: int | None,
    ) -> int | None:
        """
        Usa el responsable del objetivo SMART como fuente oficial cuando exista.
        """
        objective_responsible_id = db.scalar(
            select(Objective.responsible_user_id)
            .join(KeyResult, KeyResult.objective_id == Objective.id)
            .where(KeyResult.id == key_result_id)
            .limit(1)
        )
        return objective_responsible_id or fallback_assigned_user_id

    def _ensure_single_indicator_per_key_result(
        self,
        db: Session,
        key_result_id: int,
        current_indicator_id: int | None = None,
    ) -> None:
        """
        En el flujo SMART cada KR debe tener un unico indicador.
        """
        existing_indicator_id = db.scalar(
            select(Indicator.id)
            .where(Indicator.key_result_id == key_result_id)
            .limit(1)
        )
        if existing_indicator_id is None:
            return
        if current_indicator_id is not None and existing_indicator_id == current_indicator_id:
            return
        raise IndicatorServiceError("Este KR ya tiene un indicador configurado. En SMART cada KR funciona como un unico indicador.")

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
            "value_type": indicator.value_type,
            "value_type_label": indicator.value_type_label,
            "indicator_type_id": indicator.indicator_type_id,
            "periodicity_id": indicator.periodicity_id,
            "start_date": indicator.start_date,
            "end_date": indicator.end_date,
            "is_active": indicator.is_active,
            "target_direction": indicator.target_direction,
            "allow_multiple_submissions": indicator.allow_multiple_submissions,
        }


indicator_service = IndicatorService()
