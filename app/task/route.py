from datetime import datetime

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app import db
from app.project.model import Project
from app.task.form import TaskForm
from app.task.model import Task
from app.user.model import User

task_bp = Blueprint("task", __name__)
report_bp = Blueprint("report", __name__)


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
        return redirect(url_for("task.task_list"))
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
        return redirect(url_for("task.task_list"))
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
    db.session.delete(task)
    db.session.commit()
    flash("タスクが削除されました！", "success")
    return redirect(url_for("task.task_list"))


@task_bp.route("/task/delete", methods=["POST"])
@login_required
def delete_tasks():
    task_ids = request.form.getlist("task_ids")
    for task_id in task_ids:
        task = Task.query.get_or_404(task_id)
        db.session.delete(task)
    db.session.commit()
    flash("選択したタスクが削除されました！", "success")
    return redirect(url_for("task.task_list"))


@task_bp.route("/task/<int:task_id>/start", methods=["POST"])
@login_required
def start_task(task_id):
    task = Task.query.get_or_404(task_id)
    if task.user_id != current_user.id:
        abort(403)
    task.start_at = datetime.utcnow()
    db.session.commit()
    flash("タスクの時間計測を開始しました！", "success")
    return redirect(url_for("task.task_list"))


@task_bp.route("/task/<int:task_id>/stop", methods=["POST"])
@login_required
def stop_task(task_id):
    task = Task.query.get_or_404(task_id)
    if task.user_id != current_user.id:
        abort(403)
    if task.start_at:
        task.time += (datetime.utcnow() - task.start_at).seconds // 60
        task.start_at = None
        db.session.commit()
        flash("タスクの時間計測を停止しました！", "success")
    return redirect(url_for("task.task_list"))


@task_bp.route("/task")
@login_required
def task_list():
    keyword = request.args.get("keyword", "")
    status = request.args.get("status", type=int)
    project = request.args.get("project", type=int)
    user = request.args.get("user", type=int)

    query = Task.query

    if keyword:
        query = query.filter(Task.title.contains(keyword))

    if status:
        query = query.filter_by(status_id=status)

    if project:
        query = query.filter_by(project_id=project)

    if user:
        query = query.filter_by(user_id=user)

    tasks = query.all()
    form = TaskForm()
    form.project_id.choices = [(p.id, p.title) for p in Project.query.all()]
    form.user_id.choices = [(u.id, u.name) for u in User.query.all()]

    tasks_data = []
    for task in tasks:
        task_dict = {
            "id": task.id,
            "title": task.title,
            "status": task.get_status_label(),
            "priority": task.get_priority_label(),
            "due_at": task.due_at.strftime("%Y-%m-%d") if task.due_at else None,
            "time": task.time,
            "project": None
        }
        if task.project:
            task_dict["project"] = {
                "id": task.project.id,
                "title": task.project.title
            }
        tasks_data.append(task_dict)

    return render_template(
        "task/list.html",
        tasks=tasks_data,
        form=form,
        selected_keyword=keyword,
        selected_status=status,
        selected_project=project,
        selected_user=user,
        status_choices=Task.STATUS_CHOICES,
        projects=Project.query.all(),
        users=User.query.all(),
    )


@report_bp.route("/report")
@login_required
def report():
    users = User.query.all()
    return render_template("report.html", users=users)


@report_bp.route("/report/<int:user_id>")
@login_required
def user_report(user_id):
    user = User.query.get_or_404(user_id)
    tasks = Task.query.filter_by(user_id=user_id).all()
    total_time = sum(task.time for task in tasks)
    return render_template(
        "user_report.html", user=user, tasks=tasks, total_time=total_time
    )
