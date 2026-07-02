"""
Modelo de auditoria.

Guarda cambios importantes realizados en el sistema.
"""

from sqlalchemy import BigInteger, ForeignKey, Index, JSON, String, Text
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel
from app.models.enums import AuditAction


class AuditLog(BaseModel):
    """
    Guarda un registro de auditoria.
    """

    __tablename__ = "audit_logs"
    __has_updated_at__ = False
    __table_args__ = (Index("idx_audit_table_record", "table_name", "record_id"),)

    table_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    record_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True, index=True)
    action: Mapped[AuditAction] = mapped_column(SAEnum(AuditAction, name="audit_action"), nullable=False, index=True)
    changed_by_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=True, index=True)
    old_values: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    new_values: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    user: Mapped["User | None"] = relationship(back_populates="audit_logs")
