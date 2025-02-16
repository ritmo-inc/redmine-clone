"""create tasks table

Revision ID: 004_create_tasks
Create Date: 2024-03-20 10:03:00.000000
"""

from datetime import datetime

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "004_create_tasks"
down_revision = "002_create_projects"
branch_labels = None
depends_on = None


def upgrade():
    # タスクステータスの列挙型
    task_status = sa.Enum(
        "NOT_STARTED", "WAITING", "IN_PROGRESS", "COMPLETED", name="task_status"
    )

    # タスク優先度の列挙型
    task_priority = sa.Enum("LOW", "MEDIUM", "HIGH", name="task_priority")

    # タスクテーブルの作成
    op.create_table(
        "task",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=128), nullable=False),
        sa.Column("content", sa.Text(), nullable=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column(
            "status_id", task_status, nullable=False, server_default="NOT_STARTED"
        ),
        sa.Column(
            "priority_id", task_priority, nullable=False, server_default="MEDIUM"
        ),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("user.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "parent_id",
            sa.Integer(),
            sa.ForeignKey("task.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "depends_on_id",
            sa.Integer(),
            sa.ForeignKey("task.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("due_at", sa.DateTime(), nullable=True),
        sa.Column("start_at", sa.DateTime(), nullable=True),
        sa.Column("time", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("progress", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("estimated_hours", sa.Float(), nullable=False, server_default="0"),
        sa.Column("actual_hours", sa.Float(), nullable=False, server_default="0"),
        sa.Column("is_template", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("template_name", sa.String(length=128), nullable=True),
        sa.Column(
            "performance_index", sa.Float(), nullable=False, server_default="1.0"
        ),
        sa.Column("last_activity_at", sa.DateTime(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
            server_onupdate=sa.text("CURRENT_TIMESTAMP"),
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.CheckConstraint(
            "progress >= 0 AND progress <= 100", name="check_progress_range"
        ),
        sa.CheckConstraint(
            "estimated_hours >= 0", name="check_estimated_hours_positive"
        ),
        sa.CheckConstraint("actual_hours >= 0", name="check_actual_hours_positive"),
    )

    # インデックスの作成
    op.create_index(op.f("ix_task_status_id"), "task", ["status_id"], unique=False)
    op.create_index(op.f("ix_task_priority_id"), "task", ["priority_id"], unique=False)
    op.create_index(op.f("ix_task_project_id"), "task", ["project_id"], unique=False)
    op.create_index(op.f("ix_task_user_id"), "task", ["user_id"], unique=False)
    op.create_index(op.f("ix_task_due_at"), "task", ["due_at"], unique=False)


def downgrade():
    op.drop_index(op.f("ix_task_due_at"), table_name="task")
    op.drop_index(op.f("ix_task_user_id"), table_name="task")
    op.drop_index(op.f("ix_task_project_id"), table_name="task")
    op.drop_index(op.f("ix_task_priority_id"), table_name="task")
    op.drop_index(op.f("ix_task_status_id"), table_name="task")
    op.drop_table("task")
    op.execute("DROP TYPE task_status")
    op.execute("DROP TYPE task_priority")
