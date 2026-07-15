"""
Servicio de key results.

Agrupa las operaciones basicas para key results.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import UserRole
from app.models.indicator import Indicator
from app.models.key_result import KeyResult
from app.models.user import User
from app.repositories.key_result_repository import key_result_repository
from app.schemas.key_result import KeyResultCreate, KeyResultUpdate
from app.services.base_service import BaseService


class KeyResultService(BaseService[KeyResult, KeyResultCreate, KeyResultUpdate]):
    """
    Maneja la logica basica de key results.
    """

    def __init__(self) -> None:
        super().__init__(key_result_repository)

    def get_multi_visible_for_user(
        self,
        db: Session,
        current_user: User,
        skip: int = 0,
        limit: int = 100,
    ) -> list[KeyResult]:
        """
        Lista KR visibles para el usuario autenticado.
        """
        statement = select(KeyResult).order_by(KeyResult.id).offset(skip).limit(limit)

        if current_user.role == UserRole.LEADER:
            statement = (
                select(KeyResult)
                .join(Indicator, Indicator.key_result_id == KeyResult.id)
                .where(Indicator.assigned_user_id == current_user.id)
                .distinct()
                .order_by(KeyResult.id)
                .offset(skip)
                .limit(limit)
            )

        return list(db.scalars(statement).all())

    def get_visible_for_user(self, db: Session, key_result_id: int, current_user: User) -> KeyResult | None:
        """
        Busca un KR visible para el usuario autenticado.
        """
        statement = select(KeyResult).where(KeyResult.id == key_result_id)

        if current_user.role == UserRole.LEADER:
            statement = (
                select(KeyResult)
                .join(Indicator, Indicator.key_result_id == KeyResult.id)
                .where(
                    KeyResult.id == key_result_id,
                    Indicator.assigned_user_id == current_user.id,
                )
                .distinct()
            )

        return db.scalar(statement)


key_result_service = KeyResultService()
