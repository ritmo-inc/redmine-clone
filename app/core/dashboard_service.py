"""ダッシュボード用のサービスクラス"""

from collections import namedtuple
from datetime import datetime, timedelta
from typing import Any, Dict, List

from sqlalchemy import desc, func

from app import db
from app.models.notification import Notification
from app.models.project import Project
from app.models.task import Task, TaskStatus
from app.models.timelog import TimeLog

# プロジェクト統計用の名前付きタプル
ProjectStat = namedtuple("ProjectStat", ["name", "total_tasks", "completed_tasks"])


class DashboardService:
    """ダッシュボード用のデータ取得・集計サービス"""

    @staticmethod
    def get_user_dashboard_data(user_id: int) -> Dict[str, Any]:
        """ユーザー向けダッシュボードデータを取得"""

        # 基本統計
        total_tasks = Task.query.filter_by(user_id=user_id).count()
        completed_tasks = Task.query.filter(
            Task.user_id == user_id, Task.status == TaskStatus.DONE
        ).count()
        pending_tasks = Task.query.filter(
            Task.user_id == user_id,
            Task.status.in_([TaskStatus.TODO, TaskStatus.IN_PROGRESS]),
        ).count()

        # プロジェクト数
        total_projects = (
            Project.query.join(Task).filter(Task.user_id == user_id).distinct().count()
        )

        # 最近のタスク（5件）
        recent_tasks = (
            Task.query.filter_by(user_id=user_id)
            .order_by(desc(Task.updated_at))
            .limit(5)
            .all()
        )

        # 最近の通知（5件）
        recent_notifications = (
            Notification.query.filter_by(recipient_id=user_id)
            .order_by(desc(Notification.created_at))
            .limit(5)
            .all()
        )

        # プロジェクト別統計
        project_stats = DashboardService._get_project_stats(user_id)

        return {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "pending_tasks": pending_tasks,
            "total_projects": total_projects,
            "recent_tasks": recent_tasks,
            "recent_notifications": recent_notifications,
            "project_stats": project_stats,
        }

    @staticmethod
    def _get_project_stats(user_id: int) -> List[ProjectStat]:
        """プロジェクト別の統計データを取得"""
        # プロジェクト別のタスク統計を取得
        project_data = (
            db.session.query(
                Project.title,
                func.count(Task.id).label("total_tasks"),
                func.sum(func.case((Task.status == TaskStatus.DONE, 1), else_=0)).label(
                    "completed_tasks"
                ),
            )
            .join(Task)
            .filter(Task.user_id == user_id)
            .group_by(Project.id, Project.title)
            .all()
        )

        return [
            ProjectStat(
                name=row.title,
                total_tasks=int(row.total_tasks),
                completed_tasks=int(row.completed_tasks or 0),
            )
            for row in project_data
        ]
        week_start = datetime.now() - timedelta(days=datetime.now().weekday())
        week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)

        # 過去7日分のデータ
        daily_hours = []
        labels = []

        for i in range(7):
            date = (week_start + timedelta(days=i)).date()

            day_hours = (
                db.session.query(func.sum(TimeLog.hours).label("hours"))
                .filter(TimeLog.user_id == user_id, TimeLog.date == date)
                .scalar()
                or 0
            )

            daily_hours.append(float(day_hours))
            labels.append(date.strftime("%m/%d"))

        return {"labels": labels, "data": daily_hours, "total": sum(daily_hours)}
