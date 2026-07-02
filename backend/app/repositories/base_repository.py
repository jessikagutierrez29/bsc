"""
Repositorio base.

Contiene operaciones simples que se repiten en los repositories
del proyecto.
"""

from typing import Any, Generic, TypeVar

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

ModelType = TypeVar("ModelType")
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class BaseRepository(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """
    Maneja operaciones comunes de base de datos.
    """

    def __init__(self, model: type[ModelType]) -> None:
        """
        Guarda el modelo SQLAlchemy usado por el repository.
        """
        self.model = model

    def get(self, db: Session, id: int) -> ModelType | None:
        """
        Busca un registro por su id.
        """
        return db.get(self.model, id)

    def get_multi(self, db: Session, skip: int = 0, limit: int = 100) -> list[ModelType]:
        """
        Obtiene varios registros con paginacion simple.
        """
        statement = select(self.model).offset(skip).limit(limit)
        return list(db.scalars(statement).all())

    def create(self, db: Session, obj_in: CreateSchemaType) -> ModelType:
        """
        Crea un registro nuevo.
        """
        obj_data = obj_in.model_dump()
        db_obj = self.model(**obj_data)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(self, db: Session, db_obj: ModelType, obj_in: UpdateSchemaType | dict[str, Any]) -> ModelType:
        """
        Actualiza un registro existente.
        """
        update_data = obj_in if isinstance(obj_in, dict) else obj_in.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(db_obj, field, value)

        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def delete(self, db: Session, id: int) -> ModelType | None:
        """
        Elimina un registro por su id.
        """
        db_obj = self.get(db, id)
        if db_obj is None:
            return None

        db.delete(db_obj)
        db.commit()
        return db_obj
