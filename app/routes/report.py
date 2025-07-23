# -*- coding: utf-8 -*-
"""
レポート関連のルート（初心者向けシンプル版）
複雑なAPI機能を削除し、基本的なレポート表示のみを提供
"""

from flask import Blueprint, redirect, render_template, url_for
from flask_login import current_user, login_required

from app import db
from app.models.project import Project
from app.models.task import Task

# Blueprintの作成（初心者向けシンプル版）
report_bp = Blueprint("report", __name__, url_prefix="/reports")


@report_bp.route("/")
@login_required
def index():
    """
    レポートのホームページ
    初心者向けに基本的なレポート機能のみ提供
    """
    return render_template("report/index.html")


@report_bp.route("/project/<int:project_id>")
@login_required
def project_report(project_id):
    """
    プロジェクトの詳細レポート（初心者向けシンプル版）
    """
    project = db.get_or_404(Project, project_id)

    # 基本的なアクセス権限チェック
    if not current_user.is_admin and project.created_by != current_user.id:
        return redirect(url_for("main.home"))

    # プロジェクトのタスクを取得
    tasks = Task.query.filter_by(project_id=project_id).all()

    # シンプルな統計計算
    total_tasks = len(tasks)
    completed_tasks = len([t for t in tasks if t.status == "完了"])
    in_progress_tasks = len([t for t in tasks if t.status in ["進行中", "レビュー中"]])
    pending_tasks = total_tasks - completed_tasks - in_progress_tasks

    completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

    # 担当者別統計（シンプル版）
    assignee_stats = {}
    for task in tasks:
        if task.assignee:
            name = task.assignee.name
            if name not in assignee_stats:
                assignee_stats[name] = {"total": 0, "completed": 0}
            assignee_stats[name]["total"] += 1
            if task.status == "完了":
                assignee_stats[name]["completed"] += 1

    # 最近のアクティビティ（最新5件）
    recent_activities = sorted(tasks, key=lambda x: x.updated_at, reverse=True)[:5]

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
    タスクの全体レポート（初心者向けシンプル版）
    """
    # ユーザーがアクセス可能なタスクを取得
    if current_user.is_admin:
        tasks = db.session.execute(db.select(Task)).scalars().all()
    else:
        # 自分が関わるプロジェクトのタスクのみ
        user_projects = current_user.member_projects
        project_ids = [p.id for p in user_projects]
        tasks = (
            db.session.execute(db.select(Task).filter(Task.project_id.in_(project_ids)))
            .scalars()
            .all()
        )

    # シンプルな統計計算
    total_tasks = len(tasks)
    completed_tasks = len([t for t in tasks if t.status == "完了"])
    in_progress_tasks = len([t for t in tasks if t.status in ["進行中", "レビュー中"]])

    # ステータス別統計
    status_stats = {
        "新規": len([t for t in tasks if t.status == "新規"]),
        "進行中": len([t for t in tasks if t.status == "進行中"]),
        "レビュー中": len([t for t in tasks if t.status == "レビュー中"]),
        "完了": completed_tasks,
    }

    completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

    return render_template(
        "report/tasks.html",
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        in_progress_tasks=in_progress_tasks,
        status_stats=status_stats,
        completion_rate=round(completion_rate, 1),
        tasks=tasks[:10],  # 最新10件のタスクを表示
    )
