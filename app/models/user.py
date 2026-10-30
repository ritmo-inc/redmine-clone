"""User model for authentication and user management."""

from datetime import datetime
from typing import Optional

from flask_login import UserMixin
from sqlalchemy.orm import Mapped, mapped_column, relationship
from werkzeug.security import check_password_hash, generate_password_hash

from app import Base, db


class User(UserMixin, Base):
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

    def __repr__(self) -> str:
        return f"User('{self.name}', '{self.email}')"
