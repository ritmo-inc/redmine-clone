from datetime import datetime

from flask import Blueprint, render_template
from flask_login import login_required
from sqlalchemy import func

from app.project.model import Project
from app.task.model import Task

main = Blueprint("main", __name__)


def get_actual_project_reports():
    """Get project reports with task statistics"""
    projects = Project.query.all()
    project_reports = []

    for project in projects:
        total_tasks = Task.query.filter_by(project_id=project.id).count()
        completed_tasks = Task.query.filter_by(
            project_id=project.id, status_id=Task.STATUS_COMPLETED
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
    return render_template("main/home.html")


@main.route("/report")
@login_required
def report():
    project_reports = get_actual_project_reports()
    return render_template("report.html", project_reports=project_reports)
