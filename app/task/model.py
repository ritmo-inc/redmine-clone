"""タスクモデル定義

タスクとタスクステータスのモデルを定義します。
"""

from datetime import datetime
from enum import Enum
from typing import Optional

from flask import session
from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app import db
from app.core.exceptions import ValidationError
from app.timelog.model import TimeLog
from app.user.model import User


def get_current_user() -> User | None:
    """セッションからユーザーを取得する"""
    if "user_id" not in session:
        return None
    user_id = session.get("user_id")
    if user_id is None:
        return None
    user = User.query.get(user_id)
    if user is not None:
        return user  # type: ignore
    return None


class TaskStatus(str, Enum):
    """タスクステータスの列挙型"""

    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"

    @property
    def label(self) -> str:
        """ステータスの表示名を取得"""
        return {
            self.TODO: "未対応",
            self.IN_PROGRESS: "進行中",
            self.DONE: "完了",
        }[self]

    @property
    def badge_color(self) -> str:
        """ステータスに対応するバッジの色を取得"""
        return {
            self.TODO: "secondary",
            self.IN_PROGRESS: "primary",
            self.DONE: "success",
        }[self]

    def __str__(self) -> str:
        return self.value


class TaskPriority(int, Enum):
    """タスク優先度の列挙型"""

    LOW = 1
    MEDIUM = 2
    HIGH = 3

    @property
    def label(self) -> str:
        """優先度の表示名を取得"""
        return {
            self.LOW: "低",
            self.MEDIUM: "中",
            self.HIGH: "高",
        }[self]

    @property
    def badge_color(self) -> str:
        """優先度に対応するバッジの色を取得"""
        return {
            self.LOW: "info",
            self.MEDIUM: "warning",
            self.HIGH: "danger",
        }[self]


class Task(db.Model):  # type: ignore
    """タスクモデル"""

    __tablename__ = "task"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    title: Mapped[str] = mapped_column(db.String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(db.Text)
    status: Mapped[TaskStatus] = mapped_column(
        SQLAlchemyEnum(TaskStatus), nullable=False, default=TaskStatus.TODO
    )
    priority: Mapped[int] = mapped_column(db.Integer, default=0)
    estimated_hours: Mapped[Optional[float]] = mapped_column(db.Float)
    user_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="SET NULL")
    )
    project_id: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("project.id", ondelete="CASCADE"), nullable=False
    )
    created_by: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    # タスク進捗管理用のフィールド
    progress: Mapped[int] = mapped_column(db.Integer, default=0)
    start_at: Mapped[Optional[datetime]] = mapped_column(db.DateTime, nullable=True)
    time_spent: Mapped[float] = mapped_column(db.Float, default=0)
    completed_at: Mapped[Optional[datetime]] = mapped_column(db.DateTime, nullable=True)
    # タスク依存関係のフィールド
    depends_on_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("task.id", ondelete="SET NULL"), nullable=True
    )
    parent_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("task.id", ondelete="SET NULL"), nullable=True
    )

    assignee = relationship("User", foreign_keys=[user_id], back_populates="tasks")
    creator = relationship(
        "User", foreign_keys=[created_by], back_populates="created_tasks"
    )
    project = relationship("Project", back_populates="tasks")
    parent = relationship(
        "Task", remote_side=[id], foreign_keys=[parent_id], backref="children"
    )
    depends_on = relationship(
        "Task",
        remote_side=[id],
        foreign_keys=[depends_on_id],
        backref="dependent_tasks",
    )

    def __repr__(self) -> str:
        return f"<Task {self.id} {self.title}>"

    @validates("title")
    def validate_title(self, key: str, value: str) -> str:
        """タイトルのバリデーション"""
        if len(value.strip()) == 0:
            raise ValidationError("タイトルは必須です")
        if len(value) > 100:
            raise ValidationError("タイトルは100文字以内で入力してください")
        return value

    @validates("description")
    def validate_description(self, key: str, value: Optional[str]) -> Optional[str]:
        """説明のバリデーション"""
        if value and len(value) > 1000:
            raise ValidationError("説明は1000文字以内で入力してください")
        return value

    @validates("estimated_hours")
    def validate_estimated_hours(
        self, key: str, value: Optional[float]
    ) -> Optional[float]:
        """見積もり時間のバリデーション"""
        if value is not None and value < 0:
            raise ValidationError("見積もり時間は0以上の値を入力してください")
        if value is not None and value > 1000:
            raise ValidationError("見積もり時間は1000時間以内で入力してください")
        return value

    @property
    def status_label(self) -> str:
        """ステータスの表示名を取得"""
        return self.status.label

    @property
    def status_badge_color(self) -> str:
        """ステータスに対応するバッジの色を取得"""
        return self.status.badge_color

    @property
    def total_logged_hours(self) -> float:
        """タスクの合計作業時間を取得"""
        return TimeLog.get_total_hours_by_task(self.id)

    @property
    def status_id(self) -> str:
        """タスクのステータスIDを取得"""
        return self.status.value

    @status_id.setter
    def status_id(self, id_value: str) -> None:
        """タスクのステータスをIDで設定する"""
        # 文字列が渡された場合
        if isinstance(id_value, str):
            # 直接TaskStatusの値と比較
            for status in TaskStatus:
                if status.value == id_value:
                    self.status = status
                    return
            if id_value.lower() == "open":
                self.status = TaskStatus.TODO
                return
            # 一致するステータスがない場合
            valid_values = [status.value for status in TaskStatus]
            raise ValueError(
                f"Invalid status value: {id_value}. "
                f"Valid values are: {valid_values}"
            )
        else:
            raise TypeError(
                f"status_id must be a string, got {type(id_value).__name__}"
            )

    @hybrid_property
    def is_completed(self) -> bool:
        """タスクが完了しているかどうか"""
        return self.status == TaskStatus.DONE

    def complete(self) -> None:
        """タスクを完了状態にする"""
        from app.task.service import TaskService

        current_user = get_current_user()
        if current_user:
            TaskService.complete_task(self.id, current_user.id)
        else:
            self.status = TaskStatus.DONE
            self.progress = 100
            self.completed_at = datetime.utcnow()
            db.session.commit()

    def start_work(self) -> bool:
        """タスクの作業を開始する

        Returns:
            bool: 開始に成功した場合はTrue
        """
        from app.task.service import TaskService

        current_user = get_current_user()
        if current_user:
            TaskService.start_work(self.id, current_user.id)
            return True
        else:
            self.start_at = datetime.utcnow()
            self.status = TaskStatus.IN_PROGRESS
            db.session.commit()
            return True

    def update_progress(self, progress: int) -> None:
        """タスクの進捗を更新する"""
        from app.task.service import TaskService

        current_user = get_current_user()
        if current_user:
            TaskService.update_progress(self.id, progress, current_user.id)
        else:
            if progress < 0 or progress > 100:
                raise ValueError("進捗率は0から100の間で指定してください")

            self.progress = progress

            if progress == 100 and self.status != TaskStatus.DONE:
                self.status = TaskStatus.DONE

            db.session.commit()

    def can_start(self) -> bool:
        """タスクが開始可能かどうかを判定する

        依存タスクがある場合、それが完了していないと開始できない

        Returns:
            bool: 開始可能な場合はTrue
        """
        if self.depends_on_id is None:
            return True

        depends_on_task = Task.query.get(self.depends_on_id)
        if depends_on_task is None:
            return True

        return bool(depends_on_task.is_completed)
