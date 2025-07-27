"""ダッシュボード用のサービスクラス"""

from collections import namedtuple
from typing import Any, Dict, List

from sqlalchemy import case, desc, func

from app import db
from app.models.project import Project
from app.models.task import Task, TaskStatus
from app.models.user import User

# プロジェクト進捗用の名前付きタプル
ProjectProgress = namedtuple("ProjectProgress", ["project_name", "total_tasks", "completed_tasks"])


class DashboardService:
    """ダッシュボード用のデータ取得・集計サービス"""

    @staticmethod
    def get_user_dashboard_data(user_id: int) -> Dict[str, Any]:
        """ユーザー向けダッシュボードデータを取得"""

        # ユーザーの取得
        user = User.query.get_or_404(user_id)

        # 統計情報
        stats = DashboardService._get_general_stats(user_id)

        # プロジェクト進捗
        stats['project_progress'] = DashboardService._get_project_progress(user_id)

        # 自分のタスク
        my_tasks = (
            Task.query.filter_by(assignee_id=user_id)
            .order_by(Task.due_date.asc())
            .limit(10)
            .all()
        )

        return {
            "stats": stats,
            "my_tasks": my_tasks,
        }

    @staticmethod
    def _get_general_stats(user_id: int) -> Dict[str, Any]:
        """基本的な統計情報を取得"""

        # ユーザーが関与するプロジェクトIDを取得
        project_ids = db.session.query(Task.project_id).filter(Task.assignee_id == user_id).distinct()

        total_projects = Project.query.filter(Project.id.in_(project_ids)).count()

        total_tasks = Task.query.filter(Task.assignee_id == user_id).count()

        completed_tasks = Task.query.filter(
            Task.assignee_id == user_id, Task.status == TaskStatus.DONE
        ).count()

        pending_tasks = total_tasks - completed_tasks

        return {
            "total_projects": total_projects,
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "pending_tasks": pending_tasks,
        }

    @staticmethod
    def _get_project_progress(user_id: int) -> List[ProjectProgress]:
        """プロジェクト別の進捗状況を取得"""

        # ユーザーが関与するプロジェクトのタスク統計を取得
        project_data = (
            db.session.query(
                Project.name,
                func.count(Task.id).label("total_tasks"),
                func.sum(case((Task.status == TaskStatus.DONE, 1), else_=0)).label(
                    "completed_tasks"
                ),
            )
            .join(Task, Task.project_id == Project.id)
            .filter(Task.assignee_id == user_id)
            .group_by(Project.id, Project.name)
            .order_by(Project.name)
            .all()
        )

        return [
            ProjectProgress(
                project_name=row.name,
                total_tasks=int(row.total_tasks),
                completed_tasks=int(row.completed_tasks or 0),
            )
            for row in project_data
        ]
