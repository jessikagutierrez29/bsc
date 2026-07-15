"""
Servicio del dashboard.

Aqui se calculan los datos resumidos para la vista de gerencia.
"""

from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.area import Area
from app.models.enums import FollowupPeriodStatus, IndicatorTargetDirection, StrategicPeriodStatus, UserRole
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
    TopPerformerDashboardResponse,
)


class DashboardService:
    """
    Consulta informacion resumida del BSC.
    """

    def get_summary(self, db: Session, current_user: User | None = None) -> DashboardSummaryResponse:
        """
        Obtiene el resumen general del BSC.
        """
        today = date.today()
        indicator_ids = self._visible_indicator_ids(db, current_user)
        followup_ids = self._visible_followup_ids(db, indicator_ids)
        key_result_ids = self._visible_key_result_ids(db, indicator_ids)
        objective_ids = self._visible_objective_ids(db, key_result_ids)
        perspective_ids = self._visible_perspective_ids(db, objective_ids)
        strategic_period_ids = self._visible_strategic_period_ids(db, perspective_ids)
        active_periods_statement = select(func.count(StrategicPeriod.id)).where(StrategicPeriod.status == StrategicPeriodStatus.ACTIVE)
        if current_user and current_user.role == UserRole.LEADER:
            active_periods_statement = active_periods_statement.where(
                StrategicPeriod.id.in_(strategic_period_ids) if strategic_period_ids else False
            )

        return DashboardSummaryResponse(
            active_strategic_periods=self._count(db, active_periods_statement),
            total_perspectives=len(perspective_ids) if current_user and current_user.role == UserRole.LEADER else self._count(db, select(func.count(Perspective.id))),
            total_objectives=len(objective_ids) if current_user and current_user.role == UserRole.LEADER else self._count(db, select(func.count(Objective.id))),
            total_key_results=len(key_result_ids) if current_user and current_user.role == UserRole.LEADER else self._count(db, select(func.count(KeyResult.id))),
            total_indicators=len(indicator_ids) if current_user and current_user.role == UserRole.LEADER else self._count(db, select(func.count(Indicator.id))),
            total_followups=len(followup_ids) if current_user and current_user.role == UserRole.LEADER else self._count(db, select(func.count(IndicatorFollowupPeriod.id))),
            pending_followups=self._count(
                db,
                self._followups_count_statement(
                    indicator_ids=indicator_ids,
                    extra_filters=[IndicatorFollowupPeriod.status == FollowupPeriodStatus.PENDING],
                ),
            ),
            overdue_followups=self._count(
                db,
                self._followups_count_statement(
                    indicator_ids=indicator_ids,
                    extra_filters=[
                        IndicatorFollowupPeriod.due_date < today,
                        IndicatorFollowupPeriod.status == FollowupPeriodStatus.PENDING,
                    ],
                ),
            ),
            average_compliance=self._average_compliance_for_indicators(db, indicator_ids) if current_user and current_user.role == UserRole.LEADER else self._average_compliance(db),
            reported_followups=self._reported_followups_for_indicators(db, indicator_ids) if current_user and current_user.role == UserRole.LEADER else self._reported_followups(db),
            overachieved_results=self._count(
                db,
                self._results_count_statement(
                    indicator_ids=indicator_ids,
                    extra_filters=[IndicatorResult.is_overachieved.is_(True)],
                ),
            ),
            overachieved_percentage=self._overachieved_percentage_for_indicators(db, indicator_ids) if current_user and current_user.role == UserRole.LEADER else self._overachieved_percentage(db),
        )

    def get_perspectives(self, db: Session, current_user: User | None = None) -> list[PerspectiveDashboardResponse]:
        """
        Obtiene el cumplimiento por perspectiva.
        """
        visible_indicator_ids = set(self._visible_indicator_ids(db, current_user))
        visible_key_result_ids = set(self._visible_key_result_ids(db, list(visible_indicator_ids)))
        visible_objective_ids = set(self._visible_objective_ids(db, list(visible_key_result_ids)))
        perspectives_statement = select(Perspective).order_by(Perspective.name)
        if current_user and current_user.role == UserRole.LEADER:
            perspectives_statement = (
                select(Perspective)
                .join(Objective, Objective.perspective_id == Perspective.id)
                .where(Objective.id.in_(visible_objective_ids) if visible_objective_ids else False)
                .distinct()
                .order_by(Perspective.name)
            )

        perspectives = db.scalars(perspectives_statement).all()
        response = []

        for perspective in perspectives:
            objective_ids = self._ids(db, select(Objective.id).where(Objective.perspective_id == perspective.id))
            key_result_ids = self._ids(db, select(KeyResult.id).where(KeyResult.objective_id.in_(objective_ids)))
            indicator_ids = self._ids(db, select(Indicator.id).where(Indicator.key_result_id.in_(key_result_ids)))
            if current_user and current_user.role == UserRole.LEADER:
                objective_ids = [objective_id for objective_id in objective_ids if objective_id in visible_objective_ids]
                key_result_ids = [key_result_id for key_result_id in key_result_ids if key_result_id in visible_key_result_ids]
                indicator_ids = [indicator_id for indicator_id in indicator_ids if indicator_id in visible_indicator_ids]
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

    def get_leaders(self, db: Session, current_user: User | None = None) -> list[LeaderDashboardResponse]:
        """
        Obtiene el cumplimiento por lider.
        """
        leaders_statement = select(User, Area.name).outerjoin(Area, User.area_id == Area.id).order_by(User.name)
        if current_user and current_user.role == UserRole.LEADER:
            leaders_statement = leaders_statement.where(User.id == current_user.id)
        leaders = db.execute(leaders_statement).all()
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
                    overachieved_results=self._overachieved_results_for_indicators(db, indicator_ids),
                    overachieved_percentage=self._overachieved_percentage_for_indicators(db, indicator_ids),
                )
            )

        return response

    def get_indicators_at_risk(self, db: Session, current_user: User | None = None) -> list[IndicatorAtRiskResponse]:
        """
        Obtiene indicadores que necesitan revision.
        """
        today = date.today()
        indicators_statement = select(Indicator, User.name).join(User, Indicator.assigned_user_id == User.id)
        if current_user and current_user.role == UserRole.LEADER:
            indicators_statement = indicators_statement.where(Indicator.assigned_user_id == current_user.id)
        indicators = db.execute(indicators_statement).all()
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

    def get_pending_followups(self, db: Session, current_user: User | None = None) -> list[PendingFollowupResponse]:
        """
        Obtiene seguimientos pendientes.
        """
        today = date.today()
        statement = (
            select(IndicatorFollowupPeriod, Indicator.id, Indicator.name, User.id, User.name)
            .join(Indicator, IndicatorFollowupPeriod.indicator_id == Indicator.id)
            .join(User, Indicator.assigned_user_id == User.id)
            .where(
                IndicatorFollowupPeriod.status == FollowupPeriodStatus.PENDING,
                Indicator.is_active.is_(True),
                IndicatorFollowupPeriod.period_start <= today,
            )
            .order_by(Indicator.id, IndicatorFollowupPeriod.period_start)
        )

        if current_user and current_user.role == UserRole.LEADER:
            statement = statement.where(Indicator.assigned_user_id == current_user.id)

        rows = db.execute(statement).all()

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
                period_target_value=followup.target_value,
            ))
        return response

    def get_top_performers(
        self,
        db: Session,
        limit: int = 3,
        current_user: User | None = None,
    ) -> list[TopPerformerDashboardResponse]:
        """
        Obtiene los mejores indicadores segun su ultimo resultado registrado.
        """
        statement = (
            select(
                IndicatorResult,
                Indicator,
                KeyResult,
                Objective,
                User,
                Area,
                IndicatorFollowupPeriod,
            )
            .join(Indicator, IndicatorResult.indicator_id == Indicator.id)
            .join(KeyResult, Indicator.key_result_id == KeyResult.id)
            .join(Objective, KeyResult.objective_id == Objective.id)
            .join(User, Indicator.assigned_user_id == User.id)
            .outerjoin(Area, User.area_id == Area.id)
            .join(IndicatorFollowupPeriod, IndicatorResult.followup_period_id == IndicatorFollowupPeriod.id)
            .order_by(
                IndicatorResult.compliance_percentage.desc().nullslast(),
                IndicatorResult.updated_at.desc().nullslast(),
                IndicatorResult.id.desc(),
            )
        )

        if current_user and current_user.role == UserRole.LEADER:
            statement = statement.where(Indicator.assigned_user_id == current_user.id)

        latest_results = db.execute(statement).all()

        seen_indicator_ids: set[int] = set()
        response: list[TopPerformerDashboardResponse] = []
        for result, indicator, key_result, objective, leader, area, followup in latest_results:
            if indicator.id in seen_indicator_ids:
                continue
            seen_indicator_ids.add(indicator.id)
            response.append(
                TopPerformerDashboardResponse(
                    indicator_id=indicator.id,
                    indicator_name=indicator.name,
                    key_result_id=key_result.id,
                    key_result_name=key_result.title,
                    objective_id=objective.id,
                    objective_name=objective.title,
                    area_name=area.name if area else None,
                    leader_id=leader.id,
                    leader_name=leader.name,
                    period_name=followup.period_name,
                    compliance=result.compliance_percentage,
                    result=result.calculated_value,
                    target_value_used=result.target_value_used,
                    is_overachieved=result.is_overachieved,
                )
            )
            if len(response) >= limit:
                break

        return response

    def _average_compliance(self, db: Session) -> Decimal | None:
        """
        Calcula el promedio general de cumplimiento.
        """
        return db.scalar(select(func.avg(IndicatorResult.compliance_percentage)))

    def _visible_indicator_ids(self, db: Session, current_user: User | None) -> list[int]:
        statement = select(Indicator.id)
        if current_user and current_user.role == UserRole.LEADER:
            statement = statement.where(Indicator.assigned_user_id == current_user.id)
        return self._ids(db, statement)

    def _visible_followup_ids(self, db: Session, indicator_ids: list[int]) -> list[int]:
        if not indicator_ids:
            return []
        return self._ids(
            db,
            select(IndicatorFollowupPeriod.id).where(IndicatorFollowupPeriod.indicator_id.in_(indicator_ids)),
        )

    def _visible_key_result_ids(self, db: Session, indicator_ids: list[int]) -> list[int]:
        if not indicator_ids:
            return []
        return self._ids(db, select(Indicator.key_result_id).where(Indicator.id.in_(indicator_ids)).distinct())

    def _visible_objective_ids(self, db: Session, key_result_ids: list[int]) -> list[int]:
        if not key_result_ids:
            return []
        return self._ids(db, select(KeyResult.objective_id).where(KeyResult.id.in_(key_result_ids)).distinct())

    def _visible_perspective_ids(self, db: Session, objective_ids: list[int]) -> list[int]:
        if not objective_ids:
            return []
        return self._ids(db, select(Objective.perspective_id).where(Objective.id.in_(objective_ids)).distinct())

    def _visible_strategic_period_ids(self, db: Session, perspective_ids: list[int]) -> list[int]:
        if not perspective_ids:
            return []
        return self._ids(
            db,
            select(Perspective.strategic_period_id).where(Perspective.id.in_(perspective_ids)).distinct(),
        )

    def _followups_count_statement(self, indicator_ids: list[int], extra_filters: list) -> object:
        statement = select(func.count(IndicatorFollowupPeriod.id))
        filters = list(extra_filters)
        if indicator_ids:
            filters.append(IndicatorFollowupPeriod.indicator_id.in_(indicator_ids))
        elif indicator_ids == []:
            filters.append(False)
        return statement.where(*filters)

    def _results_count_statement(self, indicator_ids: list[int], extra_filters: list) -> object:
        statement = select(func.count(IndicatorResult.id))
        filters = list(extra_filters)
        if indicator_ids:
            filters.append(IndicatorResult.indicator_id.in_(indicator_ids))
        elif indicator_ids == []:
            filters.append(False)
        return statement.where(*filters)

    def _overachieved_percentage(self, db: Session) -> Decimal | None:
        total_results = self._count(db, select(func.count(IndicatorResult.id)))
        if total_results == 0:
            return None
        overachieved_results = self._count(
            db,
            select(func.count(IndicatorResult.id)).where(IndicatorResult.is_overachieved.is_(True)),
        )
        return (Decimal(overachieved_results) / Decimal(total_results)) * Decimal("100")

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

    def _overachieved_results_for_indicators(self, db: Session, indicator_ids: list[int]) -> int:
        if not indicator_ids:
            return 0

        return self._count(
            db,
            select(func.count(IndicatorResult.id)).where(
                IndicatorResult.indicator_id.in_(indicator_ids),
                IndicatorResult.is_overachieved.is_(True),
            ),
        )

    def _overachieved_percentage_for_indicators(self, db: Session, indicator_ids: list[int]) -> Decimal | None:
        if not indicator_ids:
            return None

        total_results = self._count(
            db,
            select(func.count(IndicatorResult.id)).where(IndicatorResult.indicator_id.in_(indicator_ids)),
        )
        if total_results == 0:
            return None

        overachieved_results = self._overachieved_results_for_indicators(db, indicator_ids)
        return (Decimal(overachieved_results) / Decimal(total_results)) * Decimal("100")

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

        if indicator.target_direction == IndicatorTargetDirection.EQUAL_TO_TARGET:
            return latest_result.calculated_value != indicator.target_value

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
