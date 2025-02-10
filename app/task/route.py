from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app import db
from app.task.form import TaskForm
from app.task.model import Task

task_bp = Blueprint("task", __name__)


@task_bp.route("/task/new", methods=["GET", "POST"])
@login_required
def new_task():
    form = TaskForm()
    if form.validate_on_submit():
        task = Task(
            title=form.title.data, content=form.content.data, user_id=current_user
        )
        db.session.add(task)
        db.session.commit()
        flash("タスクが作成されました！", "success")
        return redirect(url_for("main.home"))
    return render_template(
        "edit_task.html", title="タスクを追加", form=form, button_text="追加"
    )


@task_bp.route("/task/<int:task_id>")
@login_required
def task(task_id):
    task = Task.query.get_or_404(task_id)
    return render_template("task.html", title=task.title, task=task)


@task_bp.route("/task/<int:task_id>/update", methods=["GET", "POST"])
@login_required
def update_task(task_id):
    task = Task.query.get_or_404(task_id)
    if task.user_id != current_user:
        abort(403)
    form = TaskForm()
    if form.validate_on_submit():
        task.title = form.title.data
        task.content = form.content.data
        db.session.commit()
        flash("タスクが更新されました！", "success")
        return redirect(url_for("task.task", task_id=task.id))
    elif request.method == "GET":
        form.title.data = task.title
        form.content.data = task.content
    return render_template(
        "edit_task.html", title="タスクを編集", form=form, button_text="更新"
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


@task_bp.route("/task")
@login_required
def task_list():
    task = Task.query.filter_by(user_id=current_user.id).all()
    form = TaskForm()
    return render_template("task_list.html", task=task, form=form)
