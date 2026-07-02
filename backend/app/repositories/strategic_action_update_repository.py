"""
Repository de actualizaciones de acciones.

Centraliza las consultas de avances de acciones.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.strategic_action_update import StrategicActionUpdate
from app.repositories.base_repository import BaseRepository
from app.schemas.strategic_action_update import StrategicActionUpdateCreate


class StrategicActionUpdateRepository(
    BaseRepository[StrategicActionUpdate, StrategicActionUpdateCreate, StrategicActionUpdateCreate]
):
    """
    Maneja el acceso a datos de actualizaciones de acciones.
    """

    def __init__(self) -> None:
        super().__init__(StrategicActionUpdate)

    def get_by_action(self, db: Session, action_id: int) -> list[StrategicActionUpdate]:
        """
        Busca actualizaciones por accion.
        """
        statement = select(StrategicActionUpdate).where(StrategicActionUpdate.strategic_action_id == action_id)
        return list(db.scalars(statement).all())


strategic_action_update_repository = StrategicActionUpdateRepository()
