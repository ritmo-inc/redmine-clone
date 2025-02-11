from datetime import datetime

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app import db
from app.project.model import Project
from app.task.form import TaskForm
from app.task.model import Task
from app.user.model import User

task_bp = Blueprint("task", __name__)


@task_bp.route("/task/new", methods=["GET", "POST"])
@login_required
def new_task():
    form = TaskForm()
    form.project_id.choices = [(p.id, p.title) for p in Project.query.all()]
    form.user_id.choices = [(u.id, u.name) for u in User.query.all()]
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
        )
        db.session.add(task)
        db.session.commit()
        flash("タスクが作成されました！", "success")
        return redirect(url_for("main.home"))
    return render_template(
        "task/edit.html", title="タスクを追加", form=form, button_text="追加"
    )


@task_bp.route("/task/<int:task_id>")
@login_required
def task(task_id):
    task = Task.query.get_or_404(task_id)
    return render_template("task/detail.html", title=task.title, task=task)


@task_bp.route("/task/<int:task_id>/update", methods=["GET", "POST"])
@login_required
def update_task(task_id):
    task = Task.query.get_or_404(task_id)
    form = TaskForm()
    form.project_id.choices = [(p.id, p.title) for p in Project.query.all()]
    form.user_id.choices = [(u.id, u.name) for u in User.query.all()]
    if form.validate_on_submit():
        task.title = form.title.data
        task.content = form.content.data
        task.status_id = form.status_id.data
        task.priority_id = form.priority_id.data
        task.due_at = form.due_at.data
        task.project_id = form.project_id.data
        task.user_id = form.user_id.data
        task.time = form.time.data
        db.session.commit()
        flash("タスクが更新されました！", "success")
        return redirect(url_for("task.task", task_id=task.id))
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
        "task/edit.html", title="タスクを編集", form=form, button_text="更新"
    )


@task_bp.route("/task/<int:task_id>/delete", methods=["POST"])
@login_required
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    if task.user_id != current_user:
        abort(403)
    db.session.delete(task)
    db.session.commit()
    flash("タスクが削除されました！", "success")
    return redirect(url_for("main.home"))


@task_bp.route("/task/delete", methods=["POST"])
@login_required
def delete_tasks():
    task_ids = request.json.get("task_ids", [])
    tasks = Task.query.filter(
        Task.id.in_(task_ids), Task.user_id == current_user.id
    ).all()
    for task in tasks:
        db.session.delete(task)
    db.session.commit()
    flash("選択したタスクが削除されました！", "success")
    return "", 204


@task_bp.route("/task/<int:task_id>/start", methods=["POST"])
@login_required
def start_task(task_id):
    task = Task.query.get_or_404(task_id)
    if task.user_id != current_user.id:
        abort(403)
    task.status_id = Task.STATUS_IN_PROGRESS
    task.start_at = datetime.utcnow()
    db.session.commit()
    return "", 204


@task_bp.route("/task/<int:task_id>/stop", methods=["POST"])
@login_required
def stop_task(task_id):
    task = Task.query.get_or_404(task_id)
    if task.user_id != current_user.id:
        abort(403)
    if task.start_at:
        elapsed = (datetime.utcnow() - task.start_at).total_seconds() / 60
        task.time += int(elapsed)
    task.status_id = Task.STATUS_WAITING
    task.start_at = None
    db.session.commit()
    return "", 204


@task_bp.route("/task")
@login_required
def task_list():
    query = Task.query.filter_by(user_id=current_user.id)
    # Apply filters
    status = request.args.get("status", type=int)
    if status:
        query = query.filter_by(status_id=status)
    project_id = request.args.get("project", type=int)
    if project_id:
        query = query.filter_by(project_id=project_id)
    keyword = request.args.get("keyword")
    if keyword:
        query = query.filter(
            Task.title.contains(keyword) | Task.content.contains(keyword)
        )
    user_id = request.args.get("user", type=int)
    if user_id:
        query = query.filter_by(user_id=user_id)

    tasks = query.all()
    return render_template(
        "task/list.html",
        tasks=tasks,
        users=User.query.all(),
        projects=Project.query.all(),
        status_choices=Task.STATUS_CHOICES,
        now=datetime.utcnow(),
    )
