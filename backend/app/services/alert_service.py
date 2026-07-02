"""
Servicio de alertas.

Genera y administra avisos importantes del sistema.
"""

from datetime import date, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.alert import Alert
from app.models.enums import (
    AuditAction,
    AlertSeverity,
    AlertStatus,
    AlertType,
    FollowupPeriodStatus,
    ResourceGapStatus,
    StrategicActionStatus,
)
from app.models.indicator import Indicator
from app.models.indicator_followup_period import IndicatorFollowupPeriod
from app.models.resource import Resource
from app.models.resource_gap import ResourceGap
from app.models.strategic_action import StrategicAction
from app.repositories.alert_repository import alert_repository
from app.schemas.alert import AlertCreate, AlertUpdate
from app.services.audit_log_service import audit_log_service
from app.services.base_service import BaseService


class AlertService(BaseService[Alert, AlertCreate, AlertUpdate]):
    """
    Maneja la logica basica de alertas.
    """

    def __init__(self) -> None:
        super().__init__(alert_repository)

    def create_alert(self, db: Session, obj_in: AlertCreate) -> Alert:
        """
        Crea una alerta si no existe una abierta igual.
        """
        self._validate_origin(obj_in)

        if alert_repository.exists_open_alert_for_origin(
            db,
            obj_in.alert_type,
            obj_in.indicator_id,
            obj_in.followup_period_id,
            obj_in.strategic_action_id,
            obj_in.resource_gap_id,
        ):
            existing_alerts = alert_repository.get_by_origin(
                db,
                obj_in.indicator_id,
                obj_in.followup_period_id,
                obj_in.strategic_action_id,
                obj_in.resource_gap_id,
            )
            for alert in existing_alerts:
                if alert.alert_type == obj_in.alert_type and alert.status == AlertStatus.OPEN:
                    return alert

        return alert_repository.create(db, obj_in)

    def create(self, db: Session, obj_in: AlertCreate) -> Alert:
        """
        Crea una alerta desde la API.
        """
        return self.create_alert(db, obj_in)

    def resolve_alert(self, db: Session, alert_id: int) -> Alert | None:
        """
        Marca una alerta como resuelta.
        """
        alert = alert_repository.get(db, alert_id)
        if alert is None:
            return None

        updated_alert = alert_repository.update(
            db,
            alert,
            {"status": AlertStatus.RESOLVED, "resolved_at": datetime.utcnow()},
        )
        audit_log_service.log_action(
            db,
            table_name="alerts",
            record_id=updated_alert.id,
            action=AuditAction.ALERT_RESOLVED,
            old_values={"status": AlertStatus.OPEN},
            new_values={"status": updated_alert.status, "resolved_at": updated_alert.resolved_at},
            description="Se resolvio una alerta.",
        )
        return updated_alert

    def dismiss_alert(self, db: Session, alert_id: int) -> Alert | None:
        """
        Descarta una alerta.
        """
        alert = alert_repository.get(db, alert_id)
        if alert is None:
            return None

        return alert_repository.update(
            db,
            alert,
            {"status": AlertStatus.DISMISSED, "resolved_at": datetime.utcnow()},
        )

    def get_open_alerts(self, db: Session) -> list[Alert]:
        """
        Busca alertas abiertas.
        """
        return alert_repository.get_open_alerts(db)

    def get_by_assigned_user(self, db: Session, assigned_user_id: int) -> list[Alert]:
        """
        Busca alertas por usuario asignado.
        """
        return alert_repository.get_by_assigned_user(db, assigned_user_id)

    def generate_followup_overdue_alerts(self, db: Session) -> list[Alert]:
        """
        Genera alertas para seguimientos vencidos.
        """
        today = date.today()
        rows = db.execute(
            select(IndicatorFollowupPeriod, Indicator)
            .join(Indicator, IndicatorFollowupPeriod.indicator_id == Indicator.id)
            .where(
                IndicatorFollowupPeriod.due_date < today,
                IndicatorFollowupPeriod.status == FollowupPeriodStatus.PENDING,
            )
        ).all()

        alerts = []
        for followup, indicator in rows:
            alerts.append(
                self.create_alert(
                    db,
                    AlertCreate(
                        alert_type=AlertType.FOLLOWUP_OVERDUE,
                        title="Seguimiento vencido",
                        message=f"El seguimiento {followup.period_name} del indicador {indicator.name} esta vencido.",
                        severity=AlertSeverity.HIGH,
                        indicator_id=indicator.id,
                        followup_period_id=followup.id,
                        assigned_user_id=indicator.assigned_user_id,
                    ),
                )
            )

        return alerts

    def generate_action_overdue_alerts(self, db: Session) -> list[Alert]:
        """
        Genera alertas para acciones vencidas.
        """
        today = date.today()
        actions = db.scalars(
            select(StrategicAction).where(
                StrategicAction.due_date < today,
                StrategicAction.status.not_in([StrategicActionStatus.COMPLETED, StrategicActionStatus.CANCELLED]),
            )
        ).all()

        alerts = []
        for action in actions:
            alerts.append(
                self.create_alert(
                    db,
                    AlertCreate(
                        alert_type=AlertType.STRATEGIC_ACTION_OVERDUE,
                        title="Accion estrategica vencida",
                        message=f"La accion {action.title} esta vencida.",
                        severity=AlertSeverity.HIGH,
                        strategic_action_id=action.id,
                        assigned_user_id=action.responsible_user_id,
                    ),
                )
            )

        return alerts

    def generate_gap_without_action_alerts(self, db: Session) -> list[Alert]:
        """
        Genera alertas para brechas sin accion.
        """
        rows = db.execute(
            select(ResourceGap, Resource)
            .join(Resource, ResourceGap.resource_id == Resource.id)
            .outerjoin(StrategicAction, StrategicAction.resource_gap_id == ResourceGap.id)
            .where(
                StrategicAction.id.is_(None),
                ResourceGap.status.not_in([ResourceGapStatus.RESOLVED, ResourceGapStatus.CLOSED]),
            )
        ).all()

        alerts = []
        for gap, resource in rows:
            alerts.append(
                self.create_alert(
                    db,
                    AlertCreate(
                        alert_type=AlertType.GAP_WITHOUT_ACTION,
                        title="Brecha sin gestionar",
                        message=f"La brecha {gap.title} no tiene una accion estrategica asociada.",
                        severity=AlertSeverity.MEDIUM,
                        resource_gap_id=gap.id,
                        assigned_user_id=resource.responsible_user_id,
                    ),
                )
            )

        return alerts

    def generate_alerts(self, db: Session) -> list[Alert]:
        """
        Ejecuta la generacion basica de alertas.
        """
        alerts = []
        alerts.extend(self.generate_followup_overdue_alerts(db))
        alerts.extend(self.generate_action_overdue_alerts(db))
        alerts.extend(self.generate_gap_without_action_alerts(db))
        return alerts

    def _validate_origin(self, obj_in: AlertCreate) -> None:
        """
        Valida que la alerta tenga al menos un origen.
        """
        if not any(
            [
                obj_in.indicator_id,
                obj_in.followup_period_id,
                obj_in.strategic_action_id,
                obj_in.resource_gap_id,
            ]
        ):
            raise ValueError("La alerta debe tener al menos un origen")


alert_service = AlertService()
