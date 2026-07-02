"""
Servicio del dashboard.

Aqui se calculan los datos resumidos para la vista de gerencia.
"""

from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.area import Area
from app.models.enums import FollowupPeriodStatus, IndicatorTargetDirection, StrategicPeriodStatus
from app.models.followup_submission import FollowupSubmission
from app.models.indicator import Indicator
from app.models.indicator_followup_period import IndicatorFollowupPeriod
from app.models.indicator_result import IndicatorResult
from app.models.key_result import KeyResult
from app.models.objective import Objective
from app.models.perspective import Perspective
from app.models.strategic_period import StrategicPeriod
from app.models.user import User
from app.schemas.dashboard import (
    DashboardSummaryResponse,
    IndicatorAtRiskResponse,
    LeaderDashboardResponse,
    PendingFollowupResponse,
    PerspectiveDashboardResponse,
)


class DashboardService:
    """
    Consulta informacion resumida del BSC.
    """

    def get_summary(self, db: Session) -> DashboardSummaryResponse:
        """
        Obtiene el resumen general del BSC.
        """
        today = date.today()

        return DashboardSummaryResponse(
            active_strategic_periods=self._count(
                db,
                select(func.count(StrategicPeriod.id)).where(StrategicPeriod.status == StrategicPeriodStatus.ACTIVE),
            ),
            total_perspectives=self._count(db, select(func.count(Perspective.id))),
            total_objectives=self._count(db, select(func.count(Objective.id))),
            total_key_results=self._count(db, select(func.count(KeyResult.id))),
            total_indicators=self._count(db, select(func.count(Indicator.id))),
            total_followups=self._count(db, select(func.count(IndicatorFollowupPeriod.id))),
            pending_followups=self._count(
                db,
                select(func.count(IndicatorFollowupPeriod.id)).where(
                    IndicatorFollowupPeriod.status == FollowupPeriodStatus.PENDING
                ),
            ),
            reported_followups=self._reported_followups(db),
            overdue_followups=self._count(
                db,
                select(func.count(IndicatorFollowupPeriod.id)).where(
                    IndicatorFollowupPeriod.due_date < today,
                    IndicatorFollowupPeriod.status == FollowupPeriodStatus.PENDING,
                ),
            ),
            average_compliance=self._average_compliance(db),
        )

    def get_perspectives(self, db: Session) -> list[PerspectiveDashboardResponse]:
        """
        Obtiene el cumplimiento por perspectiva.
        """
        perspectives = db.scalars(select(Perspective).order_by(Perspective.name)).all()
        response = []

        for perspective in perspectives:
            objective_ids = self._ids(db, select(Objective.id).where(Objective.perspective_id == perspective.id))
            key_result_ids = self._ids(db, select(KeyResult.id).where(KeyResult.objective_id.in_(objective_ids)))
            indicator_ids = self._ids(db, select(Indicator.id).where(Indicator.key_result_id.in_(key_result_ids)))
            average = self._average_compliance_for_indicators(db, indicator_ids)

            response.append(
                PerspectiveDashboardResponse(
                    perspective_id=perspective.id,
                    perspective_name=perspective.name,
                    total_objectives=len(objective_ids),
                    total_key_results=len(key_result_ids),
                    total_indicators=len(indicator_ids),
                    average_compliance=average,
                    general_status=self._status_from_average(average),
                )
            )

        return response

    def get_leaders(self, db: Session) -> list[LeaderDashboardResponse]:
        """
        Obtiene el cumplimiento por lider.
        """
        leaders = db.execute(select(User, Area.name).outerjoin(Area, User.area_id == Area.id).order_by(User.name)).all()
        response = []

        for user, area_name in leaders:
            indicator_ids = self._ids(db, select(Indicator.id).where(Indicator.assigned_user_id == user.id))
            response.append(
                LeaderDashboardResponse(
                    leader_id=user.id,
                    leader_name=user.name,
                    area_name=area_name,
                    total_assigned_indicators=len(indicator_ids),
                    pending_followups=self._pending_followups_for_indicators(db, indicator_ids),
                    reported_followups=self._reported_followups_for_indicators(db, indicator_ids),
                    average_compliance=self._average_compliance_for_indicators(db, indicator_ids),
                )
            )

        return response

    def get_indicators_at_risk(self, db: Session) -> list[IndicatorAtRiskResponse]:
        """
        Obtiene indicadores que necesitan revision.
        """
        today = date.today()
        indicators = db.execute(select(Indicator, User.name).join(User, Indicator.assigned_user_id == User.id)).all()
        response = []

        for indicator, leader_name in indicators:
            if not self._has_measurements(db, indicator.id):
                continue

            overdue = self._count(
                db,
                select(func.count(IndicatorFollowupPeriod.id)).where(
                    IndicatorFollowupPeriod.indicator_id == indicator.id,
                    IndicatorFollowupPeriod.due_date < today,
                    IndicatorFollowupPeriod.status == FollowupPeriodStatus.PENDING,
                ),
            )
            average = self._average_compliance_for_indicators(db, [indicator.id])
            below_target = self._indicator_below_target(db, indicator)
            if overdue or below_target:
                response.append(
                    IndicatorAtRiskResponse(
                        indicator_id=indicator.id,
                        indicator_name=indicator.name,
                        leader_name=leader_name,
                        overdue_followups=overdue,
                        below_target=below_target,
                        without_recent_reports=False,
                        average_compliance=average,
                    )
                )

        return response

    def _has_measurements(self, db: Session, indicator_id: int) -> bool:
        """
        Indica si el indicador ya tiene al menos una medicion registrada.
        """
        return bool(
            db.scalar(
                select(func.count(IndicatorResult.id)).where(
                    IndicatorResult.indicator_id == indicator_id,
                )
            )
        )

    def get_pending_followups(self, db: Session) -> list[PendingFollowupResponse]:
        """
        Obtiene seguimientos pendientes.
        """
        today = date.today()
        rows = db.execute(
            select(IndicatorFollowupPeriod, Indicator.id, Indicator.name, User.id, User.name)
            .join(Indicator, IndicatorFollowupPeriod.indicator_id == Indicator.id)
            .join(User, Indicator.assigned_user_id == User.id)
            .where(
                IndicatorFollowupPeriod.status == FollowupPeriodStatus.PENDING,
                Indicator.is_active.is_(True),
                IndicatorFollowupPeriod.period_start <= today,
            )
            .order_by(Indicator.id, IndicatorFollowupPeriod.period_start)
        ).all()

        response = []
        seen_indicators: set[int] = set()
        for followup, indicator_id, indicator_name, leader_id, leader_name in rows:
            if indicator_id in seen_indicators:
                continue
            seen_indicators.add(indicator_id)
            response.append(PendingFollowupResponse(
                followup_id=followup.id,
                indicator_id=indicator_id,
                indicator_name=indicator_name,
                leader_id=leader_id,
                leader_name=leader_name,
                period_name=followup.period_name,
                period_start=followup.period_start.isoformat(),
                period_end=followup.period_end.isoformat(),
                due_date=followup.due_date.isoformat(),
                days_overdue=max((today - followup.due_date).days, 0),
            ))
        return response

    def _average_compliance(self, db: Session) -> Decimal | None:
        """
        Calcula el promedio general de cumplimiento.
        """
        return db.scalar(select(func.avg(IndicatorResult.compliance_percentage)))

    def _average_compliance_for_indicators(self, db: Session, indicator_ids: list[int]) -> Decimal | None:
        """
        Calcula el promedio de cumplimiento por indicadores.
        """
        if not indicator_ids:
            return None

        return db.scalar(
            select(func.avg(IndicatorResult.compliance_percentage)).where(
                IndicatorResult.indicator_id.in_(indicator_ids),
                IndicatorResult.compliance_percentage.is_not(None),
            )
        )

    def _indicator_below_target(self, db: Session, indicator: Indicator) -> bool:
        """
        Revisa si el ultimo resultado esta bajo la meta.
        """
        latest_result = db.scalar(
            select(IndicatorResult)
            .where(IndicatorResult.indicator_id == indicator.id)
            .order_by(IndicatorResult.updated_at.desc())
            .limit(1)
        )

        if latest_result is None or latest_result.calculated_value is None or indicator.target_value is None:
            return False

        if indicator.target_direction == IndicatorTargetDirection.LESS_IS_BETTER:
            return latest_result.calculated_value > indicator.target_value

        return latest_result.calculated_value < indicator.target_value

    def _reported_followups(self, db: Session) -> int:
        """
        Cuenta seguimientos que ya tienen envio.
        """
        return self._count(db, select(func.count(func.distinct(FollowupSubmission.followup_period_id))))

    def _reported_followups_for_indicators(self, db: Session, indicator_ids: list[int]) -> int:
        """
        Cuenta seguimientos reportados por indicadores.
        """
        if not indicator_ids:
            return 0

        return self._count(
            db,
            select(func.count(func.distinct(FollowupSubmission.followup_period_id)))
            .join(IndicatorFollowupPeriod, FollowupSubmission.followup_period_id == IndicatorFollowupPeriod.id)
            .where(IndicatorFollowupPeriod.indicator_id.in_(indicator_ids)),
        )

    def _pending_followups_for_indicators(self, db: Session, indicator_ids: list[int]) -> int:
        """
        Cuenta seguimientos pendientes por indicadores.
        """
        if not indicator_ids:
            return 0

        return self._count(
            db,
            select(func.count(IndicatorFollowupPeriod.id)).where(
                IndicatorFollowupPeriod.indicator_id.in_(indicator_ids),
                IndicatorFollowupPeriod.status == FollowupPeriodStatus.PENDING,
            ),
        )

    def _status_from_average(self, average: Decimal | None) -> str:
        """
        Define el estado visual segun el promedio.
        """
        if average is None:
            return "SIN_DATOS"
        if average >= 90:
            return "ALTO"
        if average >= 70:
            return "MEDIO"
        return "BAJO"

    def _ids(self, db: Session, statement) -> list[int]:
        """
        Obtiene una lista de ids.
        """
        return list(db.scalars(statement).all())

    def _count(self, db: Session, statement) -> int:
        """
        Convierte un conteo de base de datos a entero.
        """
        return int(db.scalar(statement) or 0)


dashboard_service = DashboardService()
