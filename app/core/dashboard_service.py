"""ダッシュボード用のサービスクラス"""

from collections import namedtuple
from typing import Any, Dict, List

from sqlalchemy import case, func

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
            db.session.execute(
                db.select(Task)
                .filter_by(assignee_id=user_id)
                .order_by(Task.due_date.asc())
                .limit(10)
            )
            .scalars()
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
        project_ids = (
            db.select(Task.project_id).filter(Task.assignee_id == user_id).distinct()
        )

        total_projects = db.session.scalar(
            db.select(func.count(Project.id)).filter(Project.id.in_(project_ids))
        )
        total_tasks = db.session.scalar(
            db.select(func.count(Task.id)).filter(Task.assignee_id == user_id)
        )
        done_tasks = db.session.scalar(
            db.select(func.count(Task.id)).filter(
                Task.assignee_id == user_id, Task.status == TaskStatus.DONE
            )
        )

        pending_tasks = (total_tasks or 0) - (done_tasks or 0)

        return {
            "total_projects": total_projects,
            "total_tasks": total_tasks,
            "done_tasks": done_tasks,
            "pending_tasks": pending_tasks,
        }

    @staticmethod
    def _get_project_progress(user_id: int) -> List[ProjectProgress]:
        """プロジェクト別の進捗状況を取得"""

        # ユーザーが関与するプロジェクトのタスク統計を取得
        project_data = db.session.execute(
            db.select(
                Project.name,
                func.count(Task.id).label("total_tasks"),
                func.sum(case((Task.status == TaskStatus.DONE, 1), else_=0)).label(
                    "done_tasks"
                ),
            )
            .join(Task, Task.project_id == Project.id)
            .filter(Task.assignee_id == user_id)
            .group_by(Project.id, Project.name)
            .order_by(Project.name)
        ).all()

        return [
            ProjectProgress(
                project_name=row.name,
                total_tasks=int(row.total_tasks),
                done_tasks=int(row.done_tasks or 0),
            )
            for row in project_data
        ]
