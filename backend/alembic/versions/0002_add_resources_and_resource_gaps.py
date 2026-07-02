"""
Agrega recursos y brechas de recursos.

Esta migracion crea las tablas para gestionar recursos por KR
y las brechas asociadas a cada recurso.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002_add_resources_and_resource_gaps"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Crea las tablas de recursos y brechas.
    """
    resource_status = sa.Enum("ACTIVE", "INACTIVE", name="resource_status")
    resource_gap_status = sa.Enum(
        "OPEN",
        "IN_REVIEW",
        "ACTION_REQUIRED",
        "RESOLVED",
        "CLOSED",
        name="resource_gap_status",
    )
    resource_gap_priority = sa.Enum("LOW", "MEDIUM", "HIGH", "CRITICAL", name="resource_gap_priority")

    op.create_table(
        "resources",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("key_result_id", sa.BigInteger(), nullable=False),
        sa.Column("responsible_user_id", sa.BigInteger(), nullable=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("resource_type", sa.String(length=100), nullable=True),
        sa.Column("status", resource_status, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["key_result_id"], ["key_results.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["responsible_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_resources_key_result_id", "resources", ["key_result_id"])
    op.create_index("ix_resources_responsible_user_id", "resources", ["responsible_user_id"])

    op.create_table(
        "resource_gaps",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("resource_id", sa.BigInteger(), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("impact", sa.Text(), nullable=True),
        sa.Column("priority", resource_gap_priority, nullable=False),
        sa.Column("status", resource_gap_status, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["resource_id"], ["resources.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_resource_gaps_priority", "resource_gaps", ["priority"])
    op.create_index("ix_resource_gaps_resource_id", "resource_gaps", ["resource_id"])
    op.create_index("ix_resource_gaps_status", "resource_gaps", ["status"])


def downgrade() -> None:
    """
    Elimina las tablas de recursos y brechas.
    """
    op.drop_index("ix_resource_gaps_status", table_name="resource_gaps")
    op.drop_index("ix_resource_gaps_resource_id", table_name="resource_gaps")
    op.drop_index("ix_resource_gaps_priority", table_name="resource_gaps")
    op.drop_table("resource_gaps")

    op.drop_index("ix_resources_responsible_user_id", table_name="resources")
    op.drop_index("ix_resources_key_result_id", table_name="resources")
    op.drop_table("resources")

    sa.Enum(name="resource_gap_priority").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="resource_gap_status").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="resource_status").drop(op.get_bind(), checkfirst=True)
