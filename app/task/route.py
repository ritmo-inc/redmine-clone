from datetime import date, datetime

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy.exc import SQLAlchemyError

from app import db
from app.project.model import Project
from app.security import require_permission
from app.task.form import TaskForm
from app.task.model import Task, TaskStatus
from app.user.model import User

task_bp = Blueprint("task", __name__)
report_bp = Blueprint("report", __name__)


@task_bp.route("/task/new", methods=["GET", "POST"])
@login_required
@require_permission("create_task")
def create_task():
    try:
        form = TaskForm()
        form.project_id.choices = [
            (p.id, p.title) for p in Project.query.filter_by(status="active").all()
        ]
        form.user_id.choices = [
            (u.id, u.name) for u in User.query.filter_by(is_active=True).all()
        ]

        if form.validate_on_submit():
            task = Task(
                title=form.title.data,
                content=form.content.data,
                status_id=form.status_id.data,
                priority_id=form.priority_id.data,
                due_at=form.due_at.data,
                project_id=form.project_id.data,
                user_id=form.user_id.data,
                time=form.time.data,
                created_by=current_user.id,
            )
            db.session.add(task)
            db.session.commit()
            flash("タスクが作成されました！", "success")
            return redirect(url_for("task.task_list"))
    except Exception as e:
        db.session.rollback()
        flash("タスクの作成に失敗しました。", "danger")

    return render_template(
        "task/new.html", title="新規タスク作成", form=form, button_text="作成"
    )


@task_bp.route("/task/<int:task_id>")
@login_required
def task_detail(task_id):
    try:
        task = Task.query.get_or_404(task_id)
        return render_template("task/detail.html", title=task.title, task=task)
    except Exception as e:
        flash("タスクの詳細情報の取得に失敗しました。", "danger")
        return redirect(url_for("task.task_list"))


@task_bp.route("/task/<int:task_id>/update", methods=["GET", "POST"])
@login_required
@require_permission("edit_task")
def update_task(task_id):
    try:
        task = Task.query.get_or_404(task_id)
        if not current_user.can_edit_task(task):
            flash("このタスクを編集する権限がありません。", "danger")
            return redirect(url_for("task.task_detail", task_id=task_id))

        form = TaskForm()
        form.project_id.choices = [
            (p.id, p.title) for p in Project.query.filter_by(status="active").all()
        ]
        form.user_id.choices = [
            (u.id, u.name) for u in User.query.filter_by(is_active=True).all()
        ]

        if form.validate_on_submit():
            task.title = form.title.data
            task.content = form.content.data
            task.status_id = form.status_id.data
            task.priority_id = form.priority_id.data
            task.due_at = form.due_at.data
            task.project_id = form.project_id.data
            task.user_id = form.user_id.data
            task.time = form.time.data
            task.updated_at = datetime.utcnow()
            db.session.commit()
            flash("タスクが更新されました！", "success")
            return redirect(url_for("task.task_detail", task_id=task_id))
        elif request.method == "GET":
            form.title.data = task.title
            form.content.data = task.content
            form.status_id.data = task.status_id
            form.priority_id.data = task.priority_id
            form.due_at.data = task.due_at
            form.project_id.data = task.project_id
            form.user_id.data = task.user_id
            form.time.data = task.time

        return render_template(
            "task/edit.html",
            title="タスクを編集",
            form=form,
            task=task,
            button_text="更新",
        )
    except Exception as e:
        flash("タスクの更新に失敗しました。", "danger")
        return redirect(url_for("task.task_detail", task_id=task_id))


@task_bp.route("/task/<int:task_id>/delete", methods=["POST"])
@login_required
@require_permission("delete_task")
def delete_task(task_id):
    try:
        task = Task.query.get_or_404(task_id)
        if not current_user.can_delete_task(task):
            flash("このタスクを削除する権限がありません。", "danger")
            return redirect(url_for("task.task_detail", task_id=task_id))

        if task.start_at is not None:
            flash("進行中のタスクは削除できません。", "danger")
            return redirect(url_for("task.task_detail", task_id=task_id))

        if task.children:
            flash("子タスクが存在するため削除できません。", "danger")
            return redirect(url_for("task.task_detail", task_id=task_id))

        db.session.delete(task)
        db.session.commit()
        flash("タスクが削除されました！", "success")
        return redirect(url_for("task.task_list"))
    except Exception as e:
        db.session.rollback()
        flash("タスクの削除に失敗しました。", "danger")
        return redirect(url_for("task.task_list"))


