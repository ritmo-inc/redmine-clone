"""Task model for the application."""

from datetime import datetime
from typing import TYPE_CHECKING, Dict, Optional

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app import db

if TYPE_CHECKING:
    from app.timelog.model import TimeLog


class Task(db.Model):
    """Task model definition"""

    __tablename__ = "task"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    title: Mapped[str] = mapped_column(db.String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(db.Text)
    status_id: Mapped[int] = mapped_column(db.Integer, default=1, nullable=False)
    priority_id: Mapped[int] = mapped_column(db.Integer, default=0)
    user_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="SET NULL")
    )
    project_id: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("project.id", ondelete="CASCADE"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    start_at: Mapped[Optional[datetime]] = mapped_column(db.DateTime, nullable=True)
    due_at: Mapped[Optional[datetime]] = mapped_column(db.DateTime, nullable=True)
    time_spent: Mapped[float] = mapped_column(db.Float, default=0)

    # Relationships
    user = relationship("User", foreign_keys=[user_id], back_populates="tasks")
    project = relationship("Project")

    def __repr__(self) -> str:
        return f"<Task {self.id} {self.title}>"

    @property
    def is_completed(self) -> bool:
        """タスクが完了しているかどうか"""
        return self.status_id == 3  # DONE

    _has_active_timer = False

    @property
    def has_active_timer(self) -> bool:
        """タスクがアクティブなタイマーを持っているかどうか"""
        from app.timelog.model import TimeLog

        if hasattr(self, "_has_active_timer_cached"):
            return self._has_active_timer
        return (
            TimeLog.query.filter_by(task_id=self.id, is_running=True).first()
            is not None
        )

    @has_active_timer.setter
    def has_active_timer(self, value: bool) -> None:
        """タスクのアクティブなタイマー状態を設定"""
        self._has_active_timer = value
        self._has_active_timer_cached = True

    @property
    def active_timer(self) -> Optional["TimeLog"]:
        """タスクのアクティブなタイマーを取得"""
        from app.timelog.model import TimeLog

        timer: Optional["TimeLog"] = TimeLog.query.filter_by(
            task_id=self.id, is_running=True
        ).first()
        return timer

    def to_dict(self) -> Dict:
        """Convert task to dictionary"""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status_id": self.status_id,
            "priority_id": self.priority_id,
            "user_id": self.user_id,
            "project_id": self.project_id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "due_at": self.due_at.isoformat() if self.due_at else None,
            "has_active_timer": self.has_active_timer,
        }
