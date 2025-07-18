# -*- coding: utf-8 -*-
"""
レポート関連のルート
プロジェクトの進捗状況、統計情報、分析機能を提供
"""

from datetime import datetime, timedelta

from flask import Blueprint, jsonify, render_template
from flask_login import current_user, login_required
from sqlalchemy import func

from app.models.project import Project
from app.models.task import Task
from app.models.user import User

# Blueprintの作成
report_bp = Blueprint("report", __name__, url_prefix="/report")


@report_bp.route("/")
@report_bp.route("/index")
@login_required
def index():
    """
    レポートのホームページ
    様々なレポートへのリンクを表示
    """
    return render_template("report/index.html")


@report_bp.route("/project/<int:project_id>")
@login_required
def project_report(project_id):
    """
    プロジェクトの詳細レポート
    """
    project = Project.query.get_or_404(project_id)

    # プロジェクトへのアクセス権限チェック
    if not current_user.is_admin and current_user not in project.members:
        return render_template("errors/403.html"), 403

    # プロジェクトの統計情報を計算
    total_tasks = Task.query.filter_by(project_id=project_id).count()
    completed_tasks = Task.query.filter_by(project_id=project_id, status="完了").count()
    in_progress_tasks = Task.query.filter_by(
        project_id=project_id, status="進行中"
    ).count()
    pending_tasks = Task.query.filter_by(project_id=project_id, status="未着手").count()

    completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

    # 担当者別の統計
    assignee_stats = (
        Task.query.filter_by(project_id=project_id)
        .join(User, Task.assignee_id == User.id)
        .with_entities(
            User.name,
            func.count(Task.id).label("total"),
            func.sum(func.case([(Task.status == "完了", 1)], else_=0)).label(
                "completed"
            ),
        )
        .group_by(User.name)
        .all()
    )

    # 最近の活動
    recent_activities = (
        Task.query.filter_by(project_id=project_id)
        .order_by(Task.updated_at.desc())
        .limit(10)
        .all()
    )

    report_data = {
        "project": project,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "in_progress_tasks": in_progress_tasks,
        "pending_tasks": pending_tasks,
        "completion_rate": round(completion_rate, 1),
        "assignee_stats": assignee_stats,
        "recent_activities": recent_activities,
    }

    return render_template("report/project.html", **report_data)


@report_bp.route("/tasks")
@login_required
def task_report():
    """
    タスクの全体レポート
    """
    # 基本的な統計
    if current_user.is_admin:
        total_tasks = Task.query.count()
        completed_tasks = Task.query.filter_by(status="完了").count()
        in_progress_tasks = Task.query.filter_by(status="進行中").count()
        overdue_tasks = Task.query.filter(
            Task.due_at < datetime.now(), Task.status != "完了"
        ).count()
    else:
        # 一般ユーザーは自分のプロジェクトのタスクのみ
        project_ids = [p.id for p in current_user.projects]
        total_tasks = Task.query.filter(Task.project_id.in_(project_ids)).count()
        completed_tasks = Task.query.filter(
            Task.project_id.in_(project_ids), Task.status == "完了"
        ).count()
        in_progress_tasks = Task.query.filter(
            Task.project_id.in_(project_ids), Task.status == "進行中"
        ).count()
        overdue_tasks = Task.query.filter(
            Task.project_id.in_(project_ids),
            Task.due_at < datetime.now(),
            Task.status != "完了",
        ).count()

    completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

    report_data = {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "in_progress_tasks": in_progress_tasks,
        "overdue_tasks": overdue_tasks,
        "completion_rate": round(completion_rate, 1),
    }

    return render_template("report/tasks.html", **report_data)


@report_bp.route("/api/chart-data/<chart_type>")
@login_required
def chart_data(chart_type):
    """
    チャート用のAPIエンドポイント
    """
    if chart_type == "task_status":
        # タスクステータス別の分布
        if current_user.is_admin:
            status_counts = (
                Task.query.with_entities(Task.status, func.count(Task.id))
                .group_by(Task.status)
                .all()
            )
        else:
            project_ids = [p.id for p in current_user.projects]
            status_counts = (
                Task.query.filter(Task.project_id.in_(project_ids))
                .with_entities(Task.status, func.count(Task.id))
                .group_by(Task.status)
                .all()
            )

        return jsonify(
            {
                "labels": [status for status, count in status_counts],
                "data": [count for status, count in status_counts],
            }
        )

    elif chart_type == "monthly_completion":
        # 月別完了タスク数
        last_6_months = []
        for i in range(6):
            month_start = datetime.now().replace(day=1) - timedelta(days=i * 30)
            month_end = month_start + timedelta(days=30)

            if current_user.is_admin:
                completed_count = Task.query.filter(
                    Task.status == "完了",
                    Task.updated_at >= month_start,
                    Task.updated_at < month_end,
                ).count()
            else:
                project_ids = [p.id for p in current_user.projects]
                completed_count = Task.query.filter(
                    Task.project_id.in_(project_ids),
                    Task.status == "完了",
                    Task.updated_at >= month_start,
                    Task.updated_at < month_end,
                ).count()

            last_6_months.append(
                {"month": month_start.strftime("%Y-%m"), "count": completed_count}
            )

        last_6_months.reverse()

        return jsonify(
            {
                "labels": [item["month"] for item in last_6_months],
                "data": [item["count"] for item in last_6_months],
            }
        )

    return jsonify({"error": "Unknown chart type"}), 400
