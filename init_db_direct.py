"""
Direct database initialization script for local development.
This bypasses migrations which have issues with SQLite's lack of ALTER constraint support.
"""

import os
import sys
from datetime import datetime
from pathlib import Path

from app import create_app, db
from app.project.model import Project
from app.task.model import Task, TaskPriority, TaskStatus
from app.timelog.model import ActivityType, TimeLog
from app.user.model import User


def init_db():
    """Initialize the database directly without migrations"""
    app = create_app()

    instance_dir = Path(app.instance_path)
    if not instance_dir.exists():
        try:
            instance_dir.mkdir(parents=True, exist_ok=True)
            print(f"Created instance directory at {instance_dir}", file=sys.stderr)
        except Exception as e:
            print(f"Warning: Could not create instance directory: {e}", file=sys.stderr)
            return False

    with app.app_context():
        db.drop_all()
        db.create_all()
        print("Database tables created successfully", file=sys.stderr)

        admin = User(
            name="Admin User",
            email="admin@example.com",
            is_admin=True,
        )
        admin.set_password("password")
        db.session.add(admin)

        user = User(
            name="Regular User",
            email="user@example.com",
        )
        user.set_password("password")
        db.session.add(user)

        project = Project(
            title="サンプルプロジェクト",
            description="これはサンプルプロジェクトです。",
            created_by=1,  # Admin user
        )
        db.session.add(project)

        project.members.append(admin)
        project.members.append(user)

        task1 = Task(
            title="サンプルタスク1",
            description="これはサンプルタスク1です。",
            status_id=TaskStatus.TODO.name.lower(),
            priority=TaskPriority.MEDIUM.value,
            project_id=1,
            user_id=1,  # Assigned to admin
            created_by=1,  # Created by admin
        )

        task2 = Task(
            title="サンプルタスク2",
            description="これはサンプルタスク2です。",
            status_id=TaskStatus.IN_PROGRESS.name.lower(),
            priority=TaskPriority.HIGH.value,
            project_id=1,
            user_id=2,  # Assigned to regular user
            created_by=1,  # Created by admin
        )

        db.session.add(task1)
        db.session.add(task2)

        timelog1 = TimeLog(
            task_id=1,
            user_id=1,
            hours=2.5,
            comment="サンプル作業ログ1",
            activity_type=ActivityType.DEVELOPMENT,
            started_at=datetime.utcnow(),
        )

        timelog2 = TimeLog(
            task_id=2,
            user_id=2,
            hours=1.5,
            comment="サンプル作業ログ2",
            activity_type=ActivityType.OTHER,
            started_at=datetime.utcnow(),
        )

        db.session.add(timelog1)
        db.session.add(timelog2)

        db.session.commit()

        print("Sample data created successfully", file=sys.stderr)
        return True


if __name__ == "__main__":
    success = init_db()
    if success:
        print("Database initialization completed successfully", file=sys.stderr)
        sys.exit(0)
    else:
        print("Database initialization failed", file=sys.stderr)
        sys.exit(1)
