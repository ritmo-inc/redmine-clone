"""Task and TaskStatus models for the application."""

from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app import Base, db
from app.core.exceptions import ValidationError


class TaskStatus(str, Enum):
    """Task status enum class"""

    TODO = "todo"
    IN_PROGRESS = "in_progress"
    # IN_REVIEW status removed as it's not used in the application (YAGNI)
    DONE = "done"

    @property
    def label(self) -> str:
        return {
            self.TODO: "未対応",
            self.IN_PROGRESS: "進行中",
            self.DONE: "完了",
        }[self]

    @property
    def badge_color(self) -> str:
        return {
            self.TODO: "secondary",
            self.IN_PROGRESS: "primary",
            self.DONE: "success",
        }[self]

    def __str__(self) -> str:
        return self.value


class TaskPriority(int, Enum):
    """タスク優先度の列挙型クラス"""

    LOW = 1
    MEDIUM = 2
    HIGH = 3

    @property
    def label(self) -> str:
        return {
            self.LOW: "低",
            self.MEDIUM: "中",
            self.HIGH: "高",
        }[self]

    @property
    def badge_color(self) -> str:
        return {
            self.LOW: "info",
            self.MEDIUM: "warning",
            self.HIGH: "danger",
        }[self]


class Task(Base):
    """Task model definition"""

    __tablename__ = "task"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    title: Mapped[str] = mapped_column(db.String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(db.Text)
    status: Mapped[TaskStatus] = mapped_column(
        SQLAlchemyEnum(TaskStatus), nullable=False, default=TaskStatus.TODO
    )
    priority: Mapped[int] = mapped_column(db.Integer, default=TaskPriority.MEDIUM.value)
    estimated_hours: Mapped[Optional[float]] = mapped_column(db.Float)
    user_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="SET NULL", use_alter=True)
    )
    assignee_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="SET NULL", use_alter=True)
    )
    project_id: Mapped[int] = mapped_column(
        db.Integer,
        db.ForeignKey("project.id", ondelete="CASCADE", use_alter=True),
        nullable=False,
    )
    created_by: Mapped[int] = mapped_column(
        db.Integer,
        db.ForeignKey("user.id", ondelete="CASCADE", use_alter=True),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    start_at: Mapped[Optional[datetime]] = mapped_column(db.DateTime, nullable=True)
    due_date: Mapped[Optional[datetime]] = mapped_column(db.DateTime, nullable=True)
    time_spent: Mapped[float] = mapped_column(db.Float, default=0)

    # Relationships
    assignee = relationship(
        "User", foreign_keys=[assignee_id], back_populates="assigned_tasks"
    )
    user = relationship("User", foreign_keys=[user_id], back_populates="tasks")
    creator = relationship(
        "User", foreign_keys=[created_by], back_populates="created_tasks"
    )
    project = relationship("Project", back_populates="tasks")

    # コメント機能のリレーションシップ
    comments = relationship("Comment", back_populates="task", lazy="dynamic")

    def __repr__(self) -> str:
        return f"<Task {self.id} {self.title}>"

    @validates("title")
    def validate_title(self, key: str, value: str) -> str:
        """タイトルの長さを検証する"""
        if len(value.strip()) == 0:
            raise ValidationError("タイトルは必須です")
        if len(value) > 100:
            raise ValidationError("タイトルは100文字以内で入力してください")
        return value

    @validates("description")
    def validate_description(self, key: str, value: Optional[str]) -> Optional[str]:
        """説明の長さを検証する"""
        if value and len(value) > 1000:
            raise ValidationError("説明は1000文字以内で入力してください")
        return value

    @validates("estimated_hours")
    def validate_estimated_hours(
        self, key: str, value: Optional[float]
    ) -> Optional[float]:
        """見積もり時間を検証する"""
        if value is not None and value < 0:
            raise ValidationError("見積もり時間は0以上の値を入力してください")
        if value is not None and value > 1000:
            raise ValidationError("見積もり時間は1000時間以内で入力してください")
        return value

    @property
    def status_label(self) -> str:
        """ステータスのラベルを取得"""
        return TaskStatus(self.status).label

    @property
    def status_badge_color(self) -> str:
        """ステータスに対応するバッジの色を取得"""
        return TaskStatus(self.status).badge_color

    @property
    def priority_label(self) -> str:
        """優先度のラベルを取得"""
        return TaskPriority(self.priority).label

    @property
    def priority_badge_color(self) -> str:
        """優先度に対応するバッジの色を取得"""
        return TaskPriority(self.priority).badge_color

    def start_timer(self, user_id: int) -> None:
        """タイマーを開始する

        同じユーザーが担当している別のタスクでタイマーが動いていれば、先にそちらを止めて
        経過時間を記録する（1人が同時に動かせるタイマーは1つ）。
        """
        if self.start_at is not None:
            return
        running_tasks = db.session.execute(
            db.select(Task).filter(
                Task.assignee_id == user_id,
                Task.start_at.isnot(None),
                Task.id != self.id,
            )
        ).scalars()
        for running_task in running_tasks:
            running_task.stop_timer()
        self.start_at = datetime.utcnow()
        self.status = TaskStatus.IN_PROGRESS

    def stop_timer(self) -> int:
        """タイマーを止め、経過した分を time_spent（分）に足す。足した分を返す"""
        if self.start_at is not None:
            elapsed = datetime.utcnow() - self.start_at
            minutes = int(elapsed.total_seconds() / 60)
            self.time_spent += minutes
            self.start_at = None
            return minutes
        return 0

    @property
    def is_doing(self) -> bool:
        """現在実行中かどうか"""
        return self.start_at is not None

    @property
    def is_overdue(self) -> bool:
        """期日を過ぎているかどうか"""
        if self.due_date is None:
            return False
        return datetime.utcnow() > self.due_date and self.status != TaskStatus.DONE
