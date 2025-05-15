"""Task timer routes for the application."""

from datetime import datetime

from flask import Blueprint, flash, jsonify, redirect, url_for
from flask_login import current_user, login_required

from app import db
from app.core.types import ResponseType
from app.task.model import Task
from app.timelog.model import TimeLog


def register_timer_routes(task_bp: Blueprint) -> None:
    """タスクタイマー関連のルートを登録する"""

    @task_bp.route("/<int:task_id>/start", methods=["GET", "POST"])
    @login_required  # type: ignore
    def start_task_timer(task_id: int) -> ResponseType:
        """タスクのタイマーを開始する"""
        task = Task.query.get_or_404(task_id)

        if task.user_id != current_user.id:
            flash("他の担当者のタスクは実行できません。", "danger")
            return redirect(url_for("task.list_tasks"))

        active_log = TimeLog.query.filter_by(
            user_id=current_user.id, is_running=True
        ).first()
        if active_log:
            if active_log.task_id == task_id:
                flash("このタスクは既に実行中です。", "warning")
                return redirect(url_for("task.list_tasks"))

            # 現在実行中のタスクのタイマーを停止
            elapsed_time = datetime.utcnow() - active_log.started_at
            active_log.hours = elapsed_time.total_seconds() / 3600
            db.session.commit()
            flash("別のタスクの時間記録を停止しました。", "info")

        # 新しいタイムログを作成
        new_log = TimeLog(
            task_id=task_id,
            user_id=current_user.id,
            hours=0.0,
            started_at=datetime.utcnow(),
            is_running=True,
        )
        db.session.add(new_log)

        # タスクのステータスを進行中に設定
        task.status_id = 2  # 進行中

        db.session.commit()

        flash(f"{task.title} の作業を開始しました。", "success")
        return redirect(url_for("task.list_tasks"))

    @task_bp.route("/<int:task_id>/stop", methods=["GET", "POST"])
    @login_required  # type: ignore
    def stop_task_timer(task_id: int) -> ResponseType:
        """タスクのタイマーを停止する"""
        task = Task.query.get_or_404(task_id)

        active_log = TimeLog.query.filter_by(
            user_id=current_user.id, is_running=True
        ).first()

        if not active_log or active_log.task_id != task_id:
            flash("このタスクは実行中ではありません。", "warning")
            return redirect(url_for("task.list_tasks"))

        # 経過時間を計算
        elapsed_time = datetime.utcnow() - active_log.started_at
        active_log.hours = elapsed_time.total_seconds() / 3600
        active_log.is_running = False
        
        # タスクのステータスを未着手に戻す
        other_active_logs = TimeLog.query.filter_by(
            task_id=task_id, is_running=True
        ).count()
        
        if other_active_logs == 0:
            task.status_id = 1  # 未着手
        
        db.session.commit()

        flash(f"{task.title} の作業を停止しました。", "success")
        return redirect(url_for("task.list_tasks"))

    @task_bp.route("/api/<int:task_id>/timer-status", methods=["GET"])
    @login_required  # type: ignore
    def get_timer_status(task_id: int) -> ResponseType:
        """タスクのタイマー状態をJSON形式で返す"""
        Task.query.get_or_404(task_id)

        active_log = TimeLog.query.filter_by(
            task_id=task_id, user_id=current_user.id, is_running=True
        ).first()

        if active_log:
            return jsonify(
                {
                    "task_id": task_id,
                    "is_running": True,
                    "started_at": active_log.started_at.isoformat(),
                    "elapsed_seconds": (
                        datetime.utcnow() - active_log.started_at
                    ).total_seconds(),
                }
            )
        else:
            return jsonify({"task_id": task_id, "is_running": False})
