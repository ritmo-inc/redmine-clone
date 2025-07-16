from datetime import datetime
from typing import Optional

from sqlalchemy import Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app import db
from app.core.exceptions import ValidationError


class ActivityType(str, Enum):
    development = "development"
    testing = "testing"
    documentation = "documentation"
    meeting = "meeting"
    other = "other"

    @property
    def label(self) -> str:
        labels = {
            "development": "開発",
            "testing": "テスト",
            "documentation": "ドキュメント作成",
            "meeting": "ミーティング",
            "other": "その他",
        }
        return labels.get(self.value, "不明")


class TimeLog(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    task_id: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("task.id"), nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("user.id"), nullable=False
    )
    hours: Mapped[float] = mapped_column(db.Float, nullable=False)
    activity_type: Mapped[str] = mapped_column(db.Enum(ActivityType), nullable=False)
    comment: Mapped[Optional[str]] = mapped_column(db.Text, nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(db.DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    task = relationship("Task", backref=db.backref("time_logs", lazy=True))
    user = relationship("User", backref=db.backref("time_logs", lazy=True))

    @validates("hours")
    def validate_hours(self, key: str, value: float) -> float:
        if value is None or value < 0:
            raise ValidationError("作業時間は0以上の値を入力してください")
        if value > 24:
            raise ValidationError("作業時間は24時間以内で入力してください")
        return value

    @validates("comment")
    def validate_comment(self, key: str, value: Optional[str]) -> Optional[str]:
        if value and len(value) > 1000:
            raise ValidationError("コメントは1000文字以内で入力してください")
        return value

    def __repr__(self) -> str:
        return f"<TimeLog {self.id}: {self.hours}h on Task {self.task_id}>"

    @property
    def activity_label(self) -> str:
        return self.activity_type.label if self.activity_type else ""
