from datetime import datetime, timedelta
from typing import cast

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app import db
from app.core.types import ResponseType
from app.models.task import Task
from app.models.timelog import ActivityType, TimeLog

timelog_bp = Blueprint("timelog", __name__, url_prefix="/timelog")


@timelog_bp.route("/new", methods=["GET", "POST"])
@login_required
def new_timelog() -> ResponseType:
    """作業ログを新規作成 (YAGNI法則に基づいて簡素化)"""
    tasks = Task.query.filter_by(user_id=current_user.id).all()

    if request.method == "POST":
        try:
            task_id_str = request.form.get("task_id")
            hours_str = request.form.get("hours")
            comment = request.form.get("comment", "")
            activity_type_str = request.form.get("activity_type", "development")

            if not task_id_str or not hours_str:
                flash("タスクと作業時間を入力してください。", "danger")
                return render_template("timelog/new.html", tasks=tasks)

            task_id = int(task_id_str)
            hours = float(hours_str)

            activity_type = ActivityType(activity_type_str)
            task = Task.query.get_or_404(task_id)

            if task.user_id != current_user.id:
                flash("このタスクへのアクセス権がありません", "danger")
                return render_template("timelog/new.html", tasks=tasks)

            # 新しいタイムログを作成
            new_log = TimeLog()
            new_log.task_id = task_id
            new_log.user_id = current_user.id
            new_log.hours = hours
            new_log.comment = comment
            new_log.activity_type = activity_type
            new_log.started_at = datetime.utcnow() - timedelta(hours=hours)

            db.session.add(new_log)
            db.session.commit()

            flash("作業ログが記録されました", "success")
            return cast(ResponseType, redirect(url_for("task.detail", task_id=task_id)))
        except ValueError:
            flash("タスクIDまたは作業時間の形式が正しくありません。", "danger")
        except Exception as e:
            db.session.rollback()
            flash(f"作業ログの記録に失敗しました: {str(e)}", "danger")

    return render_template("timelog/new.html", tasks=tasks)


@timelog_bp.route("/task/<int:task_id>")
@login_required
def task_logs(task_id: int) -> str:
    """タスクのタイムログ一覧 (簡素化)"""
    task = Task.query.get_or_404(task_id)
    if task.user_id != current_user.id and not current_user.is_admin:
        abort(403)

    logs = (
        TimeLog.query.filter_by(task_id=task_id)
        .order_by(TimeLog.started_at.desc())
        .all()
    )

    total_hours = sum(log.hours for log in logs if log.hours is not None)
    total_time = timedelta(hours=total_hours)

    return render_template(
        "timelog/task_logs.html", task=task, logs=logs, total_time=total_time
    )
