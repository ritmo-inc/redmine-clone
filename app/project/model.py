from datetime import datetime
from enum import Enum
from typing import Dict, List

from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import validates

from app import db
from app.core.exceptions import ValidationError
from app.task.model import TaskStatus
from app.user.model import User  # Import the User model for type annotations

# プロジェクトメンバーシップの中間テーブル
project_members = db.Table(
    "project_members",
    db.Column(
        "project_id",
        db.Integer,
        db.ForeignKey("project.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    db.Column(
        "user_id",
        db.Integer,
        db.ForeignKey("user.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    db.Column("created_at", db.DateTime, default=datetime.utcnow),
)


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
    # メンバーシップリレーションシップの定義
    members = db.relationship(
        "User",
        secondary=project_members,
        backref=db.backref("projects", lazy="dynamic"),
        lazy="dynamic",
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
        tasks = list(self.tasks)  # 一度だけクエリを実行
        task_count = len(tasks)
        if task_count == 0:
            return 0.0
        completed_count = sum(
            task.status_id == TaskStatus.COMPLETED.value for task in tasks
        )
        return float(completed_count) / float(task_count) * 100

    def is_accessible_by(self, user: User) -> bool:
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

        # プロジェクトメンバーはアクセス可能
        if self.members.filter_by(id=user.id).first() is not None:
            return True

        # それ以外のユーザーはアクセス不可
        return False

    def is_member(self, user: User) -> bool:
        """ユーザーがプロジェクトのメンバーかどうかを判定
        Args:
            user: 確認するユーザー
        Returns:
            bool: メンバーの場合はTrue
        """
        return self.members.filter_by(id=user.id).first() is not None
