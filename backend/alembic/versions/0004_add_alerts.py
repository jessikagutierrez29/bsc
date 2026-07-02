"""
Agrega alertas persistentes.

Esta migracion crea la tabla para guardar alertas del BSC.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0004_add_alerts"
down_revision: str | None = "0003_add_strategic_actions"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """
    Crea la tabla de alertas.
    """
    alert_type = sa.Enum(
        "FOLLOWUP_OVERDUE",
        "FOLLOWUP_PENDING",
        "INDICATOR_EXPIRED",
        "TARGET_NOT_MET",
        "STRATEGIC_ACTION_OVERDUE",
        "GAP_WITHOUT_ACTION",
        name="alert_type",
    )
    alert_severity = sa.Enum("LOW", "MEDIUM", "HIGH", "CRITICAL", name="alert_severity")
    alert_status = sa.Enum("OPEN", "IN_REVIEW", "RESOLVED", "DISMISSED", name="alert_status")

    op.create_table(
        "alerts",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("alert_type", alert_type, nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("message", sa.Text(), nullable=True),
        sa.Column("severity", alert_severity, server_default="MEDIUM", nullable=False),
        sa.Column("status", alert_status, server_default="OPEN", nullable=False),
        sa.Column("indicator_id", sa.BigInteger(), nullable=True),
        sa.Column("followup_period_id", sa.BigInteger(), nullable=True),
        sa.Column("strategic_action_id", sa.BigInteger(), nullable=True),
        sa.Column("resource_gap_id", sa.BigInteger(), nullable=True),
        sa.Column("assigned_user_id", sa.BigInteger(), nullable=True),
        sa.Column("generated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "indicator_id IS NOT NULL "
            "OR followup_period_id IS NOT NULL "
            "OR strategic_action_id IS NOT NULL "
            "OR resource_gap_id IS NOT NULL",
            name="ck_alerts_has_origin",
        ),
        sa.ForeignKeyConstraint(["assigned_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["followup_period_id"], ["indicator_followup_periods.id"]),
        sa.ForeignKeyConstraint(["indicator_id"], ["indicators.id"]),
        sa.ForeignKeyConstraint(["resource_gap_id"], ["resource_gaps.id"]),
        sa.ForeignKeyConstraint(["strategic_action_id"], ["strategic_actions.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_alerts_alert_type", "alerts", ["alert_type"])
    op.create_index("ix_alerts_assigned_user_id", "alerts", ["assigned_user_id"])
    op.create_index("ix_alerts_followup_period_id", "alerts", ["followup_period_id"])
    op.create_index("ix_alerts_indicator_id", "alerts", ["indicator_id"])
    op.create_index("ix_alerts_resource_gap_id", "alerts", ["resource_gap_id"])
    op.create_index("ix_alerts_severity", "alerts", ["severity"])
    op.create_index("ix_alerts_status", "alerts", ["status"])
    op.create_index("ix_alerts_strategic_action_id", "alerts", ["strategic_action_id"])


def downgrade() -> None:
    """
    Elimina la tabla de alertas.
    """
    op.drop_index("ix_alerts_strategic_action_id", table_name="alerts")
    op.drop_index("ix_alerts_status", table_name="alerts")
    op.drop_index("ix_alerts_severity", table_name="alerts")
    op.drop_index("ix_alerts_resource_gap_id", table_name="alerts")
    op.drop_index("ix_alerts_indicator_id", table_name="alerts")
    op.drop_index("ix_alerts_followup_period_id", table_name="alerts")
    op.drop_index("ix_alerts_assigned_user_id", table_name="alerts")
    op.drop_index("ix_alerts_alert_type", table_name="alerts")
    op.drop_table("alerts")

    sa.Enum(name="alert_status").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="alert_severity").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="alert_type").drop(op.get_bind(), checkfirst=True)
