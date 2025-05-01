"""Time log model for tracking task work time"""

from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, Optional

from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy import func
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app import db
from app.core.exceptions import ValidationError


class ActivityType(str, Enum):
    DEVELOPMENT = "development"
    MEETING = "meeting"
    OTHER = "other"  # その他の活動はこのカテゴリにまとめる
    # DESIGN = "design"  # 削除
    # TESTING = "testing"  # 削除
    # DOCUMENTATION = "documentation"  # 削除

    @property
    def label(self) -> str:
        return {
            self.DEVELOPMENT: "開発",
            self.MEETING: "ミーティング",
            self.OTHER: "その他",
            # self.DESIGN: "設計",  # 削除
            # self.TESTING: "テスト",  # 削除
            # self.DOCUMENTATION: "ドキュメント作成",  # 削除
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
    activity_type: Mapped[ActivityType] = mapped_column(
        SQLAlchemyEnum(ActivityType), nullable=False, default=ActivityType.DEVELOPMENT
    )
    comment: Mapped[Optional[str]] = mapped_column(db.Text)
    started_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # リレーションシップ
    task = relationship("Task", backref=db.backref("time_logs", lazy=True))
    user = relationship("User", backref=db.backref("time_logs", lazy=True))

    # バリデーション
    @validates("hours")
    def validate_hours(self, key: str, value: float) -> float:
        """作業時間が有効か検証する"""
        if value is None or value < 0:
            raise ValidationError("作業時間は0以上の値を入力してください")
        if value > 24:
            raise ValidationError("作業時間は24時間以内で入力してください")
        return value

    @validates("comment")
    def validate_comment(self, key: str, value: Optional[str]) -> Optional[str]:
        """コメントの長さを検証する"""
        if value and len(value) > 1000:
            raise ValidationError("コメントは1000文字以内で入力してください")
        return value

    def __repr__(self) -> str:
        return f"<TimeLog {self.id}: {self.hours}h on Task {self.task_id}>"

    @property
    def activity_label(self) -> str:
        """作業種別のラベルを取得"""
        return ActivityType(self.activity_type).label
        
    @property
    def start_percent(self) -> float:
        """開始時間のパーセンテージを計算（24時間を100%とする）"""
        if not self.started_at:
            return 0.0
        hours = self.started_at.hour
        minutes = self.started_at.minute
        return (hours * 60 + minutes) / (24 * 60) * 100
        
    @property
    def duration_percent(self) -> float:
        """作業時間の長さをパーセンテージで計算（24時間を100%とする）"""
        if not self.hours:
            return 0.0
        return (self.hours * 60) / (24 * 60) * 100
        
    @property
    def end_at(self) -> datetime:
        """終了時間を計算"""
        if not self.started_at or not self.hours:
            return self.started_at
        hours_whole = int(self.hours)
        minutes = int((self.hours - hours_whole) * 60)
        return self.started_at + timedelta(hours=hours_whole, minutes=minutes)
        
    def get_bar_style(self) -> str:
        """バーのスタイル（位置と幅）を計算"""
        width = 20
        
        start_time = self.started_at.hour * width
        start_time += self.started_at.minute * width / 60
        
        duration = self.hours * width
        
        return f"style=\"left:{start_time}px; width:{duration}px;\""

    def to_dict(self) -> Dict[str, object]:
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
            "start_percent": self.start_percent,
            "duration_percent": self.duration_percent,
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
