"""phase4_constraints

Revision ID: 8b9d1c2e3f4a
Revises: 46a85809e92a
Create Date: 2026-06-27 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op


revision: str = "8b9d1c2e3f4a"
down_revision: Union[str, Sequence[str], None] = "46a85809e92a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column("bicycles", "user_id", nullable=False)
    op.alter_column("parts", "quantity", nullable=False)
    op.alter_column("parts", "stage", nullable=False)
    op.alter_column("parts", "bicycle_id", nullable=False)
    op.create_check_constraint("ck_parts_quantity_positive", "parts", "quantity >= 1")
    op.create_check_constraint(
        "ck_parts_stage_valid",
        "parts",
        "stage in ('Procurement', 'Assembly', 'Done')",
    )
    op.create_unique_constraint("uq_parts_bicycle_name", "parts", ["bicycle_id", "name"])


def downgrade() -> None:
    op.drop_constraint("uq_parts_bicycle_name", "parts", type_="unique")
    op.drop_constraint("ck_parts_stage_valid", "parts", type_="check")
    op.drop_constraint("ck_parts_quantity_positive", "parts", type_="check")
    op.alter_column("parts", "bicycle_id", nullable=True)
    op.alter_column("parts", "stage", nullable=True)
    op.alter_column("parts", "quantity", nullable=True)
    op.alter_column("bicycles", "user_id", nullable=True)
