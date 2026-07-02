"""
Servicio de acciones estrategicas.

Valida reglas simples antes de guardar acciones.
"""

from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.enums import StrategicActionOriginType, StrategicActionStatus
from app.models.strategic_action import StrategicAction
from app.repositories.strategic_action_repository import strategic_action_repository
from app.schemas.strategic_action import StrategicActionCreate, StrategicActionUpdate
from app.services.base_service import BaseService


class StrategicActionService(BaseService[StrategicAction, StrategicActionCreate, StrategicActionUpdate]):
    """
    Maneja la logica basica de acciones estrategicas.
    """

    def __init__(self) -> None:
        super().__init__(strategic_action_repository)

    def create(self, db: Session, obj_in: StrategicActionCreate) -> StrategicAction:
        """
        Crea una accion despues de validar su origen.
        """
        self._validate_action_data(obj_in)
        return strategic_action_repository.create(db, obj_in)

    def update(self, db: Session, db_obj: StrategicAction, obj_in: StrategicActionUpdate | dict) -> StrategicAction:
        """
        Actualiza una accion despues de validar sus datos.
        """
        update_data = obj_in if isinstance(obj_in, dict) else obj_in.model_dump(exclude_unset=True)
        merged_data = {
            "origin_type": db_obj.origin_type,
            "key_result_id": db_obj.key_result_id,
            "resource_gap_id": db_obj.resource_gap_id,
            "progress_percentage": db_obj.progress_percentage,
        }
        merged_data.update(update_data)
        self._validate_action_data_dict(merged_data)
        return strategic_action_repository.update(db, db_obj, update_data)

    def get_by_key_result(self, db: Session, key_result_id: int) -> list[StrategicAction]:
        """
        Busca acciones por key result.
        """
        return strategic_action_repository.get_by_key_result(db, key_result_id)

    def get_by_gap(self, db: Session, gap_id: int) -> list[StrategicAction]:
        """
        Busca acciones por brecha.
        """
        return strategic_action_repository.get_by_gap(db, gap_id)

    def get_by_responsible_user(self, db: Session, responsible_user_id: int) -> list[StrategicAction]:
        """
        Busca acciones por responsable.
        """
        return strategic_action_repository.get_by_responsible_user(db, responsible_user_id)

    def get_overdue_actions(self, db: Session) -> list[StrategicAction]:
        """
        Busca acciones vencidas.
        """
        return strategic_action_repository.get_overdue_actions(db)

    def get_by_status(self, db: Session, status: StrategicActionStatus) -> list[StrategicAction]:
        """
        Busca acciones por estado.
        """
        return strategic_action_repository.get_by_status(db, status)

    def _validate_action_data(self, obj_in: StrategicActionCreate) -> None:
        """
        Valida los datos recibidos desde el schema.
        """
        self._validate_action_data_dict(obj_in.model_dump())

    def _validate_action_data_dict(self, data: dict) -> None:
        """
        Valida origen y porcentaje de una accion.
        """
        key_result_id = data.get("key_result_id")
        resource_gap_id = data.get("resource_gap_id")
        origin_type = data.get("origin_type")
        progress_percentage = data.get("progress_percentage")

        if bool(key_result_id) == bool(resource_gap_id):
            raise ValueError("La accion debe tener un solo origen")

        if origin_type == StrategicActionOriginType.KEY_RESULT and key_result_id is None:
            raise ValueError("El origin_type KEY_RESULT requiere key_result_id")

        if origin_type == StrategicActionOriginType.GAP and resource_gap_id is None:
            raise ValueError("El origin_type GAP requiere resource_gap_id")

        if progress_percentage is not None:
            progress_value = Decimal(str(progress_percentage))
            if progress_value < 0 or progress_value > 100:
                raise ValueError("El porcentaje de avance debe estar entre 0 y 100")


strategic_action_service = StrategicActionService()
