"""Add value type fields to indicators.

Revision ID: 0009_indicator_value_type
Revises: 0008_period_targets
Create Date: 2026-07-13
"""

from alembic import op
import sqlalchemy as sa


revision = "0009_indicator_value_type"
down_revision = "0008_period_targets"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("indicators", sa.Column("value_type", sa.String(length=50), nullable=True))
    op.add_column("indicators", sa.Column("value_type_label", sa.String(length=100), nullable=True))


def downgrade() -> None:
    op.drop_column("indicators", "value_type_label")
    op.drop_column("indicators", "value_type")
