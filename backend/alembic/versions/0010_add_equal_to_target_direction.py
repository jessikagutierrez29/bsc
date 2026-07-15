"""add equal to target direction

Revision ID: 0010_equal_target_direction
Revises: 0009_add_indicator_value_type
Create Date: 2026-07-14
"""

from alembic import op


# revision identifiers, used by Alembic.
revision = "0010_equal_target_direction"
down_revision = "0009_indicator_value_type"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.get_context().autocommit_block():
        op.execute(
            "ALTER TYPE indicator_target_direction ADD VALUE IF NOT EXISTS 'EQUAL_TO_TARGET'"
        )


def downgrade() -> None:
    # PostgreSQL no permite eliminar valores de enum de forma directa sin recrear el tipo.
    pass
