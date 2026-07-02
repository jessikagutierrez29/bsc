"""
Endpoints de auditoria.

Permite consultar registros de auditoria del sistema.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.enums import AuditAction
from app.schemas.audit_log import AuditLogResponse
from app.services.audit_log_service import audit_log_service

router = APIRouter()


@router.get("/", response_model=list[AuditLogResponse])
def list_audit_logs(db: Annotated[Session, Depends(get_db)], skip: int = 0, limit: int = 100):
    """
    Lista registros de auditoria.
    """
    return audit_log_service.get_logs(db, skip=skip, limit=limit)


@router.get("/by-table/{table_name}", response_model=list[AuditLogResponse])
def list_audit_logs_by_table(table_name: str, db: Annotated[Session, Depends(get_db)]):
    """
    Lista registros por tabla.
    """
    return audit_log_service.get_by_table(db, table_name)


@router.get("/by-user/{user_id}", response_model=list[AuditLogResponse])
def list_audit_logs_by_user(user_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Lista registros por usuario.
    """
    return audit_log_service.get_by_user(db, user_id)


@router.get("/by-action/{action}", response_model=list[AuditLogResponse])
def list_audit_logs_by_action(action: AuditAction, db: Annotated[Session, Depends(get_db)]):
    """
    Lista registros por accion.
    """
    return audit_log_service.get_by_action(db, action)


@router.get("/{audit_log_id}", response_model=AuditLogResponse)
def get_audit_log(audit_log_id: int, db: Annotated[Session, Depends(get_db)]):
    """
    Busca un registro de auditoria por id.
    """
    audit_log = audit_log_service.get(db, audit_log_id)
    if audit_log is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audit log not found")
    return audit_log
