"""
Repository de alertas.

Centraliza las consultas de alertas en la base de datos.
"""

from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from app.models.alert import Alert
from app.models.enums import AlertSeverity, AlertStatus, AlertType
from app.repositories.base_repository import BaseRepository
from app.schemas.alert import AlertCreate, AlertUpdate


class AlertRepository(BaseRepository[Alert, AlertCreate, AlertUpdate]):
    """
    Maneja el acceso a datos de alertas.
    """

    def __init__(self) -> None:
        super().__init__(Alert)

    def create(self, db: Session, obj_in: AlertCreate) -> Alert:
        """
        Crea una alerta sin guardar campos vacios.
        """
        db_obj = Alert(**obj_in.model_dump(exclude_none=True))
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get_open_alerts(self, db: Session) -> list[Alert]:
        """
        Busca alertas abiertas.
        """
        statement = select(Alert).where(Alert.status == AlertStatus.OPEN)
        return list(db.scalars(statement).all())

    def get_by_type(self, db: Session, alert_type: AlertType) -> list[Alert]:
        """
        Busca alertas por tipo.
        """
        statement = select(Alert).where(Alert.alert_type == alert_type)
        return list(db.scalars(statement).all())

    def get_by_severity(self, db: Session, severity: AlertSeverity) -> list[Alert]:
        """
        Busca alertas por severidad.
        """
        statement = select(Alert).where(Alert.severity == severity)
        return list(db.scalars(statement).all())

    def get_by_assigned_user(self, db: Session, assigned_user_id: int) -> list[Alert]:
        """
        Busca alertas por usuario asignado.
        """
        statement = select(Alert).where(Alert.assigned_user_id == assigned_user_id)
        return list(db.scalars(statement).all())

    def get_by_origin(
        self,
        db: Session,
        indicator_id: int | None = None,
        followup_period_id: int | None = None,
        strategic_action_id: int | None = None,
        resource_gap_id: int | None = None,
    ) -> list[Alert]:
        """
        Busca alertas por alguno de sus origenes.
        """
        filters = self._origin_filters(indicator_id, followup_period_id, strategic_action_id, resource_gap_id)
        if not filters:
            return []

        statement = select(Alert).where(and_(*filters))
        return list(db.scalars(statement).all())

    def exists_open_alert_for_origin(
        self,
        db: Session,
        alert_type: AlertType,
        indicator_id: int | None = None,
        followup_period_id: int | None = None,
        strategic_action_id: int | None = None,
        resource_gap_id: int | None = None,
    ) -> bool:
        """
        Revisa si ya existe una alerta abierta para el mismo origen.
        """
        filters = self._origin_filters(indicator_id, followup_period_id, strategic_action_id, resource_gap_id)
        if not filters:
            return False

        statement = select(Alert.id).where(Alert.alert_type == alert_type, Alert.status == AlertStatus.OPEN, *filters)
        return db.scalar(statement) is not None

    def _origin_filters(
        self,
        indicator_id: int | None,
        followup_period_id: int | None,
        strategic_action_id: int | None,
        resource_gap_id: int | None,
    ) -> list:
        """
        Arma filtros usando los origenes recibidos.
        """
        filters = []
        if indicator_id is not None:
            filters.append(Alert.indicator_id == indicator_id)
        if followup_period_id is not None:
            filters.append(Alert.followup_period_id == followup_period_id)
        if strategic_action_id is not None:
            filters.append(Alert.strategic_action_id == strategic_action_id)
        if resource_gap_id is not None:
            filters.append(Alert.resource_gap_id == resource_gap_id)
        return filters


alert_repository = AlertRepository()
