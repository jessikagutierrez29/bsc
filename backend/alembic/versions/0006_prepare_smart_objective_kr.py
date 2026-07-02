"""Prepare SMART objectives and key result hierarchy.

Revision ID: 0006_prepare_smart_objective_kr
Revises: 0005_add_audit_logs
Create Date: 2026-07-02
"""

from alembic import op
import sqlalchemy as sa


revision = "0006_prepare_smart_objective_kr"
down_revision = "0005_add_audit_logs"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("objectives", sa.Column("status", sa.String(length=50), nullable=True))
    op.add_column("objectives", sa.Column("start_date", sa.Date(), nullable=True))
    op.add_column("objectives", sa.Column("end_date", sa.Date(), nullable=True))
    op.add_column("key_results", sa.Column("weight_percentage", sa.Numeric(5, 2), nullable=True))


def downgrade() -> None:
    op.drop_column("key_results", "weight_percentage")
    op.drop_column("objectives", "end_date")
    op.drop_column("objectives", "start_date")
    op.drop_column("objectives", "status")
