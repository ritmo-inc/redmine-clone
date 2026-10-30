"""
作業レポート機能

タスクの進捗状況や統計情報を表示する機能を提供します。
"""

from datetime import datetime, timedelta

from flask import Blueprint, render_template
from flask_login import current_user, login_required
from sqlalchemy import func

from app import db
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

    # === 基本統計の計算 ===

    # 自分が担当しているタスクを取得
    my_tasks = (
        db.session.execute(db.select(Task).filter_by(assignee_id=current_user.id))
        .scalars()
        .all()
    )

    # 基本統計を計算
    total_tasks = len(my_tasks)
    done_tasks = len([t for t in my_tasks if t.status == TaskStatus.DONE])

    # 完了率を計算（0で割らないように注意）
    completion_rate = 0
    if total_tasks > 0:
        completion_rate = round((done_tasks / total_tasks) * 100, 1)

    # 今日の日付
    today = datetime.now().strftime("%Y年%m月%d日")

    # 作業時間の合計（time_spent は分で記録している）
    total_work_minutes = sum(task.time_spent or 0 for task in my_tasks)

    return render_template(
        "report/dashboard.html",
        total_tasks=total_tasks,
        done_tasks=done_tasks,
        completion_rate=completion_rate,
        today=today,
        total_work_minutes=total_work_minutes,
    )


@report_bp.route("/weekly")
@login_required
def weekly_report():
    """
    今週の統計

    今週作成・完了したタスクの統計を表示
    """

    # 今週の開始日を計算
    today = datetime.now()
    week_start = today - timedelta(days=today.weekday())

    # 今週作成されたタスク
    tasks_created_this_week = db.session.scalar(
        db.select(func.count(Task.id)).filter(
            Task.created_by == current_user.id, Task.created_at >= week_start
        )
    )

    # 今週完了したタスク
    tasks_completed_this_week = db.session.scalar(
        db.select(func.count(Task.id)).filter(
            Task.assignee_id == current_user.id,
            Task.status == TaskStatus.DONE,
            Task.updated_at >= week_start,
        )
    )

    return render_template(
        "report/weekly.html",
        tasks_created=tasks_created_this_week,
        tasks_completed=tasks_completed_this_week,
        week_start=week_start.strftime("%Y年%m月%d日"),
        today=today.strftime("%Y年%m月%d日"),
    )
