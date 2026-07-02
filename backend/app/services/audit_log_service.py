"""
Servicio de auditoria.

Registra y consulta cambios importantes del sistema.
"""

from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import Any

from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from app.models.enums import AuditAction
from app.repositories.audit_log_repository import audit_log_repository


class AuditLogService:
    """
    Maneja la logica basica de auditoria.
    """

    sensitive_fields = {"password", "hashed_password", "token", "secret"}

    def log_action(
        self,
        db: Session,
        table_name: str,
        action: AuditAction,
        record_id: int | None = None,
        changed_by_id: int | None = None,
        old_values: dict[str, Any] | None = None,
        new_values: dict[str, Any] | None = None,
        description: str | None = None,
        commit: bool = True,
    ) -> AuditLog:
        """
        Guarda un registro de auditoria.
        """
        data = {
            "table_name": table_name,
            "record_id": record_id,
            "action": action,
            "changed_by_id": changed_by_id,
            "old_values": self._clean_values(old_values),
            "new_values": self._clean_values(new_values),
            "description": description,
        }
        return audit_log_repository.create(db, data, commit=commit)

    def get_logs(self, db: Session, skip: int = 0, limit: int = 100) -> list[AuditLog]:
        """
        Obtiene registros de auditoria.
        """
        return audit_log_repository.get_multi(db, skip=skip, limit=limit)

    def get(self, db: Session, id: int) -> AuditLog | None:
        """
        Busca un registro de auditoria por id.
        """
        return audit_log_repository.get(db, id)

    def get_by_table(self, db: Session, table_name: str) -> list[AuditLog]:
        """
        Busca registros por tabla.
        """
        return audit_log_repository.get_by_table(db, table_name)

    def get_by_record(self, db: Session, table_name: str, record_id: int) -> list[AuditLog]:
        """
        Busca registros por tabla y registro.
        """
        return audit_log_repository.get_by_record(db, table_name, record_id)

    def get_by_user(self, db: Session, user_id: int) -> list[AuditLog]:
        """
        Busca registros por usuario.
        """
        return audit_log_repository.get_by_user(db, user_id)

    def get_by_action(self, db: Session, action: AuditAction) -> list[AuditLog]:
        """
        Busca registros por accion.
        """
        return audit_log_repository.get_by_action(db, action)

    def _clean_values(self, values: dict[str, Any] | None) -> dict[str, Any] | None:
        """
        Limpia datos sensibles y prepara valores para JSON.
        """
        if values is None:
            return None

        cleaned = {}
        for key, value in values.items():
            if key in self.sensitive_fields:
                continue
            cleaned[key] = self._to_json_value(value)
        return cleaned

    def _to_json_value(self, value: Any) -> Any:
        """
        Convierte valores comunes a formatos simples.
        """
        if isinstance(value, Enum):
            return value.value
        if isinstance(value, Decimal):
            return str(value)
        if isinstance(value, date | datetime):
            return value.isoformat()
        if isinstance(value, dict):
            return self._clean_values(value)
        if isinstance(value, list):
            return [self._to_json_value(item) for item in value]
        return value


audit_log_service = AuditLogService()
