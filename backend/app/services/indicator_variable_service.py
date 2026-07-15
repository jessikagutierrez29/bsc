"""
Servicio de variables de indicadores.

Agrupa las operaciones basicas para variables de indicadores.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import UserRole
from app.models.indicator import Indicator
from app.models.indicator_variable import IndicatorVariable
from app.models.user import User
from app.repositories.indicator_variable_repository import indicator_variable_repository
from app.schemas.indicator_variable import IndicatorVariableCreate, IndicatorVariableUpdate
from app.services.base_service import BaseService


class IndicatorVariableService(BaseService[IndicatorVariable, IndicatorVariableCreate, IndicatorVariableUpdate]):
    """
    Maneja la logica basica de variables de indicadores.
    """

    def __init__(self) -> None:
        super().__init__(indicator_variable_repository)

    def get_multi_visible_for_user(
        self,
        db: Session,
        current_user: User,
        skip: int = 0,
        limit: int = 100,
    ) -> list[IndicatorVariable]:
        """
        Lista variables visibles para el usuario autenticado.
        """
        statement = select(IndicatorVariable).order_by(IndicatorVariable.id).offset(skip).limit(limit)

        if current_user.role == UserRole.LEADER:
            statement = (
                select(IndicatorVariable)
                .join(Indicator, Indicator.id == IndicatorVariable.indicator_id)
                .where(Indicator.assigned_user_id == current_user.id)
                .order_by(IndicatorVariable.id)
                .offset(skip)
                .limit(limit)
            )

        return list(db.scalars(statement).all())

    def get_visible_for_user(
        self,
        db: Session,
        indicator_variable_id: int,
        current_user: User,
    ) -> IndicatorVariable | None:
        """
        Busca una variable visible para el usuario autenticado.
        """
        statement = select(IndicatorVariable).where(IndicatorVariable.id == indicator_variable_id)

        if current_user.role == UserRole.LEADER:
            statement = (
                select(IndicatorVariable)
                .join(Indicator, Indicator.id == IndicatorVariable.indicator_id)
                .where(
                    IndicatorVariable.id == indicator_variable_id,
                    Indicator.assigned_user_id == current_user.id,
                )
            )

        return db.scalar(statement)


indicator_variable_service = IndicatorVariableService()
