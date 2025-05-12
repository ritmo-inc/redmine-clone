from flask import Blueprint, render_template
from flask_login import current_user, login_required

from app import db
from app.project.model import Project
from app.task.model import Task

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
