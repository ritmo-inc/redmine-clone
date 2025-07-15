"""Main task routes module."""

from datetime import datetime
from typing import cast

from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required

from app import db
from app.core.notification_service import NotificationService
from app.core.security import sanitize_input, task_access_required
from app.core.types import ResponseType
from app.forms.task import TaskForm
from app.models.project import Project, project_members
from app.models.task import Task, TaskPriority, TaskStatus
from app.models.task_comment import TaskComment
from app.models.timelog import TimeLog
from app.models.user import User
from app.routes.task.comments import handle_task_comment
from app.routes.task.csv_export import export_csv
from app.routes.task.utils import (
    apply_task_filters,
    apply_task_sorting,
    format_time_minutes,
)

task_bp = Blueprint("task", __name__)


@task_bp.route("/")
@login_required
def list_tasks() -> ResponseType:
    """タスク一覧を表示（高度な検索・フィルタリング機能付き）"""
    now = datetime.now()

    # フィルタリング用のパラメータを取得
    filters = {
        "keyword": request.args.get("keyword", "").strip(),
        "project_id": request.args.get("project_id", type=int),
        "status_id": request.args.get("status_id", type=int),
        "priority": request.args.get("priority", type=int),
        "assignee_id": request.args.get("assignee_id", type=int),
        "due_date_start": request.args.get("due_date_start"),
        "due_date_end": request.args.get("due_date_end"),
        "created_date_start": request.args.get("created_date_start"),
        "created_date_end": request.args.get("created_date_end"),
        "sort_by": request.args.get("sort_by", "created_at"),
        "sort_order": request.args.get("sort_order", "desc"),
    }

    # 基本クエリの構築
    if current_user.is_admin:
        query = Task.query
    else:
        member_project_ids = (
            db.session.query(project_members.c.project_id)
            .filter(project_members.c.user_id == current_user.id)
            .subquery()
        )
        query = Task.query.join(Project).filter(
            (Project.created_by == current_user.id)
            | (Project.id.in_(db.session.query(member_project_ids.c.project_id)))
            | (Task.user_id == current_user.id)
        )

    # フィルタリングを適用
    query = apply_task_filters(query, filters)

    # ソート順を適用
    query = apply_task_sorting(
        query, str(filters["sort_by"]), str(filters["sort_order"])
    )

    # ページネーション
    page = request.args.get("page", 1, type=int)
    per_page = 20  # 1ページあたりのタスク数

    tasks_pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    tasks = tasks_pagination.items

    active_timelog = TimeLog.query.filter_by(user_id=current_user.id, hours=0.0).first()
    active_task_id = active_timelog.task_id if active_timelog else None

    for task_item in tasks:
        task_item.has_active_timer = task_item.id == active_task_id

    projects = Project.query.all()
    users = User.query.all()

    task_statuses = {
        status.value: {"label": status.label, "css_class": status.badge_color}
        for status in TaskStatus
    }
    task_priorities = {
        priority.value: {"label": priority.label, "css_class": priority.badge_color}
        for priority in TaskPriority
    }

    return cast(
        ResponseType,
        render_template(
            "task/list.html",
            tasks=tasks,
            tasks_pagination=tasks_pagination,
            projects=projects,
            users=users,
            task_statuses=task_statuses,
            task_priorities=task_priorities,
            filters=filters,
            is_my_tasks=False,
            now=now,
            format_time=format_time_minutes,
        ),
    )


@task_bp.route("/new", methods=["GET", "POST"])
@login_required
def new() -> ResponseType:
    """新規タスク作成"""
    form = TaskForm()
    member_project_ids = (
        db.session.query(project_members.c.project_id)
        .filter(project_members.c.user_id == current_user.id)
        .subquery()
    )
    if current_user.is_admin:
        accessible_projects = Project.query.order_by(Project.title).all()
    else:
        accessible_projects = (
            Project.query.filter(
                (Project.created_by == current_user.id)
                | (Project.id.in_(db.session.query(member_project_ids.c.project_id)))
            )
            .order_by(Project.title)
            .all()
        )
    form.project_id.choices = [(p.id, p.title) for p in accessible_projects]

    if form.validate_on_submit():
        project = Project.query.get(form.project_id.data)
        if not project or not (
            current_user.is_admin or project.created_by == current_user.id
        ):
            flash("指定されたプロジェクトへのアクセス権限がありません。", "danger")
            return redirect(url_for("task.list_tasks"))

        task = Task()
        task.title = sanitize_input(form.title.data.strip() if form.title.data else "")
        task.description = sanitize_input(
            form.description.data if form.description.data else ""
        )
        task.status_id = form.status_id.data
        task.project_id = form.project_id.data
        task.user_id = form.assignee_id.data if form.assignee_id.data != 0 else None
        task.created_by = current_user.id

        db.session.add(task)
        db.session.commit()

        # 通知を送信
        try:
            NotificationService.notify_task_created(task, current_user.id)
        except Exception as e:
            from flask import current_app

            current_app.logger.error(f"通知送信エラー: {e}")

        flash("タスクが作成されました。", "success")
        return redirect(url_for("task.detail", task_id=task.id))

    return render_template("task/new.html", form=form, projects=accessible_projects)


@task_bp.route("/<int:task_id>", methods=["GET"])
@login_required
@task_access_required
def detail(task_id: int) -> ResponseType:
    """タスク詳細"""
    task = Task.query.get(task_id)
    if not task:
        abort(404)

    project = Project.query.get(task.project_id)
    if not project:
        abort(404)

    # コメント一覧を取得
    comments = (
        TaskComment.query.filter_by(task_id=task_id)
        .order_by(TaskComment.created_at.asc())
        .all()
    )

    # アクティブなタイマーの確認
    active_timelog = TimeLog.query.filter_by(
        user_id=current_user.id, task_id=task_id, hours=0.0
    ).first()
    has_active_timer = active_timelog is not None

    return cast(
        ResponseType,
        render_template(
            "task/detail.html",
            task=task,
            project=project,
            comments=comments,
            has_active_timer=has_active_timer,
            format_time=format_time_minutes,
        ),
    )


@task_bp.route("/<int:task_id>/comment", methods=["POST"])
@login_required
@task_access_required
def add_comment(task_id: int) -> ResponseType:
    """タスクにコメントを追加"""
    return handle_task_comment(task_id)


@task_bp.route("/export/csv")
@login_required
def export_tasks_csv() -> ResponseType:
    """タスク一覧をCSV形式でエクスポート"""
    return export_csv()
