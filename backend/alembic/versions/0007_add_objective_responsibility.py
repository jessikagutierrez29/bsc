"""Add leader and area ownership to objectives.

Revision ID: 0007_objective_owner
Revises: 0006_prepare_smart_objective_kr
Create Date: 2026-07-08
"""

from alembic import op
import sqlalchemy as sa


revision = "0007_objective_owner"
down_revision = "0006_prepare_smart_objective_kr"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("objectives", sa.Column("responsible_user_id", sa.BigInteger(), nullable=True))
    op.add_column("objectives", sa.Column("area_id", sa.BigInteger(), nullable=True))
    op.create_index(op.f("ix_objectives_responsible_user_id"), "objectives", ["responsible_user_id"], unique=False)
    op.create_index(op.f("ix_objectives_area_id"), "objectives", ["area_id"], unique=False)
    op.create_foreign_key(
        "fk_objectives_responsible_user_id_users",
        "objectives",
        "users",
        ["responsible_user_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_objectives_area_id_areas",
        "objectives",
        "areas",
        ["area_id"],
        ["id"],
    )


def downgrade() -> None:
    op.drop_constraint("fk_objectives_area_id_areas", "objectives", type_="foreignkey")
    op.drop_constraint("fk_objectives_responsible_user_id_users", "objectives", type_="foreignkey")
    op.drop_index(op.f("ix_objectives_area_id"), table_name="objectives")
    op.drop_index(op.f("ix_objectives_responsible_user_id"), table_name="objectives")
    op.drop_column("objectives", "area_id")
    op.drop_column("objectives", "responsible_user_id")
