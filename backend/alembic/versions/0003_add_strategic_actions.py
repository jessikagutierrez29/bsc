"""
Agrega acciones estrategicas.

Esta migracion crea las tablas para registrar acciones
y sus actualizaciones de avance.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003_add_strategic_actions"
down_revision: str | None = "0002_add_resources_and_resource_gaps"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Crea las tablas de acciones y actualizaciones.
    """
    action_origin_type = sa.Enum("KEY_RESULT", "GAP", name="strategic_action_origin_type")
    action_status = sa.Enum(
        "PENDING",
        "IN_PROGRESS",
        "COMPLETED",
        "CANCELLED",
        "OVERDUE",
        name="strategic_action_status",
    )
    action_priority = sa.Enum("LOW", "MEDIUM", "HIGH", "CRITICAL", name="strategic_action_priority")

    op.create_table(
        "strategic_actions",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("origin_type", action_origin_type, nullable=False),
        sa.Column("key_result_id", sa.BigInteger(), nullable=True),
        sa.Column("resource_gap_id", sa.BigInteger(), nullable=True),
        sa.Column("responsible_user_id", sa.BigInteger(), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=True),
        sa.Column("due_date", sa.Date(), nullable=True),
        sa.Column("status", action_status, server_default="PENDING", nullable=False),
        sa.Column("priority", action_priority, server_default="MEDIUM", nullable=False),
        sa.Column("progress_percentage", sa.Numeric(5, 2), server_default="0", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "(key_result_id IS NOT NULL AND resource_gap_id IS NULL) "
            "OR (key_result_id IS NULL AND resource_gap_id IS NOT NULL)",
            name="ck_strategic_actions_single_origin",
        ),
        sa.CheckConstraint(
            "progress_percentage >= 0 AND progress_percentage <= 100",
            name="ck_strategic_actions_progress_range",
        ),
        sa.ForeignKeyConstraint(["key_result_id"], ["key_results.id"]),
        sa.ForeignKeyConstraint(["resource_gap_id"], ["resource_gaps.id"]),
        sa.ForeignKeyConstraint(["responsible_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_strategic_actions_due_date", "strategic_actions", ["due_date"])
    op.create_index("ix_strategic_actions_key_result_id", "strategic_actions", ["key_result_id"])
    op.create_index("ix_strategic_actions_origin_type", "strategic_actions", ["origin_type"])
    op.create_index("ix_strategic_actions_priority", "strategic_actions", ["priority"])
    op.create_index("ix_strategic_actions_resource_gap_id", "strategic_actions", ["resource_gap_id"])
    op.create_index("ix_strategic_actions_responsible_user_id", "strategic_actions", ["responsible_user_id"])
    op.create_index("ix_strategic_actions_status", "strategic_actions", ["status"])

    op.create_table(
        "strategic_action_updates",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("strategic_action_id", sa.BigInteger(), nullable=False),
        sa.Column("updated_by_id", sa.BigInteger(), nullable=False),
        sa.Column("progress_percentage", sa.Numeric(5, 2), nullable=False),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("status", action_status, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "progress_percentage >= 0 AND progress_percentage <= 100",
            name="ck_strategic_action_updates_progress_range",
        ),
        sa.ForeignKeyConstraint(["strategic_action_id"], ["strategic_actions.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["updated_by_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_strategic_action_updates_strategic_action_id", "strategic_action_updates", ["strategic_action_id"])
    op.create_index("ix_strategic_action_updates_updated_by_id", "strategic_action_updates", ["updated_by_id"])


def downgrade() -> None:
    """
    Elimina las tablas de acciones y actualizaciones.
    """
    op.drop_index("ix_strategic_action_updates_updated_by_id", table_name="strategic_action_updates")
    op.drop_index("ix_strategic_action_updates_strategic_action_id", table_name="strategic_action_updates")
    op.drop_table("strategic_action_updates")

    op.drop_index("ix_strategic_actions_status", table_name="strategic_actions")
    op.drop_index("ix_strategic_actions_responsible_user_id", table_name="strategic_actions")
    op.drop_index("ix_strategic_actions_resource_gap_id", table_name="strategic_actions")
    op.drop_index("ix_strategic_actions_priority", table_name="strategic_actions")
    op.drop_index("ix_strategic_actions_origin_type", table_name="strategic_actions")
    op.drop_index("ix_strategic_actions_key_result_id", table_name="strategic_actions")
    op.drop_index("ix_strategic_actions_due_date", table_name="strategic_actions")
    op.drop_table("strategic_actions")

    sa.Enum(name="strategic_action_priority").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="strategic_action_status").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="strategic_action_origin_type").drop(op.get_bind(), checkfirst=True)
