"""
Agrega registros de auditoria.

Esta migracion crea la tabla para guardar cambios importantes del sistema.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0005_add_audit_logs"
down_revision: str | None = "0004_add_alerts"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Crea la tabla de auditoria.
    """
    audit_action = sa.Enum(
        "CREATE",
        "UPDATE",
        "DELETE",
        "STATUS_CHANGE",
        "FORMULA_CHANGE",
        "TARGET_CHANGE",
        "FOLLOWUP_SUBMISSION",
        "ALERT_RESOLVED",
        name="audit_action",
    )

    op.create_table(
        "audit_logs",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("table_name", sa.String(length=255), nullable=False),
        sa.Column("record_id", sa.BigInteger(), nullable=True),
        sa.Column("action", audit_action, nullable=False),
        sa.Column("changed_by_id", sa.BigInteger(), nullable=True),
        sa.Column("old_values", sa.JSON(), nullable=True),
        sa.Column("new_values", sa.JSON(), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["changed_by_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_audit_table_record", "audit_logs", ["table_name", "record_id"])
    op.create_index("ix_audit_logs_action", "audit_logs", ["action"])
    op.create_index("ix_audit_logs_changed_by_id", "audit_logs", ["changed_by_id"])
    op.create_index("ix_audit_logs_record_id", "audit_logs", ["record_id"])
    op.create_index("ix_audit_logs_table_name", "audit_logs", ["table_name"])


def downgrade() -> None:
    """
    Elimina la tabla de auditoria.
    """
    op.drop_index("ix_audit_logs_table_name", table_name="audit_logs")
    op.drop_index("ix_audit_logs_record_id", table_name="audit_logs")
    op.drop_index("ix_audit_logs_changed_by_id", table_name="audit_logs")
    op.drop_index("ix_audit_logs_action", table_name="audit_logs")
    op.drop_index("idx_audit_table_record", table_name="audit_logs")
    op.drop_table("audit_logs")

    sa.Enum(name="audit_action").drop(op.get_bind(), checkfirst=True)
