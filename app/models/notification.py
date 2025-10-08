"""Notification models for user notifications and settings."""

from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app import db


class Notification(db.Model):  # type: ignore[name-defined]
    """通知モデル - ユーザーへの通知を管理"""

    __tablename__ = "notification"

    # 基本フィールド
    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False
    )

    # 通知内容
    title: Mapped[str] = mapped_column(db.String(200), nullable=False)
    message: Mapped[str] = mapped_column(db.Text, nullable=False)
    notification_type: Mapped[str] = mapped_column(db.String(50), nullable=False)

    # 関連オブジェクト（オプション）
    task_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("task.id", ondelete="CASCADE"), nullable=True
    )
    project_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("project.id", ondelete="CASCADE"), nullable=True
    )
    comment_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("comments.id", ondelete="CASCADE"), nullable=True
    )

    # 状態
    is_read: Mapped[bool] = mapped_column(db.Boolean, default=False)
    priority: Mapped[str] = mapped_column(db.String(20), default="normal")  # low, normal, high

    # タイムスタンプ
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )
    read_at: Mapped[Optional[datetime]] = mapped_column(
        db.DateTime, nullable=True
    )

    # リレーションシップ
    user = relationship("User", back_populates="notifications")
    task = relationship("Task", backref="notifications")
    project = relationship("Project", backref="notifications")
    comment = relationship("Comment", backref="notifications")

    def mark_as_read(self):
        """通知を既読にする"""
        self.is_read = True
        self.read_at = datetime.utcnow()
        db.session.commit()

    def get_icon_class(self):
        """通知タイプに応じたアイコンクラスを返す"""
        icons = {
            "task_assigned": "fas fa-user-plus",
            "task_updated": "fas fa-edit",
            "task_deadline": "fas fa-clock",
            "task_completed": "fas fa-check-circle",
            "comment_added": "fas fa-comment",
            "project_assigned": "fas fa-folder-plus",
            "system": "fas fa-cog",
        }
        return icons.get(self.notification_type, "fas fa-bell")

    def get_color_class(self):
        """優先度に応じた色クラスを返す"""
        colors = {
            "low": "info",
            "normal": "primary",
            "high": "warning",
        }
        return colors.get(self.priority, "primary")

    def __repr__(self):
        return f"<Notification {self.id}: {self.title}>"


class NotificationSettings(db.Model):  # type: ignore[name-defined]
    """通知設定モデル - ユーザーごとの通知設定"""

    __tablename__ = "notification_settings"

    # 基本フィールド
    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False, unique=True
    )

    # 通知設定（各種イベント）
    task_assigned: Mapped[bool] = mapped_column(db.Boolean, default=True)
    task_updated: Mapped[bool] = mapped_column(db.Boolean, default=True)
    task_deadline: Mapped[bool] = mapped_column(db.Boolean, default=True)
    task_completed: Mapped[bool] = mapped_column(db.Boolean, default=False)
    comment_added: Mapped[bool] = mapped_column(db.Boolean, default=True)
    project_assigned: Mapped[bool] = mapped_column(db.Boolean, default=True)

    # 通知方法
    browser_notifications: Mapped[bool] = mapped_column(db.Boolean, default=True)
    email_notifications: Mapped[bool] = mapped_column(db.Boolean, default=False)

    # 期限アラート設定
    deadline_alert_days: Mapped[int] = mapped_column(db.Integer, default=1)  # 何日前に通知するか

    # タイムスタンプ
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # リレーションシップ
    user = relationship("User", back_populates="notification_settings")

    @classmethod
    def get_or_create_for_user(cls, user_id: int):
        """ユーザーの設定を取得または作成"""
        settings = cls.query.filter_by(user_id=user_id).first()
        if not settings:
            settings = cls(user_id=user_id)
            db.session.add(settings)
            db.session.commit()
        return settings

    def __repr__(self):
        return f"<NotificationSettings for user {self.user_id}>"