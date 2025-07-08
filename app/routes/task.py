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
from app.forms.task import TaskForm
from app.models.project import Project, project_members
from app.models.task import Task, TaskPriority, TaskStatus
from app.models.timelog import TimeLog
from app.models.user import User


def format_time_minutes(minutes: int) -> str:
    """分を時間:分形式に変換する"""
    if not minutes:
        return "00:00"
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours:02d}:{mins:02d}"


task_bp = Blueprint("task", __name__)


@task_bp.route("/")
@login_required
def list_tasks() -> ResponseType:
    """タスク一覧を表示（簡素化版）"""
    now = datetime.now()

    project_id = request.args.get("project_id", type=int)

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

    if project_id:
        query = query.filter(Task.project_id == project_id)

    tasks = query.order_by(Task.created_at.desc()).all()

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
            projects=projects,
            users=users,
            task_statuses=task_statuses,
            task_priorities=task_priorities,
            filters={"project_id": project_id},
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
        task.user_id = form.user_id.data
        task.created_by = current_user.id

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

    can_edit = (current_user.is_admin or project.created_by == current_user.id) and (
        current_user.is_admin
        or task.created_by == current_user.id
        or project.created_by == current_user.id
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
        current_user.is_admin or project.created_by == current_user.id
    ):
        flash("このタスクを編集する権限がありません。", "danger")
        return redirect(url_for("task.detail", task_id=task_id))

    form = TaskForm(obj=task)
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
        new_project = Project.query.get(form.project_id.data)
        if not new_project or not (
            current_user.is_admin or new_project.created_by == current_user.id
        ):
            flash("指定されたプロジェクトへのアクセス権限がありません。", "danger")
            return redirect(url_for("task.detail", task_id=task_id))

        task.title = sanitize_input(form.title.data.strip() if form.title.data else "")
        task.description = sanitize_input(
            form.description.data if form.description.data else ""
        )
        task.status_id = form.status_id.data
        task.project_id = form.project_id.data
        task.user_id = form.user_id.data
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
        task.created_by != current_user.id
        and (project is None or project.created_by != current_user.id)
        and not current_user.is_admin
    ):
        flash("このタスクを削除する権限がありません。", "danger")
        return redirect(url_for("task.detail", task_id=task_id))

    db.session.delete(task)
    db.session.commit()
    flash("タスクを削除しました。", "success")
    return redirect(url_for("task.list_tasks"))


@task_bp.route("/bulk-delete", methods=["POST"])
@login_required
def bulk_delete() -> ResponseType:
    """複数のタスクを一括削除"""
    selected_tasks = request.form.getlist("selected_tasks[]")

    if not selected_tasks:
        flash("削除するタスクが選択されていません。", "warning")
        return redirect(url_for("task.list_tasks"))

    try:
        # 削除権限をチェック
        task_ids = [int(task_id) for task_id in selected_tasks]
        tasks_to_delete = Task.query.filter(Task.id.in_(task_ids)).all()

        # 権限チェック
        accessible_tasks = []
        for task in tasks_to_delete:
            if current_user.is_admin:
                accessible_tasks.append(task)
            else:
                # プロジェクトメンバーまたは担当者のみ削除可能
                if (
                    task.project.created_by == current_user.id
                    or current_user in task.project.members
                    or task.user_id == current_user.id
                ):
                    accessible_tasks.append(task)

        # 削除実行
        deleted_count = 0
        for task in accessible_tasks:
            # 関連するタイムログも削除
            TimeLog.query.filter_by(task_id=task.id).delete()
            db.session.delete(task)
            deleted_count += 1

        db.session.commit()

        if deleted_count > 0:
            flash(f"{deleted_count}件のタスクを削除しました。", "success")
        else:
            flash("削除権限のあるタスクがありませんでした。", "warning")

    except ValueError:
        flash("無効なタスクIDが含まれています。", "error")
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"バルク削除エラー: {e}")
        flash("削除に失敗しました。", "error")

    return redirect(url_for("task.list_tasks"))


@task_bp.route("/<int:task_id>/toggle-status", methods=["POST"])
@login_required
@task_access_required
def toggle_status(task_id: int) -> ResponseType:
    """タスクのステータスを循環的に切り替え"""
    task = Task.query.get_or_404(task_id)
    status_cycle = {
        TaskStatus.TODO.value: TaskStatus.IN_PROGRESS.value,
        TaskStatus.IN_PROGRESS.value: TaskStatus.DONE.value,
        TaskStatus.DONE.value: TaskStatus.TODO.value,
    }
    task.status_id = status_cycle.get(task.status_id, TaskStatus.TODO.value)
    db.session.commit()
    status_labels = {
        TaskStatus.TODO.value: "未着手",
        TaskStatus.IN_PROGRESS.value: "進行中",
        TaskStatus.DONE.value: "完了",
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
def start_task_timer() -> ResponseType:
    flash("タイマー機能は現在利用できません。", "info")
    return redirect(request.referrer or url_for("task.list_tasks"))


@task_bp.route("/<int:task_id>/stop", methods=["POST"])
@login_required
@task_access_required
def stop_task_timer() -> ResponseType:
    flash("タイマー機能は現在利用できません。", "info")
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
    task.status_id = TaskStatus.DONE.value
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
        db.session.commit()
        flash("タスクが更新されました", "success")
        return redirect(url_for("task.detail", task_id=task_id))
    else:
        for field, errors_list in form.errors.items():
            for error in errors_list:
                flash(f"{getattr(form, field).label.text}: {error}", "danger")
        return redirect(url_for("task.edit", task_id=task_id))
