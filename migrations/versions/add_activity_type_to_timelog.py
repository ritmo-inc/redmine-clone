"""add activity_type to timelog

Revision ID: add_activity_type_to_timelog
Revises: 7d77570b956a
Create Date: 2025-05-15 01:27:00.000000

"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "add_activity_type_to_timelog"
down_revision = "7d77570b956a"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add activity_type column with default value 'other'
    op.add_column(
        "time_log",
        sa.Column(
            "activity_type", sa.String(20), nullable=False, server_default="other"
        ),
    )


def downgrade() -> None:
    # Remove activity_type column
    op.drop_column("time_log", "activity_type")
