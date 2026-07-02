"""
Repository de usuarios.

Centraliza las consultas basicas de usuarios.
"""

from app.models.user import User
from app.repositories.base_repository import BaseRepository
from app.schemas.user import UserCreate, UserUpdate
from sqlalchemy import select
from sqlalchemy.orm import Session


class UserRepository(BaseRepository[User, UserCreate, UserUpdate]):
    """
    Maneja el acceso a datos de usuarios.
    """

    def __init__(self) -> None:
        super().__init__(User)

    def get_by_email(self, db: Session, email: str) -> User | None:
        """
        Busca un usuario por correo.
        """
        statement = select(User).where(User.email == email)
        return db.scalar(statement)


user_repository = UserRepository()
