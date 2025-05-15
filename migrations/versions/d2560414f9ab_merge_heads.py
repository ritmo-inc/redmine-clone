"""merge_heads

Revision ID: d2560414f9ab
Revises: add_activity_type_to_timelog, bfa9dc1bfcc2
Create Date: 2025-05-15 01:28:01.800676

"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "d2560414f9ab"
down_revision = ("add_activity_type_to_timelog", "bfa9dc1bfcc2")
branch_labels = None
depends_on = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
