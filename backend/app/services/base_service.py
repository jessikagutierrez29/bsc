"""
Servicio base.

Contiene metodos simples que usan los repositories.
"""

from typing import Any, Generic, TypeVar

from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.repositories.base_repository import BaseRepository

ModelType = TypeVar("ModelType")
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class BaseService(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """
    Maneja operaciones basicas de aplicacion.
    """

    def __init__(self, repository: BaseRepository[ModelType, CreateSchemaType, UpdateSchemaType]) -> None:
        """
        Guarda el repository que usa el servicio.
        """
        self.repository = repository

    def get(self, db: Session, id: int) -> ModelType | None:
        """
        Busca un registro por su id.
        """
        return self.repository.get(db, id)

    def get_multi(self, db: Session, skip: int = 0, limit: int = 100) -> list[ModelType]:
        """
        Obtiene varios registros con paginacion simple.
        """
        return self.repository.get_multi(db, skip=skip, limit=limit)

    def create(self, db: Session, obj_in: CreateSchemaType) -> ModelType:
        """
        Crea un registro nuevo.
        """
        return self.repository.create(db, obj_in)

    def update(self, db: Session, db_obj: ModelType, obj_in: UpdateSchemaType | dict[str, Any]) -> ModelType:
        """
        Actualiza un registro existente.
        """
        return self.repository.update(db, db_obj, obj_in)

    def delete(self, db: Session, id: int) -> ModelType | None:
        """
        Elimina un registro por su id.
        """
        return self.repository.delete(db, id)
