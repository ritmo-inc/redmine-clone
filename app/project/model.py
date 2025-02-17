from datetime import datetime
from enum import Enum
from typing import Dict, List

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
            ProjectStatus.ACTIVE: "進行中",
            ProjectStatus.COMPLETED: "完了",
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
    start_date = db.Column(db.DateTime, nullable=True)  # 開始日を追加
    end_date = db.Column(db.DateTime, nullable=True)  # 終了日を追加
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    created_by = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="SET NULL"))

    # リレーションシップ
    tasks = db.relationship(
        "Task", back_populates="project", lazy="select", cascade="all, delete-orphan"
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
        return str(self.status) == ProjectStatus.ACTIVE.value

    @hybrid_property
    def is_completed(self) -> bool:
        return bool(self.status == ProjectStatus.COMPLETED.value)

    def get_progress(self) -> float:
        """プロジェクトの進捗率を計算
        Returns:
            float: 進捗率（パーセンテージ）
        """
        task_count = len(self.tasks.all())
        if task_count == 0:
            return 0.0
        completed_count = sum(
            task.status_id == TaskStatus.COMPLETED.value for task in self.tasks
        )
        return float(completed_count) / float(task_count) * 100

    def is_accessible_by(self, user) -> bool:
        """ユーザーがプロジェクトにアクセスできるかどうかを判定
        Args:
            user: アクセスを確認するユーザー
        Returns:
            bool: アクセス可能な場合はTrue
        """
        # 管理者は全てのプロジェクトにアクセス可能
        if user.is_admin:
            return True

        # プロジェクト作成者はアクセス可能
        if self.created_by == user.id:
            return True

        # プロジェクトに関連するタスクが割り当てられているユーザーはアクセス可能
        return any(task.user_id == user.id for task in self.tasks)
