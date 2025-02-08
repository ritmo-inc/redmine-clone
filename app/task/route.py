from flask import Blueprint, render_template, url_for, flash, redirect, request, abort
from app import db
from app.tasks.form import TaskForm
from app.tasks.model import Task
from flask_login import current_user, login_required

tasks = Blueprint("tasks", __name__)


@tasks.route("/task/new", methods=["GET", "POST"])
@login_required
def new_task():
    form = TaskForm()
    if form.validate_on_submit():
        task = Task(
            title=form.title.data, content=form.content.data, author=current_user
        )
        db.session.add(task)
        db.session.commit()
        flash("タスクが作成されました！", "success")
        return redirect(url_for("main.home"))
    return render_template(
        "edit_task.html", title="タスクを追加", form=form, button_text="追加"
    )


@tasks.route("/task/<int:task_id>")
@login_required
def task(task_id):
    task = Task.query.get_or_404(task_id)
    return render_template("task.html", title=task.title, task=task)


@tasks.route("/task/<int:task_id>/update", methods=["GET", "POST"])
@login_required
def update_task(task_id):
    task = Task.query.get_or_404(task_id)
    if task.author != current_user:
        abort(403)
    form = TaskForm()
    if form.validate_on_submit():
        task.title = form.title.data
        task.content = form.content.data
        db.session.commit()
        flash("タスクが更新されました！", "success")
        return redirect(url_for("tasks.task", task_id=task.id))
    elif request.method == "GET":
        form.title.data = task.title
        form.content.data = task.content
    return render_template(
        "edit_task.html", title="タスクを編集", form=form, button_text="更新"
    )


@tasks.route("/task/<int:task_id>/delete", methods=["POST"])
@login_required
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    if task.author != current_user:
        abort(403)
    db.session.delete(task)
    db.session.commit()
    flash("タスクが削除されました！", "success")
    return redirect(url_for("main.home"))


@tasks.route("/tasks")
@login_required
def task_list():
    tasks = Task.query.filter_by(author=current_user).all()
    form = TaskForm()
    return render_template("task_list.html", tasks=tasks, form=form)


@tasks.route("/tasks/delete_all", methods=["POST"])
@login_required
def delete_all_tasks():
    Task.query.filter_by(author=current_user).delete()
    db.session.commit()
    flash("すべてのタスクが削除されました！", "success")
    return redirect(url_for("main.home"))
