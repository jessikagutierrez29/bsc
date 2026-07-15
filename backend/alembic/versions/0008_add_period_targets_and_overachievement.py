"""Add period targets and overachievement snapshot fields.

Revision ID: 0008_period_targets
Revises: 0007_objective_owner
Create Date: 2026-07-13
"""

from alembic import op
import sqlalchemy as sa


revision = "0008_period_targets"
down_revision = "0007_objective_owner"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "indicator_followup_periods",
        sa.Column("target_value", sa.Numeric(18, 4), nullable=True),
    )
    op.add_column(
        "indicator_results",
        sa.Column("target_value_used", sa.Numeric(18, 4), nullable=True),
    )
    op.add_column(
        "indicator_results",
        sa.Column("is_overachieved", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.alter_column("indicator_results", "is_overachieved", server_default=None)


def downgrade() -> None:
    op.drop_column("indicator_results", "is_overachieved")
    op.drop_column("indicator_results", "target_value_used")
    op.drop_column("indicator_followup_periods", "target_value")
