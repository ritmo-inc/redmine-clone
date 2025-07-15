"""Main routes."""

from flask import Blueprint, render_template
from flask_login import current_user, login_required
from sqlalchemy.orm import joinedload

from app import db
from app.models.project import Project, project_members
from app.models.task import Task, TaskStatus

main = Blueprint("main", __name__)


@main.route("/home")
@login_required
def home() -> str:
    # アクセス可能なプロジェクトを取得
    if current_user.is_admin:
        projects_query = Project.query
    else:
        # プロジェクトメンバーのプロジェクトIDを取得
        member_project_ids = (
            db.session.query(project_members.c.project_id)
            .filter(project_members.c.user_id == current_user.id)
            .subquery()
        )

        # 作成したプロジェクトまたはメンバーのプロジェクトを取得
        projects_query = Project.query.filter(
            (Project.created_by == current_user.id)
            | (Project.id.in_(db.session.query(member_project_ids.c.project_id)))
        )

    # 最新のプロジェクトを取得（最大5件）
    # パフォーマンス向上のためJOINクエリを使用して関連データも一緒に取得
    projects = projects_query.order_by(Project.created_at.desc()).limit(5).all()

    # 未完了のタスクを取得（プロジェクト情報も含む）
    tasks = (
        Task.query.options(joinedload(Task.project))  # プロジェクト情報を効率的にロード
        .filter((Task.user_id == current_user.id) & (Task.status != TaskStatus.DONE))
        .order_by(Task.created_at.asc())
        .limit(5)
        .all()
    )

    # 最近の活動を取得（プロジェクト情報も含む）
    recent_tasks = (
        Task.query.options(joinedload(Task.project))  # N+1問題を回避
        .order_by(Task.updated_at.desc())
        .limit(10)
        .all()
    )

    return render_template(
        "main/home.html",
        projects=projects,
        tasks=tasks,
        recent_tasks=recent_tasks,
    )