@task_bp.route("/task/delete", methods=["POST"])
@login_required
@require_permission("delete_task")
def delete_tasks():
    task_ids = request.form.getlist("task_ids")
    if not task_ids:
        flash("削除するタスクが選択されていません。", "warning")
        return redirect(url_for("task.task_list"))

    try:
        with db.session.begin_nested():
            tasks = Task.query.filter(Task.id.in_(task_ids)).all()
            for task in tasks:
                if not current_user.can_delete_task(task):
                    flash(
                        f"タスク '{task.title}' を削除する権限がありません。", "danger"
                    )
                    return redirect(url_for("task.task_list"))

                if task.start_at is not None:
                    flash(
                        f"タスク '{task.title}' は進行中のため削除できません。",
                        "danger",
                    )
                    return redirect(url_for("task.task_list"))

                if task.children:
                    flash(
                        f"タスク '{task.title}' には子タスクが存在するため削除できません。",
                        "danger",
                    )
                    return redirect(url_for("task.task_list"))

                db.session.delete(task)

        db.session.commit()
        flash(f"{len(tasks)}件のタスクが削除されました！", "success")
    except Exception as e:
        db.session.rollback()
        flash("タスクの削除中にエラーが発生しました。", "danger")

    return redirect(url_for("task.task_list"))


@task_bp.route("/task/<int:task_id>/start", methods=["POST"])
@login_required
def start_task(task_id):
    try:
        task = Task.query.get_or_404(task_id)
        if task.user_id != current_user.id:
            flash("割り当てられていないタスクは開始できません。", "danger")
            return redirect(url_for("task.task_detail", task_id=task_id))

        # 既に進行中のタスクがある場合は停止
        running_tasks = Task.query.filter_by(
            user_id=current_user.id, start_at=None
        ).all()
        for running_task in running_tasks:
            running_task.stop_work()

        if not task.can_start():
            flash(
                "依存関係のあるタスクが完了していないため、開始できません。", "warning"
            )
            return redirect(url_for("task.task_detail", task_id=task_id))

        task.start_work()
        db.session.commit()
        flash("タスクの時間計測を開始しました！", "success")
    except Exception as e:
        db.session.rollback()
        flash("タスクの開始中にエラーが発生しました。", "danger")

    return redirect(url_for("task.task_detail", task_id=task_id))


@task_bp.route("/task/<int:task_id>/stop", methods=["POST"])
@login_required
def stop_task(task_id):
    try:
        task = Task.query.get_or_404(task_id)
        if task.user_id != current_user.id:
            flash("割り当てられていないタスクは停止できません。", "danger")
            return redirect(url_for("task.task_detail", task_id=task_id))

        if task.start_at:
            task.stop_work()
            db.session.commit()
            flash("タスクの時間計測を停止しました！", "success")
    except Exception as e:
        db.session.rollback()
        flash("タスクの停止中にエラーが発生しました。", "danger")

    return redirect(url_for("task.task_detail", task_id=task_id))


@task_bp.route("/task")
@login_required
def task_list():
    try:
        keyword = request.args.get("keyword", "")
        status = request.args.get("status", type=int)
        project = request.args.get("project", type=int)
        user = request.args.get("user", type=int)

        query = Task.query.order_by(Task.created_at.desc())

        if keyword:
            query = query.filter(Task.title.ilike(f"%{keyword}%"))
        if status is not None:
            query = query.filter_by(status_id=status)
        if project:
            query = query.filter_by(project_id=project)
        if user:
            query = query.filter_by(user_id=user)

        tasks = query.all()
        now = datetime.utcnow()

        tasks_data = [
            {
                "id": task.id,
                "title": task.title,
                "status": task.get_status_label(),
                "status_class": task.get_status_class(),
                "priority": task.get_priority_label(),
                "priority_class": task.get_priority_class(),
                "due_at": task.due_at,
                "time": task.time,
                "project": (
                    {"id": task.project.id, "title": task.project.title}
                    if task.project
                    else None
                ),
                "start_at": task.start_at,
            }
            for task in tasks
        ]

        return render_template(
            "task/list.html",
            tasks=tasks_data,
            selected_keyword=keyword,
            selected_status=status,
            selected_project=project,
            selected_user=user,
            status_choices=TaskStatus.choices(),
            projects=Project.query.filter_by(status="active").all(),
            users=User.query.filter_by(is_active=True).all(),
            now=now,
        )
    except Exception as e:
        flash("タスク一覧の取得に失敗しました。", "danger")
        return redirect(url_for("main.home"))


@report_bp.route("/report")
@login_required
@require_permission("view_reports")
def report():
    try:
        users = User.query.filter_by(is_active=True).all()
        return render_template("report.html", users=users)
    except Exception as e:
        flash("レポートの取得に失敗しました。", "danger")
        return redirect(url_for("main.home"))


@report_bp.route("/report/<int:user_id>")
@login_required
@require_permission("view_reports")
def user_report(user_id):
    try:
        user = User.query.get_or_404(user_id)
        tasks = Task.query.filter_by(user_id=user_id).all()
        total_time = sum(task.time for task in tasks if task.time is not None)
        return render_template(
            "user_report.html", user=user, tasks=tasks, total_time=total_time
        )
    except Exception as e:
        flash("ユーザーレポートの取得に失敗しました。", "danger")
        return redirect(url_for("report.report"))
