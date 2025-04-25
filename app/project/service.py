"""プロジェクト関連のサービスレイヤー

プロジェクトのビジネスロジックを提供します。
"""

from typing import Dict, List, Optional, Union, cast

from flask import session

from app import db
from app.core.exceptions import PermissionDeniedError, ResourceNotFoundError
from app.core.service import BaseService
from app.project.model import Project, project_members
from app.task.model import Task
from app.user.model import User


class ProjectService(BaseService):
    """プロジェクト関連のサービス"""

    model_class = Project

    @classmethod
    def get_projects_for_user(cls, user_id: int) -> List[Project]:
        """ユーザーが参加しているプロジェクトを取得

        Args:
            user_id: ユーザーID

        Returns:
            プロジェクトのリスト
        """
        from app.user.model import User
        
        user = User.query.get(user_id)
        if user and user.is_admin:
            return cast(List[Project], Project.query.all())

        return cast(
            List[Project],
            Project.query.join(project_members)
            .filter(project_members.c.user_id == user_id)
            .all(),
        )

    @classmethod
    def check_user_access(cls, project_id: int, user_id: int) -> bool:
        """ユーザーがプロジェクトにアクセスできるか確認

        Args:
            project_id: プロジェクトID
            user_id: ユーザーID

        Returns:
            アクセス可能かどうか
        """
        from app.user.model import User
        
        user = User.query.get(user_id)
        if user and user.is_admin:
            return True

        result = (
            db.session.query(project_members)
            .filter(
                project_members.c.project_id == project_id,
                project_members.c.user_id == user_id,
            )
            .first()
        )
        return result is not None

    @classmethod
    def check_user_write_permission(cls, project_id: int, user_id: int) -> bool:
        """ユーザーがプロジェクトに書き込み権限を持っているか確認

        Args:
            project_id: プロジェクトID
            user_id: ユーザーID

        Returns:
            書き込み権限があるかどうか
        """
        from app.user.model import User
        
        user = User.query.get(user_id)
        if user and user.is_admin:
            return True

        return cls.check_user_access(project_id, user_id)

    @classmethod
    def get_project_with_access_check(cls, project_id: int, user_id: int) -> Project:
        """アクセス権チェック付きでプロジェクトを取得

        Args:
            project_id: プロジェクトID
            user_id: ユーザーID

        Returns:
            プロジェクト

        Raises:
            ResourceNotFoundError: プロジェクトが見つからない場合
            PermissionDeniedError: アクセス権がない場合
        """
        project: Project = Project.query.get(project_id)
        if project is None:
            raise ResourceNotFoundError(f"Project with id {project_id} not found")

        if not cls.check_user_access(project_id, user_id):
            raise PermissionDeniedError("You don't have access to this project")

        return project

    @classmethod
    def add_member(cls, project_id: int, user_id: int, added_by: int) -> User:
        """プロジェクトにメンバーを追加

        Args:
            project_id: プロジェクトID
            user_id: 追加するユーザーID
            added_by: 追加する人のユーザーID

        Returns:
            追加されたユーザー

        Raises:
            PermissionDeniedError: 追加権限がない場合
            ResourceNotFoundError: ユーザーが見つからない場合
        """
        if not cls.check_user_write_permission(project_id, added_by):
            raise PermissionDeniedError("You don't have permission to add members")

        user = User.query.get(user_id)
        if not user:
            raise ResourceNotFoundError(f"User with id {user_id} not found")

        existing_member = (
            db.session.query(project_members)
            .filter(
                project_members.c.project_id == project_id,
                project_members.c.user_id == user_id,
            )
            .first()
        )

        if not existing_member:
            db.session.execute(
                project_members.insert().values(
                    project_id=project_id,
                    user_id=user_id,
                )
            )
            db.session.commit()

        return cast(User, user)

    @classmethod
    def remove_member(
        cls, project_id: int, user_id: int, removed_by: int
    ) -> Dict[str, Union[str, int]]:
        """プロジェクトからメンバーを削除

        Args:
            project_id: プロジェクトID
            user_id: 削除するユーザーID
            removed_by: 削除する人のユーザーID

        Returns:
            削除結果の情報を含む辞書
            - user_name: 削除されたユーザー名
            - unassigned_tasks_count: 担当解除されたタスク数

        Raises:
            PermissionDeniedError: 削除権限がない場合
            ResourceNotFoundError: メンバーが見つからない場合
        """
        if not cls.check_user_write_permission(project_id, removed_by):
            raise PermissionDeniedError("You don't have permission to remove members")

        member = (
            db.session.query(project_members)
            .filter(
                project_members.c.project_id == project_id,
                project_members.c.user_id == user_id,
            )
            .first()
        )

        if not member:
            raise ResourceNotFoundError("Member not found")

        user: Optional[User] = User.query.get(user_id)
        user_name: str = user.name if user else "Unknown User"

        tasks: List[Task] = Task.query.filter_by(
            project_id=project_id, user_id=user_id
        ).all()
        unassigned_tasks_count: int = 0

        for task in tasks:
            task.user_id = None
            unassigned_tasks_count += 1

        db.session.execute(
            project_members.delete().where(
                project_members.c.project_id == project_id,
                project_members.c.user_id == user_id,
            )
        )
        db.session.commit()

        return {
            "user_name": user_name,
            "unassigned_tasks_count": unassigned_tasks_count,
        }

    @classmethod
    def update_status(
        cls, project_id: int, status: str, user_id: int, skip_permission: bool = False
    ) -> Project:
        """プロジェクトのステータスを更新

        Args:
            project_id: プロジェクトID
            status: 新しいステータス
            user_id: 更新するユーザーID
            skip_permission: 権限チェックをスキップするかどうか（テスト用）

        Returns:
            更新されたプロジェクト

        Raises:
            PermissionDeniedError: 更新権限がない場合
            ResourceNotFoundError: プロジェクトが見つからない場合
        """
        if not skip_permission and not cls.check_user_write_permission(
            project_id, user_id
        ):
            raise PermissionDeniedError("You don't have permission to update status")

        project: Project = cls.get_by_id(project_id)

        project.status = status
        db.session.commit()
        return project

    @classmethod
    def get_eligible_members(cls, project_id: int) -> List[User]:
        """プロジェクトに招待可能なユーザーを取得

        Args:
            project_id: プロジェクトID

        Returns:
            招待可能なユーザーのリスト
        """
        result = (
            db.session.query(project_members.c.user_id)
            .filter(project_members.c.project_id == project_id)
            .all()
        )
        current_member_ids = [r[0] for r in result]

        # 招待可能なユーザーを取得
        eligible_users: List[User] = User.query.filter(
            User.is_active == True,  # noqa: E712
            User.id.notin_(current_member_ids) if current_member_ids else True,
        ).all()

        return eligible_users

    @classmethod
    def calculate_progress(cls, project_id: int) -> int:
        """プロジェクトの進捗率を計算

        Args:
            project_id: プロジェクトID

        Returns:
            進捗率（0-100）
        """
        project: Project = cls.get_by_id(project_id)
        tasks = project.tasks

        if not tasks:
            return 0

        total_progress = sum(task.progress for task in tasks)
        return int(total_progress / len(tasks))
