from datetime import datetime, timedelta
from typing import cast

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app import db
from app.core.error_helpers import handle_database_error, validate_required_fields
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

            # 基本的なバリデーション（ヘルパー関数を使用）
            validation_error = validate_required_fields(
                {"タスク": task_id_str, "作業時間": hours_str}
            )
            if validation_error:
                flash(validation_error, "danger")
                return render_template("timelog/new.html", tasks=tasks)

            # バリデーション後の型安全なキャスト
            task_id = int(task_id_str)  # type: ignore
            hours = float(hours_str)  # type: ignore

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
            return handle_database_error(
                e,
                "作業ログ記録",
                "timelog.new_timelog",
                "作業ログの記録に失敗しました。",
            )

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
