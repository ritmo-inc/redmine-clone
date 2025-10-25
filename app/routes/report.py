"""
作業レポート機能

タスクの進捗状況や統計情報を表示する機能を提供します。
"""

from datetime import datetime, timedelta

from flask import Blueprint, render_template, flash, redirect, url_for, current_app
from flask_login import current_user, login_required

from app.models.task import Task, TaskStatus

# Blueprint（機能のまとまり）を作成
report_bp = Blueprint("report", __name__, url_prefix="/report")


@report_bp.route("/")
@login_required
def index():
    """
    作業レポート画面

    自分のタスク統計を計算して表示
    """

    try:
        # === 基本統計の計算 ===

        # 自分が担当しているタスクを取得
        my_tasks = Task.query.filter_by(assignee_id=current_user.id).all()

        # 基本統計を計算
        total_tasks = len(my_tasks)
        done_tasks = len([t for t in my_tasks if t.status == TaskStatus.DONE])

        # 完了率を計算（0で割らないように注意）
        completion_rate = 0
        if total_tasks > 0:
            completion_rate = round((done_tasks / total_tasks) * 100, 1)

        # 今日の日付
        today = datetime.now().strftime("%Y年%m月%d日")

        # 作業時間の合計（time_spentフィールドがあれば）
        total_work_hours = sum(task.time_spent or 0 for task in my_tasks)

        return render_template(
            "report/dashboard.html",
        total_tasks=total_tasks,
        done_tasks=done_tasks,
            completion_rate=completion_rate,
            today=today,
            total_work_hours=total_work_hours,
        )
    except Exception as e:
        current_app.logger.error(f"Report error: {str(e)}")
        flash("レポートの読み込み中にエラーが発生しました。", "error")
        return redirect(url_for("dashboard.index"))


@report_bp.route("/weekly")
@login_required
def weekly_report():
    """
    今週の統計

    今週作成・完了したタスクの統計を表示
    """

    try:
        # 今週の開始日を計算
        today = datetime.now()
        week_start = today - timedelta(days=today.weekday())

        # 今週作成されたタスク
        tasks_created_this_week = Task.query.filter(
            Task.user_id == current_user.id, Task.created_at >= week_start
        ).count()

        # 今週完了したタスク
        tasks_completed_this_week = Task.query.filter(
            Task.assignee_id == current_user.id,
            Task.status == TaskStatus.DONE,
            Task.updated_at >= week_start,
        ).count()

        return render_template(
            "report/weekly.html",
            tasks_created=tasks_created_this_week,
            tasks_completed=tasks_completed_this_week,
            week_start=week_start.strftime("%Y年%m月%d日"),
            today=today.strftime("%Y年%m月%d日"),
        )
    except Exception as e:
        current_app.logger.error(f"Weekly report error: {str(e)}")
        flash("週次レポートの読み込み中にエラーが発生しました。", "error")
        return redirect(url_for("dashboard.index"))
