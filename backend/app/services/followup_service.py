"""
Servicio de registro de seguimientos.

Guarda valores, calcula la formula y registra el resultado.
"""

from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.enums import (
    AuditAction,
    FollowupPeriodStatus,
    FollowupSubmissionStatus,
    IndicatorResultStatus,
    IndicatorTargetDirection,
)
from app.models.evidence import Evidence
from app.models.followup_submission import FollowupSubmission
from app.models.followup_variable_value import FollowupVariableValue
from app.models.indicator_followup_period import IndicatorFollowupPeriod
from app.models.indicator_result import IndicatorResult
from app.models.indicator_variable import IndicatorVariable
from app.schemas.followup import FollowupEvidenceInput, FollowupEvidenceResponse, FollowupHistoryRow, FollowupSubmitResponse
from app.services.audit_log_service import audit_log_service
from app.utils.formula_engine import FormulaError, evaluate_formula, extract_formula_variables


class FollowupServiceError(ValueError):
    """
    Error usado cuando el seguimiento no se puede registrar.
    """


class FollowupService:
    """
    Maneja el registro real de seguimientos.
    """

    def create_submission(
        self,
        db: Session,
        followup_period_id: int,
        values: dict[str, Decimal | int | float | str],
        submitted_by: int,
        comments: str | None = None,
        evidence: FollowupEvidenceInput | None = None,
    ) -> FollowupSubmitResponse:
        """
        Registra valores, calcula la formula y guarda el resultado.
        """
        followup_period = self._get_followup_period(db, followup_period_id)
        indicator = followup_period.indicator
        indicator_variables = self._get_indicator_variables(db, indicator.id)
        numeric_values = self.validate_variables(indicator.formula_expression, indicator_variables, values)
        target_value_used = followup_period.target_value if followup_period.target_value is not None else indicator.target_value

        if not indicator.allow_multiple_submissions and self._has_submissions(db, followup_period_id):
            raise FollowupServiceError("El indicador no permite multiples envios para este seguimiento.")

        version = self._get_next_version(db, followup_period_id)
        calculated_result = self.calculate_result(indicator.formula_expression, numeric_values)
        compliance_percentage = self._calculate_compliance(target_value_used, calculated_result, indicator.target_direction)
        result_status = self._get_result_status(target_value_used, calculated_result, indicator.target_direction)
        is_overachieved = self._is_overachieved(target_value_used, calculated_result, indicator.target_direction)

        try:
            submission = FollowupSubmission(
                followup_period_id=followup_period_id,
                submitted_by=submitted_by,
                version_number=version,
                calculated_result=calculated_result,
                compliance_percentage=compliance_percentage,
                status=FollowupSubmissionStatus.SUBMITTED,
                comments=comments,
                submitted_at=datetime.now(timezone.utc),
            )
            db.add(submission)
            db.flush()

            self._save_variable_values(db, submission.id, indicator_variables, numeric_values)
            if evidence and evidence.file_name:
                db.add(
                    Evidence(
                        submission_id=submission.id,
                        file_name=evidence.file_name,
                        mime_type=evidence.mime_type,
                        file_size=evidence.file_size,
                        uploaded_by=submitted_by,
                    )
                )
            self.save_result(
                db,
                followup_period,
                submission,
                calculated_result,
                compliance_percentage,
                result_status,
                target_value_used=target_value_used,
                is_overachieved=is_overachieved,
            )

            followup_period.status = FollowupPeriodStatus.COMPLETED
            db.add(followup_period)
            audit_log_service.log_action(
                db,
                table_name="followup_submissions",
                record_id=submission.id,
                action=AuditAction.FOLLOWUP_SUBMISSION,
                changed_by_id=submitted_by,
                new_values={
                    "followup_period_id": followup_period_id,
                    "indicator_id": indicator.id,
                    "version_number": version,
                    "calculated_result": calculated_result,
                    "compliance_percentage": compliance_percentage,
                    "target_value_used": target_value_used,
                    "is_overachieved": is_overachieved,
                    "values": numeric_values,
                },
                description="Se registro un seguimiento.",
                commit=False,
            )
            db.commit()
            db.refresh(submission)

            return FollowupSubmitResponse(
                followup_id=followup_period_id,
                submission_id=submission.id,
                version=version,
                result=calculated_result,
                compliance=compliance_percentage,
                target_value_used=target_value_used,
                is_overachieved=is_overachieved,
            )
        except Exception:
            db.rollback()
            raise

    def get_indicator_history(self, db: Session, indicator_id: int) -> list[FollowupHistoryRow]:
        """
        Retorna los seguimientos reportados de un indicador.
        """
        rows = db.execute(
            select(IndicatorFollowupPeriod, FollowupSubmission, IndicatorResult, Evidence)
            .join(FollowupSubmission, FollowupSubmission.followup_period_id == IndicatorFollowupPeriod.id)
            .outerjoin(IndicatorResult, IndicatorResult.latest_submission_id == FollowupSubmission.id)
            .outerjoin(Evidence, Evidence.submission_id == FollowupSubmission.id)
            .where(IndicatorFollowupPeriod.indicator_id == indicator_id)
            .order_by(IndicatorFollowupPeriod.period_start.desc(), FollowupSubmission.version_number.desc())
        ).all()

        return [
            FollowupHistoryRow(
                followup_id=followup.id,
                period_name=followup.period_name,
                result=result.calculated_value if result else submission.calculated_result,
                compliance=result.compliance_percentage if result else submission.compliance_percentage,
                period_target_value=followup.target_value,
                target_value_used=result.target_value_used if result else followup.target_value or followup.indicator.target_value,
                is_overachieved=result.is_overachieved if result else False,
                status=(result.status.value if result and result.status else "SUBMITTED"),
                submitted_at=submission.submitted_at,
                evidence=FollowupEvidenceResponse(
                    id=evidence.id,
                    file_name=evidence.file_name,
                    file_path=evidence.file_path,
                    mime_type=evidence.mime_type,
                    file_size=evidence.file_size,
                ) if evidence else None,
            )
            for followup, submission, result, evidence in rows
        ]

    def validate_variables(
        self,
        formula: str,
        indicator_variables: list[IndicatorVariable],
        values: dict[str, Decimal | int | float | str],
    ) -> dict[str, Decimal]:
        """
        Valida que las variables enviadas pertenezcan al indicador.
        """
        variables_by_code = {variable.code: variable for variable in indicator_variables}
        received_codes = set(values.keys())
        valid_codes = set(variables_by_code.keys())
        formula_codes = extract_formula_variables(formula)

        unknown_codes = received_codes - valid_codes
        if unknown_codes:
            codes = ", ".join(sorted(unknown_codes))
            raise FollowupServiceError(f"Variables no validas para el indicador: {codes}.")

        missing_required = {variable.code for variable in indicator_variables if variable.is_required} - received_codes
        if missing_required:
            codes = ", ".join(sorted(missing_required))
            raise FollowupServiceError(f"Faltan variables requeridas: {codes}.")

        missing_formula_codes = formula_codes - received_codes
        if missing_formula_codes:
            codes = ", ".join(sorted(missing_formula_codes))
            raise FollowupServiceError(f"Faltan variables usadas en la formula: {codes}.")

        unknown_formula_codes = formula_codes - valid_codes
        if unknown_formula_codes:
            codes = ", ".join(sorted(unknown_formula_codes))
            raise FollowupServiceError(f"La formula usa variables no configuradas: {codes}.")

        return {code: self._to_decimal(code, value) for code, value in values.items()}

    def calculate_result(self, formula: str, values: dict[str, Decimal]) -> Decimal:
        """
        Calcula el resultado de la formula.
        """
        try:
            return evaluate_formula(formula, values)
        except FormulaError as exc:
            raise FollowupServiceError(str(exc)) from exc

    def save_result(
        self,
        db: Session,
        followup_period: IndicatorFollowupPeriod,
        submission: FollowupSubmission,
        calculated_result: Decimal,
        compliance_percentage: Decimal | None,
        result_status: IndicatorResultStatus,
        target_value_used: Decimal | None = None,
        is_overachieved: bool = False,
    ) -> IndicatorResult:
        """
        Guarda o actualiza el resultado del seguimiento.
        """
        statement = select(IndicatorResult).where(IndicatorResult.followup_period_id == followup_period.id)
        indicator_result = db.scalar(statement)

        if indicator_result is None:
            indicator_result = IndicatorResult(
                indicator_id=followup_period.indicator_id,
                followup_period_id=followup_period.id,
                latest_submission_id=submission.id,
            )

        indicator_result.latest_submission_id = submission.id
        indicator_result.calculated_value = calculated_result
        indicator_result.compliance_percentage = compliance_percentage
        indicator_result.target_value_used = target_value_used
        indicator_result.is_overachieved = is_overachieved
        indicator_result.status = result_status
        indicator_result.updated_at = datetime.now(timezone.utc)

        db.add(indicator_result)
        db.flush()
        return indicator_result

    def _get_followup_period(self, db: Session, followup_period_id: int) -> IndicatorFollowupPeriod:
        """
        Busca el periodo de seguimiento.
        """
        followup_period = db.get(IndicatorFollowupPeriod, followup_period_id)
        if followup_period is None:
            raise FollowupServiceError("El seguimiento no existe.")
        if followup_period.indicator is None:
            raise FollowupServiceError("El indicador del seguimiento no existe.")
        return followup_period

    def _get_indicator_variables(self, db: Session, indicator_id: int) -> list[IndicatorVariable]:
        """
        Obtiene las variables configuradas del indicador.
        """
        statement = select(IndicatorVariable).where(IndicatorVariable.indicator_id == indicator_id)
        return list(db.scalars(statement).all())

    def _get_next_version(self, db: Session, followup_period_id: int) -> int:
        """
        Calcula la siguiente version del envio.
        """
        statement = select(func.max(FollowupSubmission.version_number)).where(
            FollowupSubmission.followup_period_id == followup_period_id
        )
        current_version = db.scalar(statement)
        return int(current_version or 0) + 1

    def _has_submissions(self, db: Session, followup_period_id: int) -> bool:
        """
        Revisa si ya existen envios para el seguimiento.
        """
        statement = select(FollowupSubmission.id).where(FollowupSubmission.followup_period_id == followup_period_id).limit(1)
        return db.scalar(statement) is not None

    def _save_variable_values(
        self,
        db: Session,
        submission_id: int,
        indicator_variables: list[IndicatorVariable],
        values: dict[str, Decimal],
    ) -> None:
        """
        Guarda los valores ingresados para cada variable.
        """
        variables_by_code = {variable.code: variable for variable in indicator_variables}

        for code, value in values.items():
            db.add(
                FollowupVariableValue(
                    submission_id=submission_id,
                    indicator_variable_id=variables_by_code[code].id,
                    value_number=value,
                )
            )

        db.flush()

    def _to_decimal(self, code: str, value: Decimal | int | float | str) -> Decimal:
        """
        Convierte un valor a Decimal.
        """
        try:
            return Decimal(str(value))
        except InvalidOperation as exc:
            raise FollowupServiceError(f"El valor de '{code}' no es numerico.") from exc

    def _calculate_compliance(
        self,
        target_value: Decimal | None,
        calculated_result: Decimal,
        target_direction: IndicatorTargetDirection | None,
    ) -> Decimal | None:
        """
        Calcula el porcentaje de cumplimiento.
        """
        if target_value is None or target_value == 0:
            return None

        if target_direction == IndicatorTargetDirection.EQUAL_TO_TARGET:
            return Decimal("100") if calculated_result == target_value else Decimal("0")

        if target_direction == IndicatorTargetDirection.LESS_IS_BETTER:
            if calculated_result == 0:
                return Decimal("100")
            return (target_value / calculated_result) * Decimal("100")

        return (calculated_result / target_value) * Decimal("100")

    def _get_result_status(
        self,
        target_value: Decimal | None,
        calculated_result: Decimal,
        target_direction: IndicatorTargetDirection | None,
    ) -> IndicatorResultStatus:
        """
        Define el estado basico del resultado.
        """
        if target_value is None:
            return IndicatorResultStatus.WARNING

        if target_direction == IndicatorTargetDirection.EQUAL_TO_TARGET:
            return IndicatorResultStatus.SUCCESS if calculated_result == target_value else IndicatorResultStatus.DANGER

        if target_direction == IndicatorTargetDirection.LESS_IS_BETTER:
            return IndicatorResultStatus.SUCCESS if calculated_result <= target_value else IndicatorResultStatus.DANGER

        return IndicatorResultStatus.SUCCESS if calculated_result >= target_value else IndicatorResultStatus.DANGER

    def _is_overachieved(
        self,
        target_value: Decimal | None,
        calculated_result: Decimal,
        target_direction: IndicatorTargetDirection | None,
    ) -> bool:
        """
        Indica si el resultado supero la meta evaluada para el periodo.
        """
        if target_value is None:
            return False

        if target_direction == IndicatorTargetDirection.EQUAL_TO_TARGET:
            return False

        if target_direction == IndicatorTargetDirection.LESS_IS_BETTER:
            return calculated_result < target_value

        return calculated_result > target_value


followup_service = FollowupService()
