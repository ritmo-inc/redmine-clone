"""ユーザー関連のサービスレイヤー

ユーザーのビジネスロジックを提供します。
"""

from typing import Any, List, Optional, cast

from flask import current_app
from werkzeug.security import check_password_hash, generate_password_hash

from app import db
from app.core.exceptions import ResourceNotFoundError
from app.core.service import BaseService
from app.project.model import Project, project_members
from app.user.model import User


class UserService(BaseService):
    """ユーザー関連のサービス"""

    model_class = User

    @classmethod
    def authenticate(cls, email: str, password: str) -> Optional[User]:
        """ユーザー認証

        Args:
            email: メールアドレス
            password: パスワード

        Returns:
            認証されたユーザー、認証失敗時はNone
        """
        user: Optional[User] = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            return user
        return None

    @classmethod
    def create_user(
        cls,
        name: str,
        email: str,
        password: str,
        department: Optional[str] = None,
        is_admin: bool = False,
    ) -> User:
        """ユーザーを作成

        Args:
            name: ユーザー名
            email: メールアドレス
            password: パスワード
            department: 部署
            is_admin: 管理者かどうか

        Returns:
            作成されたユーザー
        """
        user = User(name=name, email=email, department=department, is_admin=is_admin)
        user.password = generate_password_hash(password)

        db.session.add(user)
        db.session.commit()
        return user

    @classmethod
    def get_user_projects(cls, user_id: int) -> List[Project]:
        """ユーザーが参加しているプロジェクトを取得

        Args:
            user_id: ユーザーID

        Returns:
            プロジェクトのリスト
        """
        user = cls.get_by_id(user_id)

        if user.is_admin:
            return cast(List[Project], Project.query.all())

        return cast(
            List[Project],
            Project.query.join(project_members)
            .filter(project_members.c.user_id == user_id)
            .all(),
        )

    @classmethod
    def has_permission(cls, user_id: int, permission: str) -> bool:
        """ユーザーが指定された権限を持っているかチェック

        Args:
            user_id: ユーザーID
            permission: チェックする権限名

        Returns:
            権限を持っている場合はTrue
        """
        user = cls.get_by_id(user_id)

        if user.is_admin:
            return True

        user_permissions = {
            "create_project": True,  # すべてのユーザーがプロジェクトを作成可能
            "edit_project": False,  # プロジェクト作成者のみが編集可能（ProjectServiceで確認）
            "delete_project": False,  # プロジェクト作成者のみが削除可能（ProjectServiceで確認）
            "create_task": True,  # すべてのユーザーがタスクを作成可能
            "edit_task": False,  # タスク作成者または割当先ユーザーのみ（TaskServiceで確認）
            "delete_task": False,  # タスク作成者のみ（TaskServiceで確認）
            "view_reports": False,  # 管理者のみがレポートを閲覧可能
            "manage_users": False,  # 管理者のみがユーザーを管理可能
        }

        return user_permissions.get(permission, False)

    @classmethod
    def can_edit_project(cls, user_id: int, project_id: int) -> bool:
        """ユーザーが指定されたプロジェクトを編集できるかチェック

        Args:
            user_id: ユーザーID
            project_id: プロジェクトID

        Returns:
            編集権限がある場合はTrue
        """
        user = cls.get_by_id(user_id)
        project = Project.query.get(project_id)

        if not project:
            raise ResourceNotFoundError(f"Project with id {project_id} not found")

        if user.is_admin:
            return True

        if project.created_by == user_id:
            return True

        return False

    @classmethod
    def get_active_tasks(cls, user_id: int) -> List[Any]:
        """ユーザーの未完了タスク一覧を取得

        Args:
            user_id: ユーザーID

        Returns:
            未完了タスクのリスト
        """
        user = cls.get_by_id(user_id)
        try:
            tasks = list(user.tasks)
            return [task for task in tasks if not task.is_completed]
        except (TypeError, AttributeError):
            current_app.logger.error("ユーザーのタスク取得中にエラーが発生しました")
            return []

    @classmethod
    def get_completed_tasks(cls, user_id: int) -> List[Any]:
        """ユーザーの完了済みタスク一覧を取得

        Args:
            user_id: ユーザーID

        Returns:
            完了済みタスクのリスト
        """
        user = cls.get_by_id(user_id)
        try:
            tasks = list(user.tasks)
            return [task for task in tasks if task.is_completed]
        except (TypeError, AttributeError):
            current_app.logger.error("ユーザーのタスク取得中にエラーが発生しました")
            return []

    @classmethod
    def get_all_active_users(cls) -> List[User]:
        """アクティブなユーザー一覧を取得

        Returns:
            アクティブなユーザーのリスト
        """
        return cast(List[User], User.query.filter_by(is_active=True).all())
