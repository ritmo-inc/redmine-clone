from datetime import datetime, timedelta

from flask import Blueprint, render_template
from flask_login import current_user, login_required
from sqlalchemy import func

from app import db
from app.project.model import Project
from app.task.model import Task
from app.timelog.model import TimeLog

main = Blueprint("main", __name__)


@main.route("/home")
@login_required
def home() -> str:
    # アクセス可能なプロジェクトを取得
    # 作成したプロジェクトのみを表示するように簡素化
    projects_query = Project.query

    # 最新のプロジェクトを取得（最大5件）
    projects = projects_query.order_by(Project.created_at.desc()).limit(5).all()

    # 未完了のタスクを取得
    tasks = (
        Task.query.filter(
            (Task.user_id == current_user.id) & (Task.status_id != 3)  # 3 = DONE
        )
        .order_by(Task.created_at.asc())
        .limit(5)
        .all()
    )

    # 最近の活動を取得
    recent_tasks = Task.query.order_by(Task.updated_at.desc()).limit(10).all()

    return render_template(
        "main/home.html",
        projects=projects,
        tasks=tasks,
        recent_tasks=recent_tasks,
    )


@main.route("/dashboard/charts")
@login_required
def dashboard_charts() -> str:
    """ダッシュボードの分析チャートを表示"""
    total_projects = Project.query.count()

    pending_tasks = Task.query.filter_by(status_id=1).count()  # 未着手
    active_tasks = Task.query.filter_by(status_id=2).count()  # 進行中
    completed_tasks = Task.query.filter_by(status_id=3).count()  # 完了

    total_hours = db.session.query(func.sum(TimeLog.hours)).scalar() or 0

    recent_activities = []

    recent_tasks = Task.query.order_by(Task.updated_at.desc()).limit(5).all()
    for task in recent_tasks:
        recent_activities.append(
            {
                "title": f"タスク: {task.title}",
                "description": f"ステータス: {task.status_id}",
                "time": task.updated_at,
                "link": f"/task/{task.id}",
            }
        )

    recent_logs = TimeLog.query.order_by(TimeLog.started_at.desc()).limit(5).all()
    for log in recent_logs:
        task = Task.query.get(log.task_id)
        if task:
            recent_activities.append(
                {
                    "title": f"作業ログ: {task.title}",
                    "description": f"{log.hours} 時間の作業が記録されました",
                    "time": log.started_at,
                    "link": f"/task/{task.id}",
                }
            )

    recent_activities = sorted(
        recent_activities, key=lambda x: x["time"], reverse=True
    )[:10]

    return render_template(
        "dashboard/charts.html",
        total_projects=total_projects,
        pending_tasks=pending_tasks,
        active_tasks=active_tasks,
        completed_tasks=completed_tasks,
        total_hours=total_hours,
        recent_activities=recent_activities,
    )
