"""User model."""

from datetime import datetime
from typing import TYPE_CHECKING, Any, List, Optional, TypeVar

from flask_login import UserMixin
from sqlalchemy.orm import Mapped, mapped_column, relationship
from werkzeug.security import check_password_hash, generate_password_hash

from app import db

# 型チェック時のみインポートする
if TYPE_CHECKING:
    from sqlalchemy.orm.dynamic import AppenderQuery  # noqa: F401

    from app.models.project import Project  # noqa: F401

# 型変数を定義
T = TypeVar("T")


class User(UserMixin, db.Model):  # type: ignore
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    name: Mapped[str] = mapped_column(db.String(120), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(db.String(120), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(
        db.String(255), nullable=False
    )  # パスワードハッシュ
    department: Mapped[Optional[str]] = mapped_column(
        db.String(120), nullable=True
    )  # 部署フィールドを追加
    is_admin: Mapped[bool] = mapped_column(db.Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(db.Boolean, default=True)
    run_task_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("task.id", ondelete="SET NULL"), nullable=True
    )  # 現在実行中のタスクID
    display_name: Mapped[Optional[str]] = mapped_column(
        db.String(120), nullable=True
    )  # 表示名
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # リレーションシップ（他のテーブルとの関係を定義）
    # Taskテーブルとの関係：ユーザーが作成・担当・実行するタスク
    tasks = relationship(
        "Task", foreign_keys="Task.user_id", lazy=True, back_populates="user"
    )
    assigned_tasks = relationship(
        "Task", foreign_keys="Task.assignee_id", lazy=True, back_populates="assignee"
    )
    created_tasks = relationship(
        "Task", foreign_keys="Task.created_by", lazy=True, back_populates="creator"
    )
    
    # Projectテーブルとの関係：ユーザーが作成・参加するプロジェクト
    created_projects = relationship(
        "Project",
        foreign_keys="Project.created_by",
        lazy=True,
        back_populates="creator",
    )
    running_task = relationship(
        "Task", foreign_keys="User.run_task_id", lazy=True, uselist=False
    )
    member_projects = relationship(
        "Project",
        secondary="project_members",
        lazy="subquery",
        back_populates="members",
        overlaps="projects",
    )

    # コメントと添付ファイルとの関係
    task_comments = relationship(
        "TaskComment", back_populates="user", cascade="all, delete-orphan"
    )
    task_attachments = relationship(
        "TaskAttachment", back_populates="user", cascade="all, delete-orphan"
    )

    # ユーザープロファイル関連
    profile_bio: Mapped[Optional[str]] = mapped_column(
        db.Text, nullable=True
    )  # 自己紹介
    profile_skills: Mapped[Optional[str]] = mapped_column(
        db.Text, nullable=True
    )  # スキル（JSON形式で保存）
    profile_avatar_filename: Mapped[Optional[str]] = mapped_column(
        db.String(255), nullable=True
    )  # アバター画像ファイル名
    last_login_at: Mapped[Optional[datetime]] = mapped_column(
        db.DateTime, nullable=True
    )  # 最終ログイン日時
    login_count: Mapped[int] = mapped_column(db.Integer, default=0)  # ログイン回数

    # 通知設定
    email_notifications: Mapped[bool] = mapped_column(
        db.Boolean, default=True
    )  # メール通知の有効/無効
    task_notifications: Mapped[bool] = mapped_column(
        db.Boolean, default=True
    )  # タスク通知の有効/無効
    comment_notifications: Mapped[bool] = mapped_column(
        db.Boolean, default=True
    )  # コメント通知の有効/無効

    def set_password(self, password: str) -> None:
        """パスワードをハッシュ化して設定"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """パスワードが正しいかチェック"""
        return check_password_hash(self.password_hash, password)

    @property
    def active_tasks(self) -> List[Any]:
        """未完了のタスク一覧"""
        try:
            tasks = list(self.tasks)
            return [task for task in tasks if not task.is_completed]
        except (TypeError, AttributeError):
            return []

    @property
    def avatar_url(self) -> Optional[str]:
        """アバターURL (現在は未実装)"""
        return None

    @property
    def avatar_color(self) -> str:
        """アバターの背景色"""
        colors = ["primary", "secondary", "success", "danger", "warning", "info"]
        return colors[self.id % len(colors)]

    @property
    def completed_tasks(self) -> List[Any]:
        """完了済みのタスク一覧"""
        try:
            tasks = list(self.tasks)
            return [task for task in tasks if task.is_completed]
        except (TypeError, AttributeError):
            return []

    @property
    def projects_list(self) -> List[Any]:
        """参加プロジェクト一覧"""
        try:
            # dynamicローダーを使用しているため、all()で実体化
            return list(self.member_projects.all())
        except (TypeError, AttributeError):
            return []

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

    def update_login_info(self) -> None:
        """ログイン情報を更新"""
        self.last_login_at = datetime.utcnow()
        self.login_count += 1

    def get_skills_list(self) -> List[str]:
        """スキルリストを取得（JSON文字列から変換）"""
        if self.profile_skills:
            try:
                import json

                return json.loads(self.profile_skills)
            except (json.JSONDecodeError, TypeError):
                return []
        return []

    def set_skills_list(self, skills: List[str]) -> None:
        """スキルリストを設定（JSON文字列に変換）"""
        import json

        self.profile_skills = json.dumps(skills, ensure_ascii=False)

    @property
    def full_name(self) -> str:
        """表示名または名前を返す"""
        return self.display_name or self.name

    @property
    def activity_summary(self) -> dict:
        """ユーザーのアクティビティサマリー"""
        from app.models.task_comment import TaskComment

        return {
            "total_tasks": len(self.tasks),
            "completed_tasks": len(self.completed_tasks),
            "active_tasks": len(self.active_tasks),
            "total_comments": TaskComment.query.filter_by(user_id=self.id).count(),
            "projects_count": len(self.projects_list),
            "login_count": self.login_count,
            "last_login": self.last_login_at,
        }
