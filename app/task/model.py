from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Tuple

from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import validates

from app import db
from app.core.exceptions import ValidationError


class BaseEnum(Enum):
    @classmethod
    def choices(cls) -> List[Tuple[int, str]]:
        return [(item.value, item.label) for item in cls]

    @property
    def label(self) -> str:
        raise NotImplementedError

    @property
    def css_class(self) -> str:
        raise NotImplementedError


class TaskStatus(BaseEnum):
    NOT_STARTED = 1
    IN_PROGRESS = 2
    COMPLETED = 3

    @property
    def label(self) -> str:
        labels: Dict[TaskStatus, str] = {
            self.NOT_STARTED: "未着手",
            self.IN_PROGRESS: "進行中",
            self.COMPLETED: "完了",
        }
        return labels[self]

    @property
    def css_class(self) -> str:
        classes: Dict[TaskStatus, str] = {
            self.NOT_STARTED: "secondary",
            self.IN_PROGRESS: "primary",
            self.COMPLETED: "success",
        }
        return classes[self]


class TaskPriority(BaseEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3

    @property
    def label(self) -> str:
        labels: Dict[TaskPriority, str] = {
            self.LOW: "低",
            self.MEDIUM: "中",
            self.HIGH: "高",
        }
        return labels[self]

    @property
    def css_class(self) -> str:
        classes: Dict[TaskPriority, str] = {
            self.LOW: "success",
            self.MEDIUM: "warning",
            self.HIGH: "danger",
        }
        return classes[self]


class Task(db.Model):
    """タスクモデル"""

    __tablename__ = "task"

    # 選択肢の定義
    STATUS_CHOICES = TaskStatus.choices()
    PRIORITY_CHOICES = TaskPriority.choices()

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(128), nullable=False)
    content = db.Column(db.Text, nullable=True)
    status_id = db.Column(
        db.Integer, nullable=False, default=TaskStatus.NOT_STARTED.value, index=True
    )
    priority_id = db.Column(
        db.Integer, nullable=False, default=TaskPriority.MEDIUM.value, index=True
    )
    project_id = db.Column(
        db.Integer,
        db.ForeignKey("project.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    created_by = db.Column(
        db.Integer, db.ForeignKey("user.id", ondelete="SET NULL"), nullable=True
    )
    parent_id = db.Column(
        db.Integer, db.ForeignKey("task.id", ondelete="SET NULL"), nullable=True
    )
    depends_on_id = db.Column(
        db.Integer, db.ForeignKey("task.id", ondelete="SET NULL"), nullable=True
    )

    progress = db.Column(db.Integer, nullable=False, default=0)
    due_at = db.Column(db.DateTime, nullable=True, index=True)
    start_at = db.Column(db.DateTime, nullable=True)
    time = db.Column(db.Float, nullable=False, default=0.0)
    estimated_hours = db.Column(db.Float, nullable=False, default=0.0)
    actual_hours = db.Column(db.Float, nullable=False, default=0.0)
    is_template = db.Column(db.Boolean, nullable=False, default=False)
    template_name = db.Column(db.String(128), nullable=True)
    performance_index = db.Column(db.Float, nullable=False, default=1.0)
    last_activity_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relationships
    project = db.relationship("Project", back_populates="tasks")
    assignee = db.relationship(
        "User", foreign_keys=[user_id], back_populates="assigned_tasks"
    )
    creator = db.relationship(
        "User", foreign_keys=[created_by], back_populates="created_tasks"
    )
    parent = db.relationship(
        "Task",
        remote_side=[id],
        backref=db.backref("subtasks", lazy=True),
        foreign_keys=[parent_id],
    )
    depends_on = db.relationship(
        "Task",
        remote_side=[id],
        backref=db.backref("dependent_tasks", lazy=True),
        foreign_keys=[depends_on_id],
    )

    __table_args__ = (
        db.CheckConstraint(
            "progress >= 0 AND progress <= 100", name="check_progress_range"
        ),
        db.CheckConstraint(
            "estimated_hours >= 0", name="check_estimated_hours_positive"
        ),
        db.CheckConstraint("actual_hours >= 0", name="check_actual_hours_positive"),
    )

    @validates("title")
    def validate_title(self, key: str, title: str) -> str:
        if not title or len(title.strip()) == 0:
            raise ValidationError("タイトルは必須です")
        if len(title) > 128:
            raise ValidationError("タイトルは128文字以内で入力してください")
        return title.strip()

    @validates("progress")
    def validate_progress(self, key: str, value: int) -> int:
        if not isinstance(value, (int, float)) or value < 0 or value > 100:
            raise ValidationError("進捗は0から100の間で入力してください")
        return int(value)

    @validates("estimated_hours", "actual_hours")
    def validate_hours(self, key: str, value: float) -> float:
        if value < 0:
            raise ValidationError(f"{key}は0以上の値を入力してください")
        return value

    @hybrid_property
    def is_completed(self) -> bool:
        return self.status_id == TaskStatus.COMPLETED.value

    @hybrid_property
    def status(self) -> TaskStatus:
        return TaskStatus(self.status_id)

    @hybrid_property
    def priority(self) -> TaskPriority:
        return TaskPriority(self.priority_id)

    def __repr__(self) -> str:
        return f"Task('{self.title}', status='{self.status.label}')"

    def start_work(self) -> bool:
        """作業開始"""
        if self.start_at:
            return False
        self.start_at = datetime.utcnow()
        self.status_id = TaskStatus.IN_PROGRESS.value
        return True

    def stop_work(self) -> None:
        """作業終了"""
        if self.start_at:
            time_spent = (datetime.utcnow() - self.start_at).total_seconds() / 3600
            self.actual_hours += time_spent
            self.time = (self.time or 0) + time_spent
            self.start_at = None

    def can_start(self) -> bool:
        """タスクが開始可能かどうかを判定
        依存関係のあるタスクがすべて完了している場合にのみ開始可能
        """
        # 依存関係がなければ開始可能
        if not self.depends_on:
            return True

        # 依存関係のあるタスクが完了していなければ開始不可
        if self.depends_on and not self.depends_on.is_completed:
            return False

        return True
