from flask import Blueprint, render_template
from flask_login import login_required

main = Blueprint("main", __name__)


@main.route("/")
@main.route("/home")
@login_required
def home():
    return render_template("main/home.html")


@main.route("/report")
@login_required
def report():
    # Dummy data for reports
    project_reports = [
        {
            "project_name": "Project A",
            "total_tasks": 10,
            "completed_tasks": 5,
            "in_progress_tasks": 3,
        },
        {
            "project_name": "Project B",
            "total_tasks": 8,
            "completed_tasks": 4,
            "in_progress_tasks": 2,
        },
    ]
    return render_template("report.html", project_reports=project_reports)
