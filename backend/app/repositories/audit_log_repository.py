"""
Repository de auditoria.

Centraliza las consultas de registros de auditoria.
"""

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from app.models.enums import AuditAction


class AuditLogRepository:
    """
    Maneja el acceso a datos de auditoria.
    """

    def get(self, db: Session, id: int) -> AuditLog | None:
        """
        Busca un registro de auditoria por id.
        """
        return db.get(AuditLog, id)

    def get_multi(self, db: Session, skip: int = 0, limit: int = 100) -> list[AuditLog]:
        """
        Obtiene varios registros de auditoria.
        """
        statement = select(AuditLog).order_by(AuditLog.created_at.desc()).offset(skip).limit(limit)
        return list(db.scalars(statement).all())

    def create(self, db: Session, data: dict[str, Any], commit: bool = True) -> AuditLog:
        """
        Crea un registro de auditoria.
        """
        db_obj = AuditLog(**data)
        db.add(db_obj)
        if commit:
            db.commit()
            db.refresh(db_obj)
        else:
            db.flush()
        return db_obj

    def get_by_table(self, db: Session, table_name: str) -> list[AuditLog]:
        """
        Busca registros por tabla.
        """
        statement = select(AuditLog).where(AuditLog.table_name == table_name).order_by(AuditLog.created_at.desc())
        return list(db.scalars(statement).all())

    def get_by_record(self, db: Session, table_name: str, record_id: int) -> list[AuditLog]:
        """
        Busca registros por tabla y registro.
        """
        statement = (
            select(AuditLog)
            .where(AuditLog.table_name == table_name, AuditLog.record_id == record_id)
            .order_by(AuditLog.created_at.desc())
        )
        return list(db.scalars(statement).all())

    def get_by_user(self, db: Session, user_id: int) -> list[AuditLog]:
        """
        Busca registros por usuario.
        """
        statement = select(AuditLog).where(AuditLog.changed_by_id == user_id).order_by(AuditLog.created_at.desc())
        return list(db.scalars(statement).all())

    def get_by_action(self, db: Session, action: AuditAction) -> list[AuditLog]:
        """
        Busca registros por accion.
        """
        statement = select(AuditLog).where(AuditLog.action == action).order_by(AuditLog.created_at.desc())
        return list(db.scalars(statement).all())


audit_log_repository = AuditLogRepository()
