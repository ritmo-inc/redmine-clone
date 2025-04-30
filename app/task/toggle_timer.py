from datetime import datetime
from typing import Any, Callable, TypeVar, Union, cast

from flask import Blueprint, Response, jsonify
from flask_login import current_user, login_required
from werkzeug.wrappers.response import Response as WerkzeugResponse

from app import db
from app.task.model import Task
from app.timelog.model import ActivityType, TimeLog

F = TypeVar("F", bound=Callable[..., Any])

ResponseType = Union[str, WerkzeugResponse, tuple[Response, int]]


def toggle_timer_route(task_bp: Blueprint) -> None:
    """タスクのタイマー機能のルートを定義"""

    @task_bp.route("/<int:task_id>/toggle-timer", methods=["POST"])
    @login_required  # type: ignore
    def toggle_timer(task_id: int) -> ResponseType:
        """タスクのタイマーを開始/停止する"""
        task = Task.query.get_or_404(task_id)

        if task.user_id != current_user.id:
            return (
                jsonify(
                    {
                        "success": False,
                        "message": "他の担当者のタスクは実行できません。",
                    }
                ),
                403,
            )

        active_log = TimeLog.query.filter_by(user_id=current_user.id, hours=0.0).first()

        if active_log and active_log.task_id == task_id:
            elapsed_time = datetime.utcnow() - active_log.started_at
            active_log.hours = elapsed_time.total_seconds() / 3600  # 秒から時間に変換
            db.session.commit()

            return jsonify(
                {
                    "success": True,
                    "is_running": False,
                    "message": f"{task.title} の時間記録を停止しました。",
                    "task_id": task_id,
                    "elapsed_time": round(
                        elapsed_time.total_seconds() / 60
                    ),  # 分単位で返す
                }
            )
        elif active_log:
            old_task = Task.query.get(active_log.task_id)
            elapsed_time = datetime.utcnow() - active_log.started_at
            active_log.hours = elapsed_time.total_seconds() / 3600

            new_log = TimeLog(
                task_id=task_id,
                user_id=current_user.id,
                hours=0.0,
                activity_type=ActivityType.DEVELOPMENT,
            )
            db.session.add(new_log)
            db.session.commit()

            return jsonify(
                {
                    "success": True,
                    "is_running": True,
                    "message": f"{old_task.title} の時間記録を停止し、{task.title} の時間記録を開始しました。",
                    "task_id": task_id,
                }
            )
        else:
            new_log = TimeLog(
                task_id=task_id,
                user_id=current_user.id,
                hours=0.0,
                activity_type=ActivityType.DEVELOPMENT,
            )
            db.session.add(new_log)
            db.session.commit()

            return jsonify(
                {
                    "success": True,
                    "is_running": True,
                    "message": f"{task.title} の時間記録を開始しました。",
                    "task_id": task_id,
                }
            )
