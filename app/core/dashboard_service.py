"""ダッシュボード用のサービスクラス"""

from collections import namedtuple
from typing import Any, Dict, List

from app import db
from app.models.project import Project
from app.models.task import Task, TaskStatus
from app.models.user import User

# プロジェクト進捗用の名前付きタプル
ProjectProgress = namedtuple(
    "ProjectProgress", ["project_name", "total_tasks", "todo_tasks", "in_progress_tasks", "done_tasks"]
)


class DashboardService:
    """ダッシュボード用のデータ取得・集計サービス"""

    @staticmethod
    def get_user_dashboard_data(user_id: int) -> Dict[str, Any]:
        """ユーザー向けダッシュボードデータを取得"""

        # 統計情報
        stats = DashboardService._get_general_stats(user_id)

        # プロジェクト進捗
        stats["project_progress"] = DashboardService._get_project_progress(user_id)

        # 自分のタスク
        assigned_tasks = (
            Task.query.filter_by(assignee_id=user_id)
            .order_by(Task.due_date.asc())
            .limit(10)
            .all()
        )

        return {
            "stats": stats,
            "assigned_tasks": assigned_tasks,
        }

    @staticmethod
    def _get_general_stats(user_id: int) -> Dict[str, Any]:
        """基本的な統計情報を取得"""

        # ユーザーがメンバーとして参加している進行中のプロジェクトをカウント
        in_progress_projects = Project.query.filter(
            Project.members.any(id=user_id),
            Project.status == "active"
        ).count()

        total_tasks = Task.query.filter(Task.assignee_id == user_id).count()

        done_tasks = Task.query.filter(
            Task.assignee_id == user_id, Task.status == TaskStatus.DONE
        ).count()

        pending_tasks = total_tasks - done_tasks

        return {
            "in_progress_projects": in_progress_projects,
            "total_tasks": total_tasks,
            "done_tasks": done_tasks,
            "pending_tasks": pending_tasks,
        }

    @staticmethod
    def _get_project_progress(user_id: int) -> List[ProjectProgress]:
        """プロジェクト別の進捗状況を取得"""

        # ユーザー情報を取得
        user = User.query.get(user_id)

        # プロジェクトフィルター設定
        # 進行中のプロジェクト（未着手、アクティブ）を表示
        # 完了やアーカイブ済みは除外
        active_statuses = ["not_started", "active"]

        if user and user.is_admin:
            # 管理者はすべての進行中プロジェクトを表示
            project_filter = Project.status.in_(active_statuses)
        else:
            # 一般ユーザーは参加している進行中プロジェクトのみ表示
            project_filter = db.and_(
                Project.status.in_(active_statuses),
                Project.members.any(id=user_id)
            )

        # プロジェクトの全タスク統計を取得
        project_data = (
            db.session.query(
                Project.name,
                db.func.count(Task.id).label("total_tasks"),
                db.func.sum(db.case((Task.status == TaskStatus.TODO, 1), else_=0)).label(
                    "todo_tasks"
                ),
                db.func.sum(db.case((Task.status == TaskStatus.IN_PROGRESS, 1), else_=0)).label(
                    "in_progress_tasks"
                ),
                db.func.sum(db.case((Task.status == TaskStatus.DONE, 1), else_=0)).label(
                    "done_tasks"
                ),
            )
            .outerjoin(Task, Task.project_id == Project.id)
            .filter(project_filter)
            .group_by(Project.id, Project.name)
            .order_by(Project.name)
            .all()
        )

        return [
            ProjectProgress(
                project_name=row.name,
                total_tasks=int(row.total_tasks or 0),
                todo_tasks=int(row.todo_tasks or 0),
                in_progress_tasks=int(row.in_progress_tasks or 0),
                done_tasks=int(row.done_tasks or 0),
            )
            for row in project_data
        ]
