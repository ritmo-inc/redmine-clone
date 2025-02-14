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
    # ダミーデータを削除し、実際のデータを取得する
    project_reports = get_actual_project_reports()
    return render_template("report.html", project_reports=project_reports)
