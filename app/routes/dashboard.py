# type: ignore
"""ダッシュボード機能"""

from datetime import datetime

from flask import Blueprint, jsonify, render_template
from flask_login import current_user, login_required

from app.models import Project, Task

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@login_required
def index():
    """ダッシュボードのメインページ"""
    # ユーザーのプロジェクト取得
    user_projects = Project.query.filter_by(created_by=current_user.id).all()

    # シンプルな統計情報
    total_projects = len(user_projects)
    total_tasks = 0
    completed_tasks = 0
    in_progress_tasks = 0

    for project in user_projects:
        project_tasks = Task.query.filter_by(project_id=project.id).all()
        total_tasks += len(project_tasks)
        for task in project_tasks:
            if task.status_id == 3:  # 完了
                completed_tasks += 1
            elif task.status_id == 2:  # 進行中
                in_progress_tasks += 1

    # 最近のタスク
    recent_tasks = []
    for project in user_projects:
        tasks = (
            Task.query.filter_by(project_id=project.id)
            .order_by(Task.updated_at.desc())
            .limit(5)
            .all()
        )
        recent_tasks.extend(tasks)

    recent_tasks = sorted(recent_tasks, key=lambda x: x.updated_at, reverse=True)[:10]

    # 今日期限のタスク
    today = datetime.now().date()
    today_due_tasks = []
    for project in user_projects:
        tasks = Task.query.filter_by(project_id=project.id).all()
        for task in tasks:
            if task.due_at and task.due_at.date() == today and task.status_id != 3:
                today_due_tasks.append(task)

    stats = {
        "total_projects": total_projects,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "in_progress_tasks": in_progress_tasks,
        "completion_rate": round(
            (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0, 1
        ),
        "today_due_count": len(today_due_tasks),
    }

    # チャート用データ
    chart_data = {
        "task_status": [
            {"label": "完了", "value": completed_tasks},
            {"label": "進行中", "value": in_progress_tasks},
            {
                "label": "その他",
                "value": total_tasks - completed_tasks - in_progress_tasks,
            },
        ]
    }

    return render_template(
        "dashboard/index.html",
        stats=stats,
        recent_tasks=recent_tasks,
        today_due_tasks=today_due_tasks,
        user_projects=user_projects,
        chart_data=chart_data,
    )


@dashboard_bp.route("/api/stats")
@login_required
def api_stats():
    """API: 統計情報を JSON で返す"""
    user_projects = Project.query.filter_by(created_by=current_user.id).all()

    stats = {
        "total_projects": len(user_projects),
        "total_tasks": 0,
        "completed_tasks": 0,
    }

    for project in user_projects:
        project_tasks = Task.query.filter_by(project_id=project.id).all()
        stats["total_tasks"] += len(project_tasks)
        stats["completed_tasks"] += len([t for t in project_tasks if t.status_id == 3])

    return jsonify(stats)


@dashboard_bp.route("/api/chart-data")
@login_required
def api_chart_data():
    """API: チャート用データを JSON で返す"""
    user_projects = Project.query.filter_by(created_by=current_user.id).all()

    # プロジェクト別完了タスク数
    project_data = []
    for project in user_projects:
        completed = len(
            [
                t
                for t in Task.query.filter_by(project_id=project.id).all()
                if t.status_id == 3
            ]
        )
        project_data.append({"name": project.name, "completed": completed})

    # タスクステータス分布
    total_tasks = 0
    completed_tasks = 0
    in_progress_tasks = 0

    for project in user_projects:
        tasks = Task.query.filter_by(project_id=project.id).all()
        total_tasks += len(tasks)
        for task in tasks:
            if task.status_id == 3:
                completed_tasks += 1
            elif task.status_id == 2:
                in_progress_tasks += 1

    status_data = [
        {"label": "完了", "value": completed_tasks},
        {"label": "進行中", "value": in_progress_tasks},
        {"label": "その他", "value": total_tasks - completed_tasks - in_progress_tasks},
    ]

    return jsonify({"project_completion": project_data, "task_status": status_data})
