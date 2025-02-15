from datetime import datetime

from flask import Blueprint, render_template
from flask_login import login_required
from sqlalchemy import func

from app.project.model import Project
from app.task.model import Task, TaskStatus

main = Blueprint("main", __name__)


def get_actual_project_reports():
    """Get project reports with task statistics"""
    projects = Project.query.all()
    project_reports = []

    for project in projects:
        total_tasks = Task.query.filter_by(project_id=project.id).count()
        completed_tasks = Task.query.filter_by(
            project_id=project.id, status_id=TaskStatus.COMPLETED.value
        ).count()

        completion_rate = (
            (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        )

        project_reports.append(
            {
                "project": project,
                "total_tasks": total_tasks,
                "completed_tasks": completed_tasks,
                "completion_rate": round(completion_rate, 1),
            }
        )

    return project_reports


@main.route("/")
@main.route("/home")
@login_required
def home():
    # 最新のプロジェクトを取得
    projects = Project.query.order_by(Project.created_at.desc()).limit(5).all()
    
    # 未完了のタスクを取得
    tasks = Task.query.filter(Task.status_id != TaskStatus.COMPLETED.value).order_by(Task.due_at.asc()).limit(5).all()
    
    # プロジェクトの進捗状況を取得
    project_reports = get_actual_project_reports()
    
    # 最近の活動を取得
    recent_tasks = Task.query.order_by(Task.updated_at.desc()).limit(10).all()
    
    return render_template(
        "main/home.html",
        projects=projects,
        tasks=tasks,
        project_reports=project_reports,
        recent_tasks=recent_tasks
    )


@main.route("/report")
@login_required
def report():
    project_reports = get_actual_project_reports()
    return render_template("report.html", project_reports=project_reports)
