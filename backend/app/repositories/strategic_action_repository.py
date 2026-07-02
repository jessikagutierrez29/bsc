"""
Repository de acciones estrategicas.

Centraliza las consultas de acciones en la base de datos.
"""

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import StrategicActionStatus
from app.models.strategic_action import StrategicAction
from app.repositories.base_repository import BaseRepository
from app.schemas.strategic_action import StrategicActionCreate, StrategicActionUpdate


class StrategicActionRepository(BaseRepository[StrategicAction, StrategicActionCreate, StrategicActionUpdate]):
    """
    Maneja el acceso a datos de acciones estrategicas.
    """

    def __init__(self) -> None:
        super().__init__(StrategicAction)

    def get_by_key_result(self, db: Session, key_result_id: int) -> list[StrategicAction]:
        """
        Busca acciones por key result.
        """
        statement = select(StrategicAction).where(StrategicAction.key_result_id == key_result_id)
        return list(db.scalars(statement).all())

    def get_by_gap(self, db: Session, gap_id: int) -> list[StrategicAction]:
        """
        Busca acciones por brecha.
        """
        statement = select(StrategicAction).where(StrategicAction.resource_gap_id == gap_id)
        return list(db.scalars(statement).all())

    def get_by_responsible_user(self, db: Session, responsible_user_id: int) -> list[StrategicAction]:
        """
        Busca acciones por usuario responsable.
        """
        statement = select(StrategicAction).where(StrategicAction.responsible_user_id == responsible_user_id)
        return list(db.scalars(statement).all())

    def get_overdue_actions(self, db: Session) -> list[StrategicAction]:
        """
        Busca acciones vencidas que no estan terminadas.
        """
        statement = select(StrategicAction).where(
            StrategicAction.due_date < date.today(),
            StrategicAction.status.not_in([StrategicActionStatus.COMPLETED, StrategicActionStatus.CANCELLED]),
        )
        return list(db.scalars(statement).all())

    def get_by_status(self, db: Session, status: StrategicActionStatus) -> list[StrategicAction]:
        """
        Busca acciones por estado.
        """
        statement = select(StrategicAction).where(StrategicAction.status == status)
        return list(db.scalars(statement).all())


strategic_action_repository = StrategicActionRepository()
