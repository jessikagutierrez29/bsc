"""
Servicio de usuarios.

Agrupa las operaciones basicas para usuarios.
"""

from app.models.user import User
from app.core.security import hash_password
from app.repositories.user_repository import user_repository
from app.schemas.user import UserCreate, UserUpdate
from app.services.base_service import BaseService
from sqlalchemy.orm import Session


class UserService(BaseService[User, UserCreate, UserUpdate]):
    """
    Maneja la logica basica de usuarios.
    """

    def __init__(self) -> None:
        super().__init__(user_repository)

    def create(self, db: Session, obj_in: UserCreate) -> User:
        """
        Crea un usuario guardando la contrasena como hash.
        """
        data = obj_in.model_dump()
        data["password"] = hash_password(data["password"])
        db_obj = User(**data)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(self, db: Session, db_obj: User, obj_in: UserUpdate | dict) -> User:
        """
        Actualiza un usuario y cifra la contrasena si cambia.
        """
        update_data = obj_in if isinstance(obj_in, dict) else obj_in.model_dump(exclude_unset=True)
        if update_data.get("password"):
            update_data["password"] = hash_password(update_data["password"])
        return user_repository.update(db, db_obj, update_data)


user_service = UserService()
