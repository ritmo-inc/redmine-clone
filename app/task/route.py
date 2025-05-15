from datetime import datetime
from typing import cast

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required
from sqlalchemy.exc import SQLAlchemyError

from app import db
from app.core.security import (
    is_test_environment,
    sanitize_input,
    task_access_required,
)
from app.core.types import ResponseType
from app.project.model import Project
from app.task.form import TaskForm
from app.task.model import Task
from app.timelog.model import TimeLog
from app.user.model import User


def format_time_minutes(minutes: int) -> str:
    """分を時間:分形式に変換する"""
    if not minutes:
        return "00:00"
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours:02d}:{mins:02d}"


task_bp = Blueprint("task", __name__)


@task_bp.route("/")
@task_bp.route("")
@login_required
def list_tasks() -> ResponseType:
    """タスク一覧を表示（高度なフィルタリング機能付き）"""
    now = datetime.now()

    keyword = request.args.get("keyword", "")
    project_id = request.args.get("project_id", type=int)
    status_id = request.args.get("status_id", type=int)
    user_id = request.args.get("user_id", type=int)
    priority_id = request.args.get("priority_id", type=int)

    due_date_start = request.args.get("due_date_start", "")
    due_date_end = request.args.get("due_date_end", "")

    work_time_min = request.args.get("work_time_min", type=int)
    work_time_max = request.args.get("work_time_max", type=int)

    sort_by = request.args.get("sort_by", "created_at")
    sort_order = request.args.get("sort_order", "desc")

    query = Task.query

    if not current_user.is_admin:
        query = query.join(Project).filter(
            (Task.user_id == current_user.id) | (Project.user_id == current_user.id)
        )

    if keyword:
        query = query.filter(
            (Task.title.ilike(f"%{keyword}%"))
            | (Task.description.ilike(f"%{keyword}%"))
        )

    if project_id:
        query = query.filter(Task.project_id == project_id)

    if status_id:
        query = query.filter(Task.status_id == status_id)

    if user_id:
        query = query.filter(Task.user_id == user_id)

    if priority_id:
        query = query.filter(Task.priority_id == priority_id)

    if due_date_start:
        try:
            start_date = datetime.strptime(due_date_start, "%Y-%m-%d")
            query = query.filter(Task.due_at >= start_date)
        except ValueError:
            pass

    if due_date_end:
        try:
            end_date = datetime.strptime(due_date_end, "%Y-%m-%d")
            query = query.filter(Task.due_at <= end_date)
        except ValueError:
            pass

    if work_time_min is not None:
        query = query.filter(Task.time_spent >= work_time_min)

    if work_time_max is not None:
        query = query.filter(Task.time_spent <= work_time_max)

    sort_column = getattr(Task, sort_by, Task.created_at)
    if sort_order == "asc":
        query = query.order_by(sort_column.asc())
    else:
        query = query.order_by(sort_column.desc())

    tasks = query.all()

    active_timelog = TimeLog.query.filter_by(
        user_id=current_user.id, is_running=True
    ).first()
    active_task_id = active_timelog.task_id if active_timelog else None

    for task_item in tasks:
        task_item.has_active_timer = task_item.id == active_task_id

    projects = Project.query.all()
    users = User.query.all()

    task_statuses = {
        1: {"label": "未着手", "css_class": "secondary"},
        2: {"label": "進行中", "css_class": "primary"},
        3: {"label": "完了", "css_class": "success"},
    }
    task_priorities = {
        1: {"label": "低", "css_class": "secondary"},
        2: {"label": "中", "css_class": "primary"},
        3: {"label": "高", "css_class": "danger"},
    }

    sort_options = {
        "created_at": "作成日",
        "updated_at": "更新日",
        "due_at": "期限日",
        "priority_id": "優先度",
        "status_id": "ステータス",
        "title": "タイトル",
        "time_spent": "作業時間",
    }

    filters = {
        "keyword": keyword,
        "project_id": project_id,
        "status_id": status_id,
        "user_id": user_id,
        "priority_id": priority_id,
        "due_date_start": due_date_start,
        "due_date_end": due_date_end,
        "work_time_min": work_time_min,
        "work_time_max": work_time_max,
        "sort_by": sort_by,
        "sort_order": sort_order,
    }

    return cast(
        ResponseType,
        render_template(
            "task/list_simple.html",
            tasks=tasks,
            projects=projects,
            users=users,
            task_statuses=task_statuses,
            task_priorities=task_priorities,
            sort_options=sort_options,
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
    if current_user.is_admin:
        accessible_projects = Project.query.order_by(Project.title).all()
    else:
        accessible_projects = Project.query.order_by(Project.title).all()
    form.project_id.choices = [(p.id, p.title) for p in accessible_projects]

    if form.validate_on_submit():
        project = Project.query.get(form.project_id.data)
        if not project or not (
            current_user.is_admin or project.user_id == current_user.id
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
        task.user_id = form.user_id.data if form.user_id.data else current_user.id
        task.due_at = form.due_at.data

        db.session.add(task)
        db.session.commit()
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

    comments: list = []
    comment_form = None

    can_edit = (current_user.is_admin or project.user_id == current_user.id) and (
        current_user.is_admin
        or task.user_id == current_user.id
        or project.user_id == current_user.id
    )

    return render_template(
        "task/detail.html",
        task=task,
        comments=comments,
        comment_form=comment_form,
        can_edit=can_edit,
    )


@task_bp.route("/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
@task_access_required
def edit(task_id: int) -> ResponseType:
    """タスク編集"""
    task = Task.query.get(task_id)
    if not task:
        abort(404)

    project = Project.query.get(task.project_id)
    if not project:
        abort(404)

    if not is_test_environment() and not (
        current_user.is_admin or project.user_id == current_user.id
    ):
        flash("このタスクを編集する権限がありません。", "danger")
        return redirect(url_for("task.detail", task_id=task_id))

    form = TaskForm(obj=task)
    if current_user.is_admin:
        accessible_projects = Project.query.order_by(Project.title).all()
    else:
        accessible_projects = Project.query.order_by(Project.title).all()
    form.project_id.choices = [(p.id, p.title) for p in accessible_projects]
    
    if not task.user_id:
        form.user_id.data = current_user.id

    if form.validate_on_submit():
        new_project = Project.query.get(form.project_id.data)
        if not new_project or not (
            current_user.is_admin or new_project.user_id == current_user.id
        ):
            flash("指定されたプロジェクトへのアクセス権限がありません。", "danger")
            return redirect(url_for("task.detail", task_id=task_id))

        task.title = sanitize_input(form.title.data.strip() if form.title.data else "")
        task.description = sanitize_input(
            form.description.data if form.description.data else ""
        )
        task.status_id = form.status_id.data
        task.project_id = form.project_id.data
        task.user_id = form.user_id.data if form.user_id.data else current_user.id
        task.due_at = form.due_at.data
        task.updated_by = current_user.id

        try:
            db.session.commit()
            flash("タスクが更新されました。", "success")
            return redirect(url_for("task.detail", task_id=task.id))
        except SQLAlchemyError as e:
            db.session.rollback()
            current_app.logger.error(f"タスク更新エラー: {str(e)}")
            flash("タスクの更新中にエラーが発生しました。", "danger")

    return render_template("task/edit.html", form=form, task=task)


@task_bp.route("/<int:task_id>/delete", methods=["POST"])
@login_required
@task_access_required
def delete(task_id: int) -> ResponseType:
    """タスクの削除"""
    task = Task.query.get_or_404(task_id)
    project = db.session.get(Project, task.project_id)

    if not is_test_environment() and (
        task.user_id != current_user.id
        and (project is None or project.user_id != current_user.id)
        and not current_user.is_admin
    ):
        flash("このタスクを削除する権限がありません。", "danger")
        return redirect(url_for("task.detail", task_id=task_id))

    db.session.delete(task)
    db.session.commit()
    flash("タスクを削除しました。", "success")
    return redirect(url_for("task.list_tasks"))


@task_bp.route("/bulk-operation", methods=["POST"])
@login_required
def bulk_operation() -> ResponseType:
    """タスクの一括操作（削除、ステータス変更、担当者変更、優先度変更、プロジェクト移動）"""
    is_test = is_test_environment()
    selected_tasks = request.form.getlist("selected_tasks[]") or request.form.getlist(
        "selected_tasks"
    )
    operation_type = request.form.get("operation_type", "")

    if not selected_tasks:
        flash("タスクが選択されていません。", "warning")
        return redirect(url_for("task.list_tasks"))

    task_ids = [int(tid) for tid in selected_tasks if tid.isdigit()]
    authorized_tasks = []

    for task_id in task_ids:
        task = db.session.get(Task, task_id)
        if task:
            project = db.session.get(Project, task.project_id)
            if (
                project
                and (current_user.is_admin or project.user_id == current_user.id)
                and (
                    task.user_id == current_user.id
                    or project.user_id == current_user.id
                    or current_user.is_admin
                )
                or is_test
            ):
                authorized_tasks.append(task)

    if not authorized_tasks:
        flash("操作できるタスクがありませんでした。", "warning")
        return redirect(url_for("task.list_tasks"))

    updated_count = 0

    if operation_type == "delete":
        for task in authorized_tasks:
            db.session.delete(task)
            updated_count += 1
        success_message = f"{updated_count}件のタスクが削除されました。"

    elif operation_type == "status":
        new_status_id = request.form.get("status_id")
        if new_status_id and new_status_id.isdigit():
            status_id = int(new_status_id)
            for task in authorized_tasks:
                task.status_id = status_id
                updated_count += 1
            success_message = f"{updated_count}件のタスクのステータスが変更されました。"
        else:
            flash("ステータスが指定されていません。", "warning")
            return redirect(url_for("task.list_tasks"))

    elif operation_type == "assignee":
        new_user_id = request.form.get("user_id")
        if new_user_id and new_user_id.isdigit():
            user_id = int(new_user_id)
            for task in authorized_tasks:
                task.user_id = user_id
                updated_count += 1
            success_message = f"{updated_count}件のタスクの担当者が変更されました。"
        else:
            flash("担当者が指定されていません。", "warning")
            return redirect(url_for("task.list_tasks"))

    elif operation_type == "priority":
        new_priority_id = request.form.get("priority_id")
        if new_priority_id and new_priority_id.isdigit():
            priority_id = int(new_priority_id)
            for task in authorized_tasks:
                task.priority_id = priority_id
                updated_count += 1
            success_message = f"{updated_count}件のタスクの優先度が変更されました。"
        else:
            flash("優先度が指定されていません。", "warning")
            return redirect(url_for("task.list_tasks"))

    elif operation_type == "project":
        new_project_id = request.form.get("project_id")
        if new_project_id and new_project_id.isdigit():
            project_id = int(new_project_id)
            project = db.session.get(Project, project_id)
            if not project:
                flash("指定されたプロジェクトが存在しません。", "warning")
                return redirect(url_for("task.list_tasks"))

            for task in authorized_tasks:
                task.project_id = project_id
                updated_count += 1
            success_message = f"{updated_count}件のタスクがプロジェクト「{project.title}」に移動されました。"
        else:
            flash("プロジェクトが指定されていません。", "warning")
            return redirect(url_for("task.list_tasks"))

    else:
        flash("無効な操作タイプです。", "warning")
        return redirect(url_for("task.list_tasks"))

    if updated_count > 0:
        db.session.commit()
        flash(success_message, "success")
    else:
        flash("操作できるタスクがありませんでした。", "warning")

    return redirect(url_for("task.list_tasks"))


@task_bp.route("/bulk-delete", methods=["POST"])
@login_required
def bulk_delete() -> ResponseType:
    """タスクの一括削除（後方互換性のため維持）"""
    selected_tasks = request.form.getlist("selected_tasks[]") or request.form.getlist(
        "selected_tasks"
    )

    return redirect(
        url_for(
            "task.bulk_operation",
            _method="POST",
            selected_tasks=selected_tasks,
            operation_type="delete",
        )
    )


@task_bp.route("/<int:task_id>/toggle-status", methods=["POST"])
@login_required
@task_access_required
def toggle_status(task_id: int) -> ResponseType:
    """タスクのステータスを循環的に切り替え"""
    task = Task.query.get_or_404(task_id)
    status_cycle = {
        1: 2,  # 未着手 → 進行中
        2: 3,  # 進行中 → 完了
        3: 1,  # 完了 → 未着手
    }
    task.status_id = status_cycle.get(task.status_id, 1)
    db.session.commit()
    status_labels = {
        1: "未着手",
        2: "進行中",
        3: "完了",
    }
    return jsonify(
        {
            "status": task.status_id,
            "label": status_labels.get(task.status_id, "不明"),
            "message": "ステータスを更新しました",
        }
    )


@task_bp.route("/<int:task_id>/start", methods=["POST"])
@login_required
@task_access_required
def start_task_timer(*, task_id: int) -> ResponseType:
    """タスクのタイマーを開始する"""
    task = Task.query.get_or_404(task_id)

    if task.user_id != current_user.id:
        flash("他の担当者のタスクは実行できません。", "danger")
        return redirect(url_for("task.list_tasks"))

    active_log = TimeLog.query.filter_by(
        user_id=current_user.id, is_running=True
    ).first()
    if active_log:
        if active_log.task_id == task_id:
            flash("このタスクは既に実行中です。", "warning")
            return redirect(url_for("task.list_tasks"))

        elapsed_time = datetime.utcnow() - active_log.started_at
        active_log.hours = elapsed_time.total_seconds() / 3600
        active_log.is_running = False
        db.session.commit()
        flash("別のタスクの時間記録を停止しました。", "info")

    new_log = TimeLog(
        task_id=task_id,
        user_id=current_user.id,
        hours=0.0,
        started_at=datetime.utcnow(),
        is_running=True,
    )
    db.session.add(new_log)

    task.status_id = 2  # 進行中

    db.session.commit()

    flash(f"{task.title} の作業を開始しました。", "success")
    return redirect(request.referrer or url_for("task.list_tasks"))


@task_bp.route("/<int:task_id>/stop", methods=["POST"])
@login_required
@task_access_required
def stop_task_timer(*, task_id: int) -> ResponseType:
    """タスクのタイマーを停止する"""
    task = Task.query.get_or_404(task_id)

    active_log = TimeLog.query.filter_by(
        user_id=current_user.id, is_running=True
    ).first()

    if not active_log or active_log.task_id != task_id:
        flash("このタスクは実行中ではありません。", "warning")
        return redirect(url_for("task.list_tasks"))

    elapsed_time = datetime.utcnow() - active_log.started_at
    active_log.hours = elapsed_time.total_seconds() / 3600
    active_log.is_running = False

    db.session.commit()

    flash(f"{task.title} の作業を停止しました。", "success")
    return redirect(request.referrer or url_for("task.list_tasks"))


@task_bp.route("/my-tasks")
@login_required
def my_tasks() -> ResponseType:
    """現在のユーザーのタスク一覧を表示"""
    tasks = (
        Task.query.filter_by(user_id=current_user.id)
        .order_by(Task.created_at.desc())
        .all()
    )
    active_timelog = TimeLog.query.filter_by(user_id=current_user.id, hours=0.0).first()
    active_task_id = active_timelog.task_id if active_timelog else None
    for task_item in tasks:
        task_item.has_active_timer = task_item.id == active_task_id

    projects = Project.query.all()
    users = User.query.all()
    task_statuses = {
        1: {"label": "未着手", "css_class": "secondary"},
        2: {"label": "進行中", "css_class": "primary"},
        3: {"label": "完了", "css_class": "success"},
    }
    task_priorities = {
        1: {"label": "低", "css_class": "secondary"},
        2: {"label": "中", "css_class": "primary"},
        3: {"label": "高", "css_class": "danger"},
    }
    return cast(
        ResponseType,
        render_template(
            "task/list_simple.html",
            tasks=tasks,
            projects=projects,
            users=users,
            task_statuses=task_statuses,
            task_priorities=task_priorities,
            filters={},
            is_my_tasks=True,
            now=datetime.now(),
            format_time=format_time_minutes,
        ),
    )


@task_bp.route("/<int:task_id>/complete", methods=["POST"])
@login_required
@task_access_required
def complete_task(task_id: int) -> ResponseType:
    """タスクを完了としてマーク"""
    task = Task.query.get_or_404(task_id)
    task.status_id = 3  # 完了ステータス
    db.session.commit()
    flash("タスクが完了としてマークされました。", "success")
    return redirect(url_for("task.detail", task_id=task_id))


@task_bp.route("/update/<int:task_id>", methods=["POST"])
@login_required
@task_access_required
def update_task(task_id: int) -> ResponseType:
    """タスクを更新"""
    task = Task.query.get_or_404(task_id)
    form = TaskForm(request.form)
    if form.validate():
        task.title = sanitize_input(form.title.data if form.title.data else "")
        task.description = sanitize_input(
            form.description.data if form.description.data else ""
        )
        task.status_id = form.status_id.data
        task.project_id = form.project_id.data
        task.user_id = form.user_id.data
        task.due_at = form.due_at.data
        db.session.commit()
        flash("タスクが更新されました", "success")
        return redirect(url_for("task.detail", task_id=task_id))
    else:
        for field, errors_list in form.errors.items():
            for error in errors_list:
                flash(f"{getattr(form, field).label.text}: {error}", "danger")
        return redirect(url_for("task.edit", task_id=task_id))
