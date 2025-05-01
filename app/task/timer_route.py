"""Task timer routes for the application."""

from datetime import datetime
from typing import Union

from flask import Blueprint, flash, jsonify, redirect, request, url_for
from flask_login import current_user, login_required
from flask import Response as FlaskResponse
from werkzeug.wrappers.response import Response as WerkzeugResponse

from app import db
from app.task.model import Task
from app.timelog.model import ActivityType, TimeLog

ResponseType = Union[str, FlaskResponse, WerkzeugResponse]


def register_timer_routes(task_bp: Blueprint) -> None:
    """タスクタイマー関連のルートを登録する"""

    @task_bp.route("/<int:task_id>/start", methods=["POST"])
    @login_required
    def start_timer(task_id: int) -> ResponseType:
        """タスクのタイマーを開始する"""
        task = Task.query.get_or_404(task_id)

        if task.user_id != current_user.id:
            flash("他の担当者のタスクは実行できません。", "danger")
            return redirect(url_for("task.list"))

        active_log = TimeLog.query.filter_by(user_id=current_user.id, hours=0.0).first()
        if active_log:
            if active_log.task_id == task_id:
                flash("このタスクは既に実行中です。", "warning")
                return redirect(url_for("task.list"))
            
            elapsed_time = datetime.utcnow() - active_log.started_at
            active_log.hours = elapsed_time.total_seconds() / 3600  # 秒から時間に変換
            db.session.commit()
            flash(f"別のタスクの時間記録を停止しました。", "info")

        started_at = None
        if request.form.get("started_at"):
            started_at = datetime.fromisoformat(request.form.get("started_at"))
        else:
            date_str = request.form.get("started_at_date")
            time_str = request.form.get("started_at_time")
            if date_str and time_str:
                started_at = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
            else:
                started_at = datetime.utcnow()

        comment = request.form.get("comment", "")

        new_log = TimeLog(
            task_id=task_id,
            user_id=current_user.id,
            hours=0.0,
            activity_type=ActivityType.DEVELOPMENT,
            started_at=started_at,
            comment=comment
        )
        db.session.add(new_log)
        
        current_user.run_task_id = task_id
        
        task.status_id = "in_progress"
        
        db.session.commit()
        
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return jsonify({
                "success": True,
                "message": f"{task.title} の時間記録を開始しました。"
            })
        
        flash(f"{task.title} の時間記録を開始しました。", "success")
        return redirect(request.referrer or url_for("task.list"))

    @task_bp.route("/<int:task_id>/stop", methods=["POST"])
    @login_required
    def stop_timer(task_id: int) -> ResponseType:
        """タスクのタイマーを停止する"""
        task = Task.query.get_or_404(task_id)
        
        active_log = TimeLog.query.filter_by(user_id=current_user.id, hours=0.0).first()
        
        if not active_log or active_log.task_id != task_id:
            flash("このタスクは実行中ではありません。", "warning")
            return redirect(url_for("task.list"))
        
        hours = 0.0
        if request.form.get("hours"):
            hours = float(request.form.get("hours"))
        else:
            hours_value = request.form.get("hours_value", "0")
            minutes_value = request.form.get("minutes_value", "0")
            
            try:
                hours = int(hours_value) + (int(minutes_value) / 60)
            except ValueError:
                elapsed_time = datetime.utcnow() - active_log.started_at
                hours = elapsed_time.total_seconds() / 3600
        
        comment = request.form.get("comment", active_log.comment)
        
        active_log.hours = hours
        active_log.comment = comment
        
        current_user.run_task_id = None
        
        db.session.commit()
        
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return jsonify({
                "success": True,
                "message": f"{task.title} の時間記録を停止しました。"
            })
        
        flash(f"{task.title} の時間記録を停止しました。", "success")
        return redirect(request.referrer or url_for("task.list"))
