"""
Servicio de actualizaciones de acciones.

Agrupa las operaciones basicas para registrar avances.
"""

from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.strategic_action_update import StrategicActionUpdate
from app.repositories.strategic_action_update_repository import strategic_action_update_repository
from app.schemas.strategic_action_update import StrategicActionUpdateCreate
from app.services.base_service import BaseService


class StrategicActionUpdateService(
    BaseService[StrategicActionUpdate, StrategicActionUpdateCreate, StrategicActionUpdateCreate]
):
    """
    Maneja la logica basica de actualizaciones de acciones.
    """

    def __init__(self) -> None:
        super().__init__(strategic_action_update_repository)

    def create(self, db: Session, obj_in: StrategicActionUpdateCreate) -> StrategicActionUpdate:
        """
        Crea una actualizacion despues de validar el avance.
        """
        self._validate_progress(obj_in.progress_percentage)
        return strategic_action_update_repository.create(db, obj_in)

    def get_by_action(self, db: Session, action_id: int) -> list[StrategicActionUpdate]:
        """
        Busca actualizaciones por accion.
        """
        return strategic_action_update_repository.get_by_action(db, action_id)

    def _validate_progress(self, progress_percentage: Decimal) -> None:
        """
        Valida que el avance este entre 0 y 100.
        """
        if progress_percentage < 0 or progress_percentage > 100:
            raise ValueError("El porcentaje de avance debe estar entre 0 y 100")


strategic_action_update_service = StrategicActionUpdateService()
