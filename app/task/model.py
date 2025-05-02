"""Task and TaskStatus models for the application."""

from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional

from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app import db
from app.core.exceptions import ValidationError
from app.timelog.model import TimeLog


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


class Task(db.Model):
    """Task model definition"""

    __tablename__ = "task"
    __allow_unmapped__ = True  # Allow unmapped attributes like _start_at and _estimated_hours

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    title: Mapped[str] = mapped_column(db.String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(db.Text)
    status_id: Mapped[str] = mapped_column(
        db.String(20), nullable=False, default=TaskStatus.TODO.value
    )
    priority: Mapped[int] = mapped_column(db.Integer, default=0)
    
    @property
    def status(self) -> TaskStatus:
        """Get the TaskStatus enum from status_id"""
        return TaskStatus(self.status_id)
    
    _estimated_hours: float = 0.0
    
    @property
    def estimated_hours(self) -> Optional[float]:
        """Get estimated hours (not stored in database)"""
        return self._estimated_hours
        
    @estimated_hours.setter
    def estimated_hours(self, value: Optional[float]) -> None:
        """Set estimated hours (not stored in database)"""
        if value is not None:
            self._estimated_hours = value
        else:
            self._estimated_hours = 0.0
            
    progress: Mapped[int] = mapped_column(db.Integer, default=0)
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
    _start_at: Optional[datetime] = None
    
    @property
    def start_at(self) -> Optional[datetime]:
        """Get start time (not stored in database)"""
        return self._start_at
        
    @start_at.setter
    def start_at(self, value: Optional[datetime]) -> None:
        """Set start time (not stored in database)"""
        self._start_at = value
        
    _time_spent: float = 0.0
    
    @property
    def time_spent(self) -> float:
        """Get time spent (not stored in database)"""
        return self._time_spent
        
    @time_spent.setter
    def time_spent(self, value: float) -> None:
        """Set time spent (not stored in database)"""
        self._time_spent = value

    # Relationships
    user = relationship("User", foreign_keys=[user_id], back_populates="tasks")
    creator = relationship(
        "User", foreign_keys=[created_by], back_populates="created_tasks"
    )
    project = relationship("Project")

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
    def total_logged_hours(self) -> float:
        """タスクの合計作業時間を取得"""
        return TimeLog.get_total_hours_by_task(self.id)

    def is_assignee(self, user_id: int) -> bool:
        """指定されたユーザーが担当者かどうかを判定"""
        return self.user_id == user_id

    def is_creator(self, user_id: int) -> bool:
        """指定されたユーザーが作成者かどうかを判定"""
        return self.created_by == user_id

    def to_dict(self) -> Dict:
        """Convert task to dictionary"""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": str(self.status),
            "status_id": self.status_id,
            "status_label": self.status_label,
            "priority": self.priority,
            "estimated_hours": self.estimated_hours,
            "total_logged_hours": self.total_logged_hours,
            "user_id": self.user_id,
            "user": self.user.to_dict() if self.user else None,
            "project_id": self.project_id,
            "created_by": self.created_by,
            "creator": self.creator.to_dict() if self.creator else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @staticmethod
    def get_tasks_by_status(project_id: int) -> Dict[str, List]:
        """ステータス別にタスクを取得"""
        tasks = Task.query.filter_by(project_id=project_id).all()
        result: Dict[str, List] = {status.value: [] for status in TaskStatus}

        for task in tasks:
            result[task.status_id].append(task.to_dict())

        return result

    @property
    def status_id(self) -> str:
        """タスクのステータスIDを取得する"""
        return self.status.value

    @status_id.setter
    def status_id(self, id_value: str) -> None:
        """タスクのステータスをIDで設定する"""
        if isinstance(id_value, str):
            for status in TaskStatus:
                if status.value == id_value:
                    self.status = status
                    return
            valid_values = [status.value for status in TaskStatus]
            raise ValueError(
                f"Invalid status value: {id_value}. "
                f"Valid values are: {valid_values}"
            )
        else:
            raise TypeError(
                f"status_id must be a string, got {type(id_value).__name__}"
            )

    def start_work(self) -> bool:
        """タスク作業を開始する"""
        from datetime import datetime

        # 既に開始している場合
        start_at = getattr(self, "start_at", None)
        if start_at is not None:
            return False
        self.start_at = datetime.utcnow()
        # ステータスを進行中に変更
        self.status_id = TaskStatus.IN_PROGRESS.value
        return True

    def stop_work(self) -> bool:
        """タスク作業を停止する"""
        from datetime import datetime

        # 開始していない場合
        start_at = getattr(self, "start_at", None)
        if start_at is None:
            return False
        # 作業時間を計算して追加
        time_spent = (datetime.utcnow() - start_at).total_seconds() / 60  # 分単位
        self.time_spent = getattr(self, "time_spent", 0) + time_spent
        self.start_at = None
        return True

    def complete(self) -> bool:
        """タスクを完了としてマークする"""
        self.status_id = TaskStatus.DONE.value
        return True

    @property
    def is_completed(self) -> bool:
        """タスクが完了しているかどうか"""
        return self.status_id == TaskStatus.DONE.value
