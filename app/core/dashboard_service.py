"""ダッシュボード用のサービスクラス"""

from collections import namedtuple
from typing import Any, Dict, List

from app import db
from app.models.project import Project
from app.models.task import Task, TaskStatus

# プロジェクト進捗用の名前付きタプル
ProjectProgress = namedtuple(
    "ProjectProgress", ["project_name", "total_tasks", "done_tasks"]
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

        # ユーザーがメンバーとして参加している進行中のプロジェクトのタスク統計を取得
        project_data = (
            db.session.query(
                Project.name,
                db.func.count(Task.id).label("total_tasks"),
                db.func.sum(db.case((Task.status == TaskStatus.DONE, 1), else_=0)).label(
                    "done_tasks"
                ),
            )
            .join(Task, Task.project_id == Project.id)
            .filter(
                Task.assignee_id == user_id,
                Project.status == "active",
                Project.members.any(id=user_id)
            )
            .group_by(Project.id, Project.name)
            .order_by(Project.name)
            .all()
        )

        return [
            ProjectProgress(
                project_name=row.name,
                total_tasks=int(row.total_tasks),
                done_tasks=int(row.done_tasks or 0),
            )
            for row in project_data
        ]
