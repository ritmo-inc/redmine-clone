"""タスク関連のサービスレイヤー

タスクのビジネスロジックを提供します。
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from flask import session

from app.user.model import User


def get_current_user() -> User | None:
    """セッションからユーザーを取得する"""
    if "user_id" not in session:
        return None
    user_id = session.get("user_id")
    if user_id is None:
        return None
    user = User.query.get(user_id)
    return user  # type: ignore


from app import db
from app.core.exceptions import PermissionDeniedError, ResourceNotFoundError
from app.core.service import BaseService
from app.project.model import Project
from app.task.model import Task, TaskStatus
from app.user.model import User


class TaskService(BaseService):
    """タスク関連のサービス"""

    model_class = Task

    @classmethod
    def get_tasks_for_user(cls, user_id: int) -> List[Task]:
        """ユーザーに割り当てられたタスクを取得

        Args:
            user_id: ユーザーID

        Returns:
            タスクのリスト
        """
        result: List[Task] = Task.query.filter_by(user_id=user_id).all()
        return result

    @classmethod
    def get_tasks_for_project(cls, project_id: int) -> List[Task]:
        """プロジェクトのタスクを取得

        Args:
            project_id: プロジェクトID

        Returns:
            タスクのリスト
        """
        result: List[Task] = Task.query.filter_by(project_id=project_id).all()
        return result

    @classmethod
    def create_task(cls, data: Dict[str, Any], created_by: int) -> Task:
        """タスクを作成

        Args:
            data: タスクデータ
            created_by: 作成者ID

        Returns:
            作成されたタスク
        """
        project = Project.query.get(data.get("project_id"))
        if not project:
            raise ResourceNotFoundError("プロジェクトが見つかりません")

        if data.get("user_id"):
            user = User.query.get(data.get("user_id"))
            if not user:
                raise ResourceNotFoundError("ユーザーが見つかりません")

        task = Task(
            title=data.get("title"),
            description=data.get("description"),
            status_id=data.get("status_id", TaskStatus.TODO.value),
            priority=data.get("priority"),
            user_id=data.get("user_id"),
            project_id=data.get("project_id"),
            due_date=data.get("due_date"),
            estimated_hours=data.get("estimated_hours"),
            depends_on_id=data.get("depends_on_id"),
            created_by=created_by,
        )

        db.session.add(task)
        db.session.commit()
        return task

    @classmethod
    def update_task(cls, task_id: int, data: Dict[str, Any], user_id: int) -> Task:
        """タスクを更新

        Args:
            task_id: タスクID
            data: 更新データ
            user_id: 更新者ID

        Returns:
            更新されたタスク

        Raises:
            ResourceNotFoundError: タスクが見つからない場合
            PermissionDeniedError: 更新権限がない場合
        """
        task: Task = cls.get_by_id(task_id)

        if not cls.check_edit_permission(task, user_id):
            raise PermissionDeniedError("このタスクを編集する権限がありません")

        for key, value in data.items():
            if hasattr(task, key):
                setattr(task, key, value)

        db.session.commit()
        return task

    @classmethod
    def delete_task(cls, task_id: int, user_id: int) -> bool:
        """タスクを削除

        Args:
            task_id: タスクID
            user_id: 削除者ID

        Returns:
            削除が成功したかどうか

        Raises:
            ResourceNotFoundError: タスクが見つからない場合
            PermissionDeniedError: 削除権限がない場合
        """
        task = cls.get_by_id(task_id)

        current_user = get_current_user()
        if not (task.created_by == user_id or (current_user and current_user.is_admin)):
            raise PermissionDeniedError("このタスクを削除する権限がありません")

        db.session.delete(task)
        db.session.commit()
        return True

    @classmethod
    def check_edit_permission(cls, task: Task, user_id: int) -> bool:
        """タスク編集権限をチェック

        Args:
            task: タスク
            user_id: ユーザーID

        Returns:
            編集権限があるかどうか
        """
        current_user = get_current_user()
        if current_user and current_user.is_admin:
            return True

        if task.created_by == user_id:
            return True

        if task.user_id == user_id:
            return True

        return False

    @classmethod
    def update_status(cls, task_id: int, status_id: str, user_id: int) -> Task:
        """タスクのステータスを更新

        Args:
            task_id: タスクID
            status_id: 新しいステータスID
            user_id: 更新者ID

        Returns:
            更新されたタスク
        """
        task: Task = cls.get_by_id(task_id)

        if not cls.check_edit_permission(task, user_id):
            raise PermissionDeniedError(
                "このタスクのステータスを変更する権限がありません"
            )

        task.status_id = status_id

        if status_id == TaskStatus.DONE.value:
            task.progress = 100

        db.session.commit()
        return task

    @classmethod
    def update_progress(cls, task_id: int, progress: int, user_id: int) -> Task:
        """タスクの進捗を更新

        Args:
            task_id: タスクID
            progress: 進捗率（0-100）
            user_id: 更新者ID

        Returns:
            更新されたタスク
        """
        task: Task = cls.get_by_id(task_id)

        if not cls.check_edit_permission(task, user_id):
            raise PermissionDeniedError("このタスクの進捗を更新する権限がありません")

        if progress < 0 or progress > 100:
            raise ValueError("進捗率は0から100の間で指定してください")

        task.progress = progress

        if progress == 100 and task.status_id != TaskStatus.DONE.value:
            task.status_id = TaskStatus.DONE.value

        db.session.commit()
        return task

    @classmethod
    def start_work(cls, task_id: int, user_id: int) -> Task:
        """タスクの作業を開始

        Args:
            task_id: タスクID
            user_id: ユーザーID

        Returns:
            更新されたタスク
        """
        task: Task = cls.get_by_id(task_id)

        if not cls.check_edit_permission(task, user_id):
            raise PermissionDeniedError("このタスクの作業を開始する権限がありません")

        if task.depends_on_id:
            depends_on_task = Task.query.get(task.depends_on_id)
            if depends_on_task and not depends_on_task.is_completed:
                raise PermissionDeniedError(
                    "依存タスクが完了していないため、作業を開始できません"
                )

        task.start_at = datetime.utcnow()
        task.status_id = TaskStatus.IN_PROGRESS.value

        db.session.commit()
        return task

    @classmethod
    def stop_work(
        cls, task_id: int, user_id: int, time_spent: Optional[int] = None
    ) -> Task:
        """タスクの作業を停止

        Args:
            task_id: タスクID
            user_id: ユーザーID
            time_spent: 作業時間（分）

        Returns:
            更新されたタスク
        """
        task: Task = cls.get_by_id(task_id)

        if not cls.check_edit_permission(task, user_id):
            raise PermissionDeniedError("このタスクの作業を停止する権限がありません")

        if time_spent is not None:
            task.time_spent = (task.time_spent or 0) + time_spent

        task.start_at = None

        db.session.commit()
        return task

    @classmethod
    def complete_task(cls, task_id: int, user_id: int) -> Task:
        """タスクを完了

        Args:
            task_id: タスクID
            user_id: ユーザーID

        Returns:
            更新されたタスク
        """
        task: Task = cls.get_by_id(task_id)

        if not cls.check_edit_permission(task, user_id):
            raise PermissionDeniedError("このタスクを完了する権限がありません")

        task.status_id = TaskStatus.DONE.value
        task.progress = 100
        task.completed_at = datetime.utcnow()

        db.session.commit()
        return task

    @classmethod
    def get_all_tasks(cls) -> List[Task]:
        """全タスクを取得

        Returns:
            全タスクのリスト
        """
        result: List[Task] = Task.query.order_by(Task.created_at.desc()).all()
        return result

    @classmethod
    def get_tasks_for_user_with_projects(
        cls, user_id: int, project_ids: List[int]
    ) -> List[Task]:
        """ユーザーに関連するタスクを取得

        ユーザーが作成したタスク、ユーザーに割り当てられたタスク、
        またはユーザーが参加しているプロジェクトのタスクを取得します。

        Args:
            user_id: ユーザーID
            project_ids: ユーザーが参加しているプロジェクトIDのリスト

        Returns:
            タスクのリスト
        """
        result: List[Task] = (
            Task.query.join(Project)
            .filter(
                (Task.created_by == user_id)
                | (Task.user_id == user_id)
                | (Task.project_id.in_(project_ids))
            )
            .order_by(Task.created_at.desc())
            .all()
        )
        return result

    @classmethod
    def get_running_tasks_for_user(cls, user_id: int) -> List[Task]:
        """ユーザーの進行中タスクを取得

        現在作業中（start_atが設定されている）のタスクを取得します。

        Args:
            user_id: ユーザーID

        Returns:
            進行中タスクのリスト
        """
        result: List[Task] = Task.query.filter(
            (Task.user_id == user_id) & (Task.start_at.isnot(None))
        ).all()
        return result
