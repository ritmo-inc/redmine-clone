from flask import Blueprint, render_template, url_for, flash, redirect, request, abort
from app import db
from app.time_tracking.models import TimeEntry
from app.tasks.model import Task
from flask_login import current_user, login_required
from datetime import datetime

time_tracking = Blueprint("time_tracking", __name__)


@time_tracking.route("/task/<int:task_id>/start", methods=["POST"])
@login_required
def start_task(task_id):
    task = Task.query.get_or_404(task_id)
    if task.author != current_user:
        abort(403)
    time_entry = TimeEntry(task_id=task.id)
    db.session.add(time_entry)
    db.session.commit()
    flash("タスクが開始されました！", "success")
    return redirect(url_for("tasks.task", task_id=task.id))


@time_tracking.route("/task/<int:task_id>/stop", methods=["POST"])
@login_required
def stop_task(task_id):
    task = Task.query.get_or_404(task_id)
    if task.author != current_user:
        abort(403)
    time_entry = TimeEntry.query.filter_by(task_id=task.id, end_time=None).first()
    if time_entry:
        time_entry.end_time = datetime.utcnow()
        time_entry.duration = (
            time_entry.end_time - time_entry.start_time
        ).total_seconds()
        db.session.commit()
        flash("タスクが停止されました！", "success")
    return redirect(url_for("tasks.task", task_id=task.id))
