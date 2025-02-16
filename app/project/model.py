from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional

from sqlalchemy import func
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import validates

from app import db
from app.core.exceptions import ValidationError
from app.task.model import TaskStatus


class ProjectStatus(Enum):
    ACTIVE = "active"
    COMPLETED = "completed"

    @property
    def label(self) -> str:
        labels: Dict[ProjectStatus, str] = {
            self.ACTIVE: "進行中",
            self.COMPLETED: "完了",
        }
        return labels[self]

    @classmethod
    def choices(cls) -> List[tuple]:
        return [(status.value, status.label) for status in cls]


class Milestone(db.Model):
    """マイルストーンモデル"""

    __tablename__ = "milestone"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    due_date = db.Column(db.DateTime, nullable=False)
    completed = db.Column(db.Boolean, nullable=False, default=False)
    project_id = db.Column(db.Integer, db.ForeignKey("project.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    @validates("title")
    def validate_title(self, key: str, title: str) -> str:
        if not title or len(title.strip()) == 0:
            raise ValidationError("タイトルは必須です")
        if len(title) > 100:
            raise ValidationError("タイトルは100文字以内で入力してください")
        return title.strip()

    def __repr__(self) -> str:
        return f"Milestone('{self.title}', completed={self.completed})"


class Project(db.Model):
    """プロジェクトモデル"""

    __tablename__ = "project"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False, index=True)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default=ProjectStatus.ACTIVE.value)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    created_by = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="SET NULL"))

    # リレーションシップ
    tasks = db.relationship(
        "Task", backref="project", lazy="select", cascade="all, delete-orphan"
    )
    milestones = db.relationship(
        "Milestone", backref="project", lazy="select", cascade="all, delete-orphan"
    )

    @validates("title")
    def validate_title(self, key: str, title: str) -> str:
        if not title or len(title.strip()) == 0:
            raise ValidationError("タイトルは必須です")
        if len(title) > 100:
            raise ValidationError("タイトルは100文字以内で入力してください")
        return title.strip()

    @validates("status")
    def validate_status(self, key: str, status: str) -> str:
        if status not in [s.value for s in ProjectStatus]:
            raise ValidationError("無効なステータスです")
        return status

    def __repr__(self) -> str:
        return f"Project('{self.title}')"

    @hybrid_property
    def is_active(self) -> bool:
        return self.status == ProjectStatus.ACTIVE.value

    @hybrid_property
    def is_completed(self) -> bool:
        return self.status == ProjectStatus.COMPLETED.value

    def get_progress(self) -> float:
        """プロジェクトの進捗率を計算
        Returns:
            float: 進捗率（パーセンテージ）
        """
        task_count = len(self.tasks)
        if task_count == 0:
            return 0.0
        completed_count = sum(
            1 for task in self.tasks if task.status_id == TaskStatus.COMPLETED.value
        )
        return (completed_count / task_count) * 100
