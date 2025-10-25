"""User model for authentication and user management."""

from datetime import datetime
from typing import Optional

from flask_login import UserMixin
from sqlalchemy.orm import Mapped, mapped_column, relationship
from werkzeug.security import check_password_hash, generate_password_hash

from app import db


class User(UserMixin, db.Model):  # type: ignore[name-defined]
    """ユーザーモデル - 認証とプロフィール管理"""

    __tablename__ = "user"

    # 基本フィールド
    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    name: Mapped[str] = mapped_column(db.String(120), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(db.String(120), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(db.String(255), nullable=False)

    # プロファイル情報
    display_name: Mapped[Optional[str]] = mapped_column(db.String(120), nullable=True)
    department: Mapped[Optional[str]] = mapped_column(db.String(120), nullable=True)
    profile_bio: Mapped[Optional[str]] = mapped_column(db.Text, nullable=True)

    # 権限・状態
    is_admin: Mapped[bool] = mapped_column(db.Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(db.Boolean, default=True)

    # 実行中タスク
    run_task_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("task.id", ondelete="SET NULL"), nullable=True
    )

    # タイムスタンプ
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # リレーションシップ
    tasks = relationship(
        "Task", foreign_keys="Task.user_id", lazy=True, back_populates="user"
    )
    assigned_tasks = relationship(
        "Task", foreign_keys="Task.assignee_id", lazy=True, back_populates="assignee"
    )
    created_tasks = relationship(
        "Task", foreign_keys="Task.created_by", lazy=True, back_populates="creator"
    )
    running_task = relationship(
        "Task", foreign_keys=[run_task_id], lazy=True, uselist=False
    )
    created_projects = relationship(
        "Project",
        foreign_keys="Project.created_by",
        lazy=True,
        back_populates="creator",
    )
    notifications = relationship(
        "Notification",
        back_populates="user",
        lazy=True,
        order_by="desc(Notification.created_at)"
    )
    notification_settings = relationship(
        "NotificationSettings",
        back_populates="user",
        uselist=False
    )

    # コメント関連のリレーションシップ
    comments = relationship("Comment", back_populates="user", lazy="dynamic")

    # プロジェクトメンバーシップ（多対多関係）
    member_projects = relationship(
        "Project",
        secondary="project_members",
        lazy="dynamic",
        back_populates="members",
    )

    def set_password(self, password: str) -> None:
        """パスワードをハッシュ化して設定"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """パスワードが正しいかチェック"""
        return check_password_hash(self.password_hash, password)

    def update_login_info(self) -> None:
        """ログイン情報を更新"""
        # 後で実装予定
        pass

    @property
    def display_name_or_name(self) -> str:
        """表示名を返す。display_nameがあればそれを、なければnameを返す"""
        return self.display_name or self.name

    @property
    def avatar_color(self) -> str:
        """アバターの背景色"""
        colors = [
            "#e74c3c",
            "#3498db",
            "#2ecc71",
            "#f39c12",
            "#9b59b6",
            "#1abc9c",
            "#34495e",
            "#e67e22",
            "#95a5a6",
            "#f1c40f",
        ]
        return colors[self.id % len(colors)] if self.id else colors[0]

    @property
    def active_tasks(self):
        """未完了のタスク一覧を取得"""
        return [task for task in self.assigned_tasks if task.status != "done"]

    @property
    def total_hours_logged(self) -> float:
        """記録された総作業時間を取得（簡素化版）"""
        # 学習向けに簡素化：時間ログ機能は除外
        return 0.0

    def __repr__(self) -> str:
        return f"User('{self.name}', '{self.email}')"

    def to_dict(self) -> dict:
        """Convert user to dictionary for API responses"""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "department": self.department,
            "display_name": self.display_name,
            "is_admin": self.is_admin,
            "is_active": self.is_active,
            "run_task_id": self.run_task_id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
