"""API endpoints for tasks."""

from typing import Tuple, Union

from flask import Blueprint, Response, jsonify, request
from flask_login import current_user, login_required

from app import db
from app.project.model import Project
from app.task.model import Task
from app.timelog.model import TimeLog

api_task_bp = Blueprint("api_task", __name__, url_prefix="/api/tasks")


@api_task_bp.route("/", methods=["GET"])
@login_required
def get_tasks() -> Union[Response, Tuple[Response, int]]:
    """タスク一覧を取得するAPIエンドポイント"""
    if current_user.is_admin:
        query = Task.query
    else:
        query = Task.query.join(Project).filter(
            (Project.created_by == current_user.id)
            | (Project.members.any(id=current_user.id))
            | (Task.user_id == current_user.id)  # 自分に割り当てられたタスクも表示
        )

    project_id = request.args.get("project_id", type=int)
    status_id = request.args.get("status_id", type=str)
    priority_id = request.args.get("priority_id", type=str)
    user_id = request.args.get("user_id", type=int)

    if project_id:
        query = query.filter(Task.project_id == project_id)
    if status_id:
        query = query.filter(Task.status_id == status_id)
    if priority_id:
        query = query.filter(Task.priority_id == priority_id)
    if user_id:
        query = query.filter(Task.user_id == user_id)

    sort_by = request.args.get("sort_by", "created_at")
    sort_order = request.args.get("sort_order", "desc")

    if sort_order == "asc":
        query = query.order_by(getattr(Task, sort_by).asc())
    else:
        query = query.order_by(getattr(Task, sort_by).desc())

    tasks = query.all()
    return jsonify([task.to_dict() for task in tasks])


@api_task_bp.route("/<int:task_id>", methods=["GET"])
@login_required
def get_task(task_id: int) -> Union[Response, Tuple[Response, int]]:
    """タスク詳細を取得するAPIエンドポイント"""
    task = Task.query.get_or_404(task_id)

    project = Project.query.get(task.project_id)
    if not project or not (
        current_user.is_admin
        or project.created_by == current_user.id
        or project.is_member(current_user)
    ):
        return jsonify({"error": "このタスクにアクセスする権限がありません。"}), 403

    return jsonify(task.to_dict())


@api_task_bp.route("/<int:task_id>/timer", methods=["PUT"])
@login_required
def toggle_timer(task_id: int) -> Union[Response, Tuple[Response, int]]:
    """タスクのタイマーを切り替えるAPIエンドポイント"""
    task = Task.query.get_or_404(task_id)

    if task.user_id != current_user.id:
        return jsonify({"error": "他の担当者のタスクは実行できません。"}), 403

    active_log = TimeLog.query.filter_by(user_id=current_user.id, hours=0.0).first()

    if active_log and active_log.task_id == task_id:
        from datetime import datetime

        elapsed_time = datetime.utcnow() - active_log.started_at
        active_log.hours = elapsed_time.total_seconds() / 3600  # 秒から時間に変換
        current_user.run_task_id = None
        db.session.commit()
        return jsonify(
            {
                "success": True,
                "message": f"{task.title} の時間記録を停止しました。",
                "action": "stop",
                "task": task.to_dict(),
            }
        )
    else:
        if active_log:
            from datetime import datetime

            elapsed_time = datetime.utcnow() - active_log.started_at
            active_log.hours = elapsed_time.total_seconds() / 3600
            db.session.commit()

        from datetime import datetime

        from app.timelog.model import ActivityType

        new_log = TimeLog(
            task_id=task_id,
            user_id=current_user.id,
            hours=0.0,
            activity_type=ActivityType.DEVELOPMENT,
            started_at=datetime.utcnow(),
        )
        db.session.add(new_log)
        current_user.run_task_id = task_id
        task.status_id = "in_progress"
        db.session.commit()

        return jsonify(
            {
                "success": True,
                "message": f"{task.title} の時間記録を開始しました。",
                "action": "start",
                "task": task.to_dict(),
            }
        )


@api_task_bp.route("/bulk-delete", methods=["DELETE"])
@login_required
def bulk_delete() -> Union[Response, Tuple[Response, int]]:
    """タスクの一括削除APIエンドポイント"""
    task_ids = request.json.get("task_ids", []) if request.json else []
    if not task_ids:
        return jsonify({"error": "タスクが選択されていません。"}), 400

    tasks_to_delete = []
    for task_id in task_ids:
        try:
            task_id_int = int(task_id)
            task = db.session.get(Task, task_id_int)
            if task:
                project = db.session.get(Project, task.project_id)
                if (
                    project
                    and (
                        current_user.is_admin
                        or project.created_by == current_user.id
                        or project.is_member(current_user)
                    )
                    and (
                        task.created_by == current_user.id
                        or project.created_by == current_user.id
                        or current_user.is_admin
                    )
                ):
                    tasks_to_delete.append(task)
        except (ValueError, TypeError):
            pass

    deleted_count = 0
    for task in tasks_to_delete:
        db.session.delete(task)
        deleted_count += 1

    db.session.commit()
    return jsonify(
        {"success": True, "message": f"{deleted_count}件のタスクが削除されました。"}
    )
