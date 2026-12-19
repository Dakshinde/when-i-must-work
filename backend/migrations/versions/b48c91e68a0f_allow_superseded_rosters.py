"""allow superseded roster status

Revision ID: b48c91e68a0f
Revises: d5eb007a9306
Create Date: 2026-12-19 13:45:00.000000

"""
from typing import Sequence, Union

from alembic import op


revision: str = "b48c91e68a0f"
down_revision: Union[str, Sequence[str], None] = "d5eb007a9306"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint(op.f("ck_rosters_status_valid"), "rosters", type_="check")
    op.create_check_constraint(
        op.f("ck_rosters_status_valid"),
        "rosters",
        "status IN ('Draft', 'Validated', 'Published', 'Superseded')",
    )


def downgrade() -> None:
    op.execute("UPDATE rosters SET status = 'Draft' WHERE status = 'Superseded'")
    op.drop_constraint(op.f("ck_rosters_status_valid"), "rosters", type_="check")
    op.create_check_constraint(
        op.f("ck_rosters_status_valid"),
        "rosters",
        "status IN ('Draft', 'Validated', 'Published')",
    )
