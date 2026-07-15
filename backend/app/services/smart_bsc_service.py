"""
Servicio funcional de lectura para la arquitectura SMART del BSC.

Indicator se conserva como implementacion tecnica, pero aqui se serializa como
measurement para que los clientes no dependan del nombre interno.
"""

from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import UserRole
from app.models.evidence import Evidence
from app.models.followup_submission import FollowupSubmission
from app.models.indicator import Indicator
from app.models.indicator_followup_period import IndicatorFollowupPeriod
from app.models.indicator_result import IndicatorResult
from app.models.indicator_variable import IndicatorVariable
from app.models.key_result import KeyResult
from app.models.objective import Objective
from app.models.user import User
from app.schemas.followup import FollowupEvidenceResponse
from app.schemas.smart_bsc import (
    SmartFollowupSummaryRead,
    SmartKeyResultRead,
    SmartMeasurementRead,
    SmartObjectiveRead,
)


class SmartBscService:
    """
    Construye vistas funcionales Objective SMART -> KR -> measurement.
    """

    def get_objectives_tree(self, db: Session, current_user: User) -> list[SmartObjectiveRead]:
        objectives = db.scalars(self._visible_objectives_statement(current_user)).all()
        return [
            smart_objective
            for objective in objectives
            if (smart_objective := self._build_objective(db, objective, current_user)) is not None
        ]

    def get_objective_detail(self, db: Session, objective_id: int, current_user: User) -> SmartObjectiveRead | None:
        objective = db.scalar(self._visible_objectives_statement(current_user).where(Objective.id == objective_id).limit(1))
        if objective is None:
            return None
        return self._build_objective(db, objective, current_user)

    def get_key_result_detail(self, db: Session, key_result_id: int, current_user: User) -> SmartKeyResultRead | None:
        key_result = db.scalar(self._visible_key_results_statement(current_user).where(KeyResult.id == key_result_id).limit(1))
        if key_result is None:
            return None
        return self._build_key_result(db, key_result, current_user)

    def _build_objective(self, db: Session, objective: Objective, current_user: User) -> SmartObjectiveRead | None:
        key_results = db.scalars(
            self._visible_key_results_statement(current_user)
            .where(KeyResult.objective_id == objective.id)
            .order_by(KeyResult.id)
        ).all()
        smart_key_results = [
            smart_key_result
            for key_result in key_results
            if (smart_key_result := self._build_key_result(db, key_result, current_user)) is not None
        ]

        if not smart_key_results:
            return None

        return SmartObjectiveRead(
            id=objective.id,
            perspective_id=objective.perspective_id,
            title=objective.title,
            description=objective.description,
            status=objective.status,
            start_date=objective.start_date,
            end_date=objective.end_date,
            compliance=self._average([key_result.compliance for key_result in smart_key_results]),
            key_results=smart_key_results,
        )

    def _build_key_result(self, db: Session, key_result: KeyResult, current_user: User) -> SmartKeyResultRead | None:
        measurement = self._get_primary_measurement(db, key_result.id, current_user)
        if current_user.role == UserRole.LEADER and measurement is None:
            return None
        smart_measurement = self._build_measurement(db, measurement) if measurement else None

        return SmartKeyResultRead(
            id=key_result.id,
            objective_id=key_result.objective_id,
            title=key_result.title,
            description=key_result.description,
            target_date=key_result.target_date,
            weight_percentage=key_result.weight_percentage,
            compliance=smart_measurement.latest_compliance if smart_measurement else None,
            measurement=smart_measurement,
        )

    def _get_primary_measurement(self, db: Session, key_result_id: int, current_user: User) -> Indicator | None:
        """
        Expone como maximo una medicion activa por KR.

        Si existen varias, se toma la activa con id mas alto para mantener una
        regla consistente sin alterar datos existentes.
        """
        statement = (
            select(Indicator)
            .where(
                Indicator.key_result_id == key_result_id,
                Indicator.is_active.is_(True),
            )
            .order_by(Indicator.id.desc())
            .limit(1)
        )

        if current_user.role == UserRole.LEADER:
            statement = statement.where(Indicator.assigned_user_id == current_user.id)

        return db.scalars(statement).first()

    def _visible_objectives_statement(self, current_user: User):
        statement = select(Objective).order_by(Objective.id)

        if current_user.role == UserRole.LEADER:
            statement = (
                select(Objective)
                .join(KeyResult, KeyResult.objective_id == Objective.id)
                .join(Indicator, Indicator.key_result_id == KeyResult.id)
                .where(Indicator.assigned_user_id == current_user.id)
                .distinct()
                .order_by(Objective.id)
            )

        return statement

    def _visible_key_results_statement(self, current_user: User):
        statement = select(KeyResult).order_by(KeyResult.id)

        if current_user.role == UserRole.LEADER:
            statement = (
                select(KeyResult)
                .join(Indicator, Indicator.key_result_id == KeyResult.id)
                .where(Indicator.assigned_user_id == current_user.id)
                .distinct()
                .order_by(KeyResult.id)
            )

        return statement

    def _build_measurement(self, db: Session, measurement: Indicator) -> SmartMeasurementRead:
        variables = db.scalars(
            select(IndicatorVariable).where(IndicatorVariable.indicator_id == measurement.id).order_by(IndicatorVariable.id)
        ).all()
        followups = db.scalars(
            select(IndicatorFollowupPeriod)
            .where(IndicatorFollowupPeriod.indicator_id == measurement.id)
            .order_by(IndicatorFollowupPeriod.period_start.desc(), IndicatorFollowupPeriod.id.desc())
        ).all()
        smart_followups = [self._build_followup_summary(db, followup) for followup in followups]
        latest_result = self._get_latest_result(db, measurement.id)

        return SmartMeasurementRead(
            id=measurement.id,
            name=measurement.name,
            description=measurement.description,
            formula_expression=measurement.formula_expression,
            target_value=measurement.target_value,
            value_type=measurement.value_type,
            value_type_label=measurement.value_type_label,
            target_direction=measurement.target_direction,
            assigned_user_id=measurement.assigned_user_id,
            measurement_type_id=measurement.indicator_type_id,
            periodicity_id=measurement.periodicity_id,
            start_date=measurement.start_date,
            end_date=measurement.end_date,
            is_active=measurement.is_active,
            variables=[
                {
                    "id": variable.id,
                    "code": variable.code,
                    "name": variable.name,
                    "description": variable.description,
                    "variable_type_id": variable.variable_type_id,
                    "default_value": variable.default_value,
                    "is_required": variable.is_required,
                }
                for variable in variables
            ],
            latest_result=latest_result.calculated_value if latest_result else None,
            latest_compliance=latest_result.compliance_percentage if latest_result else None,
            latest_target_value_used=latest_result.target_value_used if latest_result else None,
            latest_is_overachieved=latest_result.is_overachieved if latest_result else False,
            followups=smart_followups,
        )

    def _build_followup_summary(self, db: Session, followup: IndicatorFollowupPeriod) -> SmartFollowupSummaryRead:
        latest_submission = self._get_latest_submission(db, followup.id)
        result = self._get_result_for_followup(db, followup.id)
        evidences = self._get_evidences(db, latest_submission.id) if latest_submission else []

        return SmartFollowupSummaryRead(
            followup_id=followup.id,
            period_name=followup.period_name,
            period_start=followup.period_start,
            period_end=followup.period_end,
            due_date=followup.due_date,
            period_target_value=followup.target_value,
            target_value_used=result.target_value_used if result else followup.target_value or followup.indicator.target_value,
            status=followup.status.value if followup.status else "",
            latest_submission_id=latest_submission.id if latest_submission else None,
            submitted_at=latest_submission.submitted_at if latest_submission else None,
            result=result.calculated_value if result else latest_submission.calculated_result if latest_submission else None,
            compliance=result.compliance_percentage if result else latest_submission.compliance_percentage if latest_submission else None,
            is_overachieved=result.is_overachieved if result else False,
            result_status=result.status.value if result and result.status else None,
            evidences=evidences,
        )

    def _get_latest_submission(self, db: Session, followup_id: int) -> FollowupSubmission | None:
        return db.scalars(
            select(FollowupSubmission)
            .where(FollowupSubmission.followup_period_id == followup_id)
            .order_by(FollowupSubmission.version_number.desc(), FollowupSubmission.id.desc())
            .limit(1)
        ).first()

    def _get_result_for_followup(self, db: Session, followup_id: int) -> IndicatorResult | None:
        return db.scalars(
            select(IndicatorResult)
            .where(IndicatorResult.followup_period_id == followup_id)
            .order_by(IndicatorResult.updated_at.desc(), IndicatorResult.id.desc())
            .limit(1)
        ).first()

    def _get_latest_result(self, db: Session, measurement_id: int) -> IndicatorResult | None:
        return db.scalars(
            select(IndicatorResult)
            .where(IndicatorResult.indicator_id == measurement_id)
            .order_by(IndicatorResult.updated_at.desc(), IndicatorResult.id.desc())
            .limit(1)
        ).first()

    def _get_evidences(self, db: Session, submission_id: int) -> list[FollowupEvidenceResponse]:
        evidences = db.scalars(
            select(Evidence).where(Evidence.submission_id == submission_id).order_by(Evidence.id)
        ).all()
        return [
            FollowupEvidenceResponse(
                id=evidence.id,
                file_name=evidence.file_name,
                file_path=evidence.file_path,
                mime_type=evidence.mime_type,
                file_size=evidence.file_size,
            )
            for evidence in evidences
        ]

    def _average(self, values: list[Decimal | None]) -> Decimal | None:
        present_values = [value for value in values if value is not None]
        if not present_values:
            return None
        return sum(present_values, Decimal("0")) / Decimal(len(present_values))


smart_bsc_service = SmartBscService()
