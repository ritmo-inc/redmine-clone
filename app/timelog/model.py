"""Time log model for tracking task work time"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional

from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy import func

from app import db


class ActivityType(str, Enum):
    DEVELOPMENT = "development"
    DESIGN = "design"
    TESTING = "testing"
    DOCUMENTATION = "documentation"
    MEETING = "meeting"
    OTHER = "other"

    @property
    def label(self) -> str:
        return {
            self.DEVELOPMENT: "開発",
            self.DESIGN: "設計",
            self.TESTING: "テスト",
            self.DOCUMENTATION: "ドキュメント作成",
            self.MEETING: "ミーティング",
            self.OTHER: "その他",
        }[self]


class TimeLog(db.Model):
    """Time log model for tracking work time on tasks"""

    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(
        db.Integer, db.ForeignKey("task.id", ondelete="CASCADE"), nullable=False
    )
    user_id = db.Column(
        db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False
    )
    hours = db.Column(db.Float, nullable=False)
    activity_type = db.Column(
        SQLAlchemyEnum(ActivityType), nullable=False, default=ActivityType.DEVELOPMENT
    )
    comment = db.Column(db.Text)
    started_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # リレーションシップ
    task = db.relationship("Task", backref=db.backref("time_logs", lazy=True))
    user = db.relationship("User", backref=db.backref("time_logs", lazy=True))

    def __repr__(self):
        return f"<TimeLog {self.id}: {self.hours}h on Task {self.task_id}>"

    @property
    def activity_label(self) -> str:
        """作業種別のラベルを取得"""
        return ActivityType(self.activity_type).label

    def to_dict(self) -> Dict[str, Any]:
        """TimeLogオブジェクトを辞書に変換"""
        return {
            "id": self.id,
            "task_id": self.task_id,
            "user_id": self.user_id,
            "hours": self.hours,
            "activity_type": self.activity_type,
            "activity_label": self.activity_label,
            "comment": self.comment,
            "started_at": self.started_at.isoformat() if self.started_at else None,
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

    @staticmethod
    def get_total_hours_by_user(user_id: int) -> float:
        """ユーザーごとの合計作業時間を取得"""
        result: Optional[float] = (
            db.session.query(func.sum(TimeLog.hours))
            .filter_by(user_id=user_id)
            .scalar()
        )
        return result or 0.0
