"""
Servicio de objetivos.

Agrupa las operaciones basicas para objetivos.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import UserRole
from app.models.indicator import Indicator
from app.models.key_result import KeyResult
from app.models.objective import Objective
from app.models.user import User
from app.repositories.objective_repository import objective_repository
from app.schemas.objective import ObjectiveCreate, ObjectiveUpdate
from app.services.base_service import BaseService


class ObjectiveService(BaseService[Objective, ObjectiveCreate, ObjectiveUpdate]):
    """
    Maneja la logica basica de objetivos.
    """

    def __init__(self) -> None:
        super().__init__(objective_repository)

    def get_multi_visible_for_user(
        self,
        db: Session,
        current_user: User,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Objective]:
        """
        Lista objetivos visibles para el usuario autenticado.
        """
        statement = select(Objective).order_by(Objective.id).offset(skip).limit(limit)

        if current_user.role == UserRole.LEADER:
            statement = (
                select(Objective)
                .join(KeyResult, KeyResult.objective_id == Objective.id)
                .join(Indicator, Indicator.key_result_id == KeyResult.id)
                .where(Indicator.assigned_user_id == current_user.id)
                .distinct()
                .order_by(Objective.id)
                .offset(skip)
                .limit(limit)
            )

        return list(db.scalars(statement).all())

    def get_visible_for_user(self, db: Session, objective_id: int, current_user: User) -> Objective | None:
        """
        Busca un objetivo visible para el usuario autenticado.
        """
        statement = select(Objective).where(Objective.id == objective_id)

        if current_user.role == UserRole.LEADER:
            statement = (
                select(Objective)
                .join(KeyResult, KeyResult.objective_id == Objective.id)
                .join(Indicator, Indicator.key_result_id == KeyResult.id)
                .where(
                    Objective.id == objective_id,
                    Indicator.assigned_user_id == current_user.id,
                )
                .distinct()
            )

        return db.scalar(statement)


objective_service = ObjectiveService()
