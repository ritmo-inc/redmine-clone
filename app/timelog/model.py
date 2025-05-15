"""Time log model for tracking task work time"""

from datetime import datetime
from enum import Enum
from typing import Dict, Optional

from sqlalchemy import func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app import db


class ActivityType(str, Enum):
    """作業種別の列挙型"""

    DEVELOPMENT = "development"
    DESIGN = "design"
    TESTING = "testing"
    MEETING = "meeting"
    DOCUMENTATION = "documentation"
    OTHER = "other"

    @property
    def label(self) -> str:
        """作業種別のラベル"""
        return {
            self.DEVELOPMENT: "開発",
            self.DESIGN: "設計",
            self.TESTING: "テスト",
            self.MEETING: "会議",
            self.DOCUMENTATION: "ドキュメント",
            self.OTHER: "その他",
        }[self]


class TimeLog(db.Model):
    """Time log model for tracking work time on tasks"""

    __tablename__ = "time_log"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    task_id: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("task.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False
    )
    hours: Mapped[float] = mapped_column(db.Float, nullable=False)
    comment: Mapped[Optional[str]] = mapped_column(db.Text)
    activity_type: Mapped[ActivityType] = mapped_column(
        db.String(20), nullable=False, default=ActivityType.OTHER
    )
    started_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )
    is_running: Mapped[bool] = mapped_column(db.Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # リレーションシップ
    task = relationship("Task", backref=db.backref("time_logs", lazy=True))
    user = relationship("User", backref=db.backref("time_logs", lazy=True))

    def __repr__(self) -> str:
        return f"<TimeLog {self.id}: {self.hours}h on Task {self.task_id}>"

    def to_dict(self) -> Dict[str, object]:
        """TimeLogオブジェクトを辞書に変換"""
        return {
            "id": self.id,
            "task_id": self.task_id,
            "user_id": self.user_id,
            "hours": self.hours,
            "comment": self.comment,
            "activity_type": (
                self.activity_type.value
                if self.activity_type
                else ActivityType.OTHER.value
            ),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "is_running": self.is_running,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @staticmethod
    def get_total_hours_by_task(task_id: int) -> float:
        """タスクごとの合計作業時間を取得"""
        result: Optional[float] = (
            db.session.query(func.sum(TimeLog.hours))
            .filter_by(task_id=task_id)
            .scalar()
        )
        return result or 0.0
