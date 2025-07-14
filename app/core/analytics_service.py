"""
データ分析・可視化サービス

プロジェクトとタスクの詳細な分析機能を提供します。
"""

from datetime import datetime, timedelta

from sqlalchemy import and_, func

from app.models.project import Project
from app.models.task import Task
from app.models.timelog import TimeLog
from app.models.user import User


class AnalyticsService:
    """データ分析機能を提供するサービスクラス"""

    @staticmethod
    def get_task_status_distribution(project_id=None, user_id=None, days=30):
        """タスクステータスの分布を取得"""
        query = Task.query

        # フィルタリング条件
        if project_id:
            query = query.filter(Task.project_id == project_id)
        if user_id:
            query = query.filter(Task.assigned_to_id == user_id)

        # 期間フィルタ
        if days:
            since_date = datetime.utcnow() - timedelta(days=days)
            query = query.filter(Task.created_at >= since_date)

        # ステータス別集計
        result = (
            query.with_entities(Task.status, func.count(Task.id).label("count"))
            .group_by(Task.status)
            .all()
        )

        return [{"status": row.status, "count": row.count} for row in result]

    @staticmethod
    def get_priority_distribution(project_id=None, user_id=None):
        """優先度別タスク分布を取得"""
        query = Task.query

        if project_id:
            query = query.filter(Task.project_id == project_id)
        if user_id:
            query = query.filter(Task.assigned_to_id == user_id)

        result = (
            query.with_entities(Task.priority, func.count(Task.id).label("count"))
            .group_by(Task.priority)
            .all()
        )

        return [{"priority": row.priority, "count": row.count} for row in result]

    @staticmethod
    def get_project_completion_trend(project_id=None, days=30):
        """プロジェクト完了率の推移を取得"""
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)

        # 日ごとの完了タスク数を集計
        query = Task.query.filter(
            and_(
                Task.completed_at.isnot(None),
                Task.completed_at >= start_date,
                Task.completed_at <= end_date,
            )
        )

        if project_id:
            query = query.filter(Task.project_id == project_id)

        result = (
            query.with_entities(
                func.date(Task.completed_at).label("date"),
                func.count(Task.id).label("completed_count"),
            )
            .group_by(func.date(Task.completed_at))
            .order_by("date")
            .all()
        )

        return [
            {"date": row.date.strftime("%Y-%m-%d"), "count": row.completed_count}
            for row in result
        ]

    @staticmethod
    def get_workload_distribution(project_id=None, days=30):
        """作業負荷分布を取得"""
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)

        query = TimeLog.query.filter(
            and_(
                TimeLog.log_date >= start_date.date(),
                TimeLog.log_date <= end_date.date(),
            )
        ).join(User)

        if project_id:
            query = query.join(Task).filter(Task.project_id == project_id)

        result = (
            query.with_entities(
                User.username, func.sum(TimeLog.duration).label("total_hours")
            )
            .group_by(User.id, User.username)
            .order_by("total_hours desc")
            .all()
        )

        return [
            {"user": row.username, "hours": float(row.total_hours or 0)}
            for row in result
        ]

    @staticmethod
    def get_velocity_metrics(project_id=None, weeks=8):
        """ベロシティ（作業効率）指標を取得"""
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(weeks=weeks)

        # 週ごとの完了タスク数を集計
        query = Task.query.filter(
            and_(
                Task.completed_at.isnot(None),
                Task.completed_at >= start_date,
                Task.completed_at <= end_date,
            )
        )

        if project_id:
            query = query.filter(Task.project_id == project_id)

        # SQLiteでは週番号の取得が制限されるため、Python側で処理
        tasks = query.all()
        weekly_data = {}

        for task in tasks:
            # 週の開始日を計算（月曜日始まり）
            week_start = task.completed_at - timedelta(days=task.completed_at.weekday())
            week_key = week_start.strftime("%Y-%m-%d")

            if week_key not in weekly_data:
                weekly_data[week_key] = 0
            weekly_data[week_key] += 1

        # ソートして返す
        return [
            {"week": week, "completed_tasks": count}
            for week, count in sorted(weekly_data.items())
        ]

    @staticmethod
    def get_burndown_data(project_id, days=30):
        """バーンダウンチャートデータを取得"""
        if not project_id:
            return []

        project = Project.query.get_or_404(project_id)
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)

        # プロジェクトの総タスク数
        total_tasks = Task.query.filter(Task.project_id == project_id).count()

        # 日ごとの残りタスク数を計算
        daily_data = []
        current_date = start_date

        while current_date <= end_date:
            completed_by_date = Task.query.filter(
                and_(
                    Task.project_id == project_id,
                    Task.completed_at.isnot(None),
                    Task.completed_at <= current_date,
                )
            ).count()

            remaining_tasks = total_tasks - completed_by_date

            daily_data.append(
                {
                    "date": current_date.strftime("%Y-%m-%d"),
                    "remaining_tasks": remaining_tasks,
                    "ideal_remaining": max(
                        0, total_tasks - (len(daily_data) * total_tasks / days)
                    ),
                }
            )

            current_date += timedelta(days=1)

        return daily_data

    @staticmethod
    def get_task_age_analysis(project_id=None):
        """タスクの年齢分析（作成からの経過日数）"""
        now = datetime.utcnow()
        query = Task.query.filter(Task.status != "completed")

        if project_id:
            query = query.filter(Task.project_id == project_id)

        tasks = query.all()
        age_groups = {
            "1週間以内": 0,
            "1-2週間": 0,
            "2-4週間": 0,
            "1-3ヶ月": 0,
            "3ヶ月以上": 0,
        }

        for task in tasks:
            days_old = (now - task.created_at).days

            if days_old <= 7:
                age_groups["1週間以内"] += 1
            elif days_old <= 14:
                age_groups["1-2週間"] += 1
            elif days_old <= 28:
                age_groups["2-4週間"] += 1
            elif days_old <= 90:
                age_groups["1-3ヶ月"] += 1
            else:
                age_groups["3ヶ月以上"] += 1

        return [
            {"age_group": group, "count": count} for group, count in age_groups.items()
        ]
