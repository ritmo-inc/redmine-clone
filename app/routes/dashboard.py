"""Dashboard routes for main analytics and overview."""

from datetime import datetime, timedelta
from typing import Any, Dict, List, cast

from flask import Blueprint, render_template
from flask_login import current_user, login_required
from sqlalchemy import and_, func, or_

from app import db
from app.core.types import ResponseType
from app.models.project import Project, project_members
from app.models.task import Task
from app.models.timelog import TimeLog

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@dashboard_bp.route("/")
@login_required
def index() -> ResponseType:
    """ダッシュボードのメインページ"""
    # ユーザーがアクセス可能なプロジェクトを取得
    if current_user.is_admin:
        accessible_projects = Project.query.all()
    else:
        member_project_ids = (
            db.session.query(project_members.c.project_id)
            .filter(project_members.c.user_id == current_user.id)
            .subquery()
        )
        accessible_projects = Project.query.filter(
            or_(
                Project.created_by == current_user.id,
                Project.id.in_(db.session.query(member_project_ids.c.project_id)),
            )
        ).all()

    # 統計データの収集
    stats = get_dashboard_stats(accessible_projects)

    # 最近のアクティビティ
    recent_activities = get_recent_activities(accessible_projects)

    # プロジェクト進捗
    project_progress = get_project_progress(accessible_projects)

    # 作業時間統計（今週・今月）
    time_stats = get_time_statistics()

    # 今日の予定タスク
    today_tasks = get_today_tasks()

    # 期限が近いタスク
    upcoming_tasks = get_upcoming_tasks(accessible_projects)

    return cast(
        ResponseType,
        render_template(
            "dashboard/index.html",
            stats=stats,
            recent_activities=recent_activities,
            project_progress=project_progress,
            time_stats=time_stats,
            today_tasks=today_tasks,
            upcoming_tasks=upcoming_tasks,
        ),
    )


def get_dashboard_stats(accessible_projects: List[Project]) -> Dict[str, Any]:
    """ダッシュボード統計情報を取得"""
    project_ids = [p.id for p in accessible_projects]

    if not project_ids:
        return {
            "total_projects": 0,
            "total_tasks": 0,
            "completed_tasks": 0,
            "in_progress_tasks": 0,
            "overdue_tasks": 0,
            "completion_rate": 0,
        }

    # タスク統計
    total_tasks = Task.query.filter(Task.project_id.in_(project_ids)).count()
    completed_tasks = Task.query.filter(
        and_(Task.project_id.in_(project_ids), Task.status_id == 3)
    ).count()
    in_progress_tasks = Task.query.filter(
        and_(Task.project_id.in_(project_ids), Task.status_id == 2)
    ).count()

    # 期限切れタスク
    now = datetime.utcnow()
    overdue_tasks = Task.query.filter(
        and_(
            Task.project_id.in_(project_ids),
            Task.due_at < now,
            Task.status_id != 3,  # 完了以外
        )
    ).count()

    # 完了率
    completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

    return {
        "total_projects": len(accessible_projects),
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "in_progress_tasks": in_progress_tasks,
        "overdue_tasks": overdue_tasks,
        "completion_rate": round(completion_rate, 1),
    }


def get_recent_activities(accessible_projects: List[Project]) -> List[Dict[str, Any]]:
    """最近のアクティビティを取得"""
    project_ids = [p.id for p in accessible_projects]

    if not project_ids:
        return []

    # 最近更新されたタスクを取得
    recent_tasks = (
        Task.query.filter(Task.project_id.in_(project_ids))
        .order_by(Task.updated_at.desc())
        .limit(10)
        .all()
    )

    activities = []
    for task in recent_tasks:
        activities.append(
            {
                "type": "task_updated",
                "title": f"タスク「{task.title}」が更新されました",
                "task": task,
                "timestamp": task.updated_at,
                "user": task.assignee.name if task.assignee else "未割当",
            }
        )

    return activities


def get_project_progress(accessible_projects: List[Project]) -> List[Dict[str, Any]]:
    """プロジェクト進捗を取得"""
    progress_data = []

    for project in accessible_projects[:5]:  # 上位5プロジェクト
        total_tasks = Task.query.filter_by(project_id=project.id).count()
        completed_tasks = Task.query.filter(
            and_(Task.project_id == project.id, Task.status_id == 3)
        ).count()

        progress_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

        progress_data.append(
            {
                "project": project,
                "total_tasks": total_tasks,
                "completed_tasks": completed_tasks,
                "progress_rate": round(progress_rate, 1),
                "status_class": get_progress_status_class(progress_rate),
            }
        )

    return progress_data


def get_progress_status_class(progress_rate: float) -> str:
    """進捗率に応じたBootstrapクラスを返す"""
    if progress_rate >= 80:
        return "success"
    elif progress_rate >= 50:
        return "warning"
    else:
        return "danger"


def get_time_statistics() -> Dict[str, Any]:
    """作業時間統計を取得"""
    if current_user.is_admin:
        base_query = TimeLog.query
    else:
        base_query = TimeLog.query.filter_by(user_id=current_user.id)

    # 今週の作業時間
    today = datetime.now().date()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)

    this_week_hours = (
        base_query.filter(
            and_(
                func.date(TimeLog.log_date) >= week_start,
                func.date(TimeLog.log_date) <= week_end,
            )
        )
        .with_entities(func.sum(TimeLog.hours))
        .scalar()
        or 0
    )

    # 今月の作業時間
    month_start = today.replace(day=1)
    this_month_hours = (
        base_query.filter(func.date(TimeLog.log_date) >= month_start)
        .with_entities(func.sum(TimeLog.hours))
        .scalar()
        or 0
    )

    # 今日の作業時間
    today_hours = (
        base_query.filter(func.date(TimeLog.log_date) == today)
        .with_entities(func.sum(TimeLog.hours))
        .scalar()
        or 0
    )

    return {
        "today_hours": round(float(today_hours), 1),
        "this_week_hours": round(float(this_week_hours), 1),
        "this_month_hours": round(float(this_month_hours), 1),
    }


def get_today_tasks() -> List[Task]:
    """今日のタスクを取得"""
    today = datetime.now().date()

    if current_user.is_admin:
        tasks = (
            Task.query.filter(
                and_(func.date(Task.due_at) == today, Task.status_id != 3)
            )
            .limit(5)
            .all()
        )
    else:
        tasks = (
            Task.query.filter(
                and_(
                    Task.user_id == current_user.id,
                    func.date(Task.due_at) == today,
                    Task.status_id != 3,
                )
            )
            .limit(5)
            .all()
        )

    return tasks


def get_upcoming_tasks(accessible_projects: List[Project]) -> List[Task]:
    """期限が近いタスクを取得"""
    project_ids = [p.id for p in accessible_projects]

    if not project_ids:
        return []

    # 7日以内に期限が来るタスク
    now = datetime.utcnow()
    next_week = now + timedelta(days=7)

    upcoming_tasks = (
        Task.query.filter(
            and_(
                Task.project_id.in_(project_ids),
                Task.due_at.between(now, next_week),
                Task.status_id != 3,  # 完了以外
            )
        )
        .order_by(Task.due_at.asc())
        .limit(10)
        .all()
    )

    return upcoming_tasks
