"""create tasks table

Revision ID: 004_create_tasks
Create Date: 2024-03-20 10:03:00.000000

"""

from datetime import datetime

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "004_create_tasks"
down_revision = "003_create_milestones"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "task",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=128), nullable=False),
        sa.Column("content", sa.Text(), nullable=True),
        sa.Column("project_id", sa.Integer(), nullable=True),
        sa.Column("status_id", sa.Integer(), nullable=False, default=1),
        sa.Column("priority_id", sa.Integer(), nullable=False, default=2),
        sa.Column("due_at", sa.DateTime(), nullable=True),
        sa.Column("start_at", sa.DateTime(), nullable=True),
        sa.Column("time", sa.Integer(), nullable=False, default=0),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False, default=datetime.utcnow),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            nullable=False,
            default=datetime.utcnow,
            onupdate=datetime.utcnow,
        ),
        sa.Column("parent_id", sa.Integer(), nullable=True),
        sa.Column("depends_on_id", sa.Integer(), nullable=True),
        sa.Column("is_template", sa.Boolean(), nullable=False, default=False),
        sa.Column("template_name", sa.String(length=128), nullable=True),
        sa.Column("progress", sa.Integer(), nullable=False, default=0),
        sa.Column("estimated_hours", sa.Float(), nullable=False, default=0),
        sa.Column("last_activity_at", sa.DateTime(), nullable=True),
        sa.Column("total_time_spent", sa.Integer(), nullable=False, default=0),
        sa.Column("actual_hours", sa.Float(), nullable=False, default=0),
        sa.Column("performance_index", sa.Float(), nullable=False, default=1.0),
        sa.ForeignKeyConstraint(
            ["depends_on_id"],
            ["task.id"],
        ),
        sa.ForeignKeyConstraint(
            ["parent_id"],
            ["task.id"],
        ),
        sa.ForeignKeyConstraint(
            ["project_id"],
            ["project.id"],
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["user.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade():
    op.drop_table("task")
