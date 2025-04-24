from datetime import datetime
from typing import TYPE_CHECKING, Any, List, Optional, TypeVar, cast

from flask import current_app
from flask_login import UserMixin
from sqlalchemy.orm import Mapped, mapped_column, relationship
from werkzeug.security import check_password_hash, generate_password_hash

from app import db, login_manager

# 型チェック時のみインポートする
if TYPE_CHECKING:
    from sqlalchemy.orm.dynamic import AppenderQuery

    from app.project.model import Project

# 型変数を定義
T = TypeVar("T")


@login_manager.user_loader
def load_user(user_id: str) -> Optional["User"]:
    """ユーザーをロードする関数"""
    return db.session.get(User, int(user_id))


class User(UserMixin, db.Model):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    name: Mapped[str] = mapped_column(db.String(120), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(db.String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(
        db.String(255), nullable=False
    )  # 長さを255に変更
    department: Mapped[Optional[str]] = mapped_column(
        db.String(120), nullable=True
    )  # 部署フィールドを追加
    is_admin: Mapped[bool] = mapped_column(db.Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(db.Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # リレーションシップ
    tasks = relationship(
        "Task", foreign_keys="Task.user_id", lazy=True, back_populates="assignee"
    )
    created_tasks = relationship(
        "Task", foreign_keys="Task.created_by", lazy=True, back_populates="creator"
    )
    # member_projectsはProject.membersのbackrefで定義されているため、ここでは明示しない
    # SQLAlchemyの動的関係として存在する
    if TYPE_CHECKING:
        member_projects: (
            "AppenderQuery[Project]"  # SQLAlchemyのdynamicリレーションシップ
        )

    # アクティビティリレーションシップ
    activities = db.relationship(
        "Activity", backref="user", lazy="dynamic", order_by="desc(Activity.created_at)"
    )

    def set_password(self, password: str) -> None:
        """パスワードをハッシュ化して設定"""
        self.password = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """パスワードが正しいかチェック"""
        return check_password_hash(self.password, password)

    def has_permission(
        self, permission: str, project: Optional["Project"] = None
    ) -> bool:
        """ユーザーが指定された権限を持っているかチェック

        Args:
            permission (str): チェックする権限名
            project (Project, optional): プロジェクト固有の権限をチェックする場合のプロジェクト

        Returns:
            bool: 権限を持っている場合はTrue、そうでない場合はFalse
        """
        # 管理者は全ての権限を持つ
        if self.is_admin:
            return True

        if project is not None:
            if permission == "edit_project" or permission == "delete_project":
                if project.created_by == self.id:
                    return True
                return False

        # 一般ユーザーの権限マッピング
        user_permissions = {
            # プロジェクト関連
            "create_project": True,  # すべてのユーザーがプロジェクトを作成可能
            "edit_project": False,  # プロジェクト作成者のみが編集可能（上で確認）
            "delete_project": False,  # プロジェクト作成者のみが削除可能（上で確認）
            # タスク関連
            "create_task": True,  # すべてのユーザーがタスクを作成可能
            "edit_task": False,  # タスク作成者または割当先ユーザーのみ（ルートで確認）
            "delete_task": False,  # タスク作成者のみ（ルートで確認）
            # レポート関連
            "view_reports": False,  # 管理者のみがレポートを閲覧可能
            # ユーザー管理関連
            "manage_users": False,  # 管理者のみがユーザーを管理可能
        }

        return user_permissions.get(permission, False)

    # def can_edit_project(self, project: "Project") -> bool:
    #     """ユーザーが指定されたプロジェクトを編集できるかチェック
    #
    #     Args:
    #         project: 編集権限をチェックするプロジェクト
    #
    #     Returns:
    #         bool: 編集権限がある場合はTrue
    #     """
    #     # 管理者は全てのプロジェクトを編集可能
    #     if self.is_admin:
    #         return True
    #
    #     # プロジェクト作成者は編集可能
    #     if project.created_by == self.id:
    #         return True
    #
    #     # それ以外のユーザーは編集不可
    #     return False
    #
    # def can_delete_project(self, project: "Project") -> bool:
    #     """ユーザーが指定されたプロジェクトを削除できるかチェック
    #
    #     Args:
    #         project: 削除権限をチェックするプロジェクト
    #
    #     Returns:
    #         bool: 削除権限がある場合はTrue
    #     """
    #     # 管理者は全てのプロジェクトを削除可能
    #     if self.is_admin:
    #         return True
    #
    #     # プロジェクト作成者は削除可能
    #     if project.created_by == self.id:
    #         return True
    #
    #     # それ以外のユーザーは削除不可
    #     return False

    @property
    def active_tasks(self) -> List[Any]:
        """未完了のタスク一覧"""
        try:
            tasks = list(self.tasks)
            return [task for task in tasks if not task.is_completed]
        except (TypeError, AttributeError):
            return []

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

    @property
    def recent_activities(self) -> List["Activity"]:
        """最新の10件の活動を返す"""
        try:
            # activitiesは動的に取得されるため、limit(10).all()を使用
            activities = self.activities.limit(10).all()
            return cast(List["Activity"], activities)
        except (TypeError, AttributeError):
            current_app.logger.error("ユーザーの活動取得中にエラーが発生しました")
            return []

    def __repr__(self) -> str:
        return f"User('{self.name}', '{self.email}')"


class Activity(db.Model):
    """ユーザーの活動履歴を記録するモデル"""

    __tablename__ = "activity"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("user.id"), nullable=False
    )
    action_type: Mapped[str] = mapped_column(
        db.String(50), nullable=False
    )  # 'task_created', 'task_completed' など
    description: Mapped[str] = mapped_column(db.String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )

    def __repr__(self) -> str:
        return f"Activity('{self.action_type}', '{self.description}')"
