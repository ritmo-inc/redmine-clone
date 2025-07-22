# -*- coding: utf-8 -*-
"""
簡単化されたメインルート
初心者向けに複雑なサービスクラスを使わず、
直接的でわかりやすいコードにしています。
"""

from flask import Blueprint, render_template
from flask_login import current_user, login_required

from app.models.project import Project
from app.models.task import Task

# Blueprintの作成
main_bp = Blueprint("main", __name__)


@main_bp.route("/")
@main_bp.route("/home")
@main_bp.route("/dashboard")
@login_required
def home():
    """
    ホーム/ダッシュボードページ
    ユーザーの基本的な統計情報を表示
    """
    # 現在のユーザーが関係しているプロジェクトを取得
    if current_user.is_admin:
        # 管理者は全プロジェクトを表示
        user_projects = Project.query.all()
    else:
        # 一般ユーザーは自分がメンバーのプロジェクトのみ
        user_projects = current_user.member_projects

    # プロジェクト数を計算
    total_projects = len(user_projects)

    # プロジェクトIDのリストを作成
    project_ids = [p.id for p in user_projects]

    # タスクの統計を計算
    if project_ids:
        # 全タスク数
        total_tasks = Task.query.filter(Task.project_id.in_(project_ids)).count()

        # 完了したタスク数
        completed_tasks = Task.query.filter(
            Task.project_id.in_(project_ids), Task.status == "完了"
        ).count()

        # 進行中のタスク数
        in_progress_tasks = Task.query.filter(
            Task.project_id.in_(project_ids), Task.status.in_(["進行中", "レビュー中"])
        ).count()

        # 自分に担当されたタスク数
        my_tasks = Task.query.filter(
            Task.project_id.in_(project_ids), Task.assignee_id == current_user.id
        ).count()

        # 完了率を計算
        completion_rate = (
            (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        )
    else:
        # プロジェクトがない場合は全て0
        total_tasks = 0
        completed_tasks = 0
        in_progress_tasks = 0
        my_tasks = 0
        completion_rate = 0

    # 最近のタスクを取得（最新5件）
    recent_tasks = []
    if project_ids:
        recent_tasks = (
            Task.query.filter(Task.project_id.in_(project_ids))
            .order_by(Task.updated_at.desc())
            .limit(5)
            .all()
        )

    # 期限が近いタスクを取得（今日から7日以内）
    from datetime import datetime, timedelta

    upcoming_tasks = []
    if project_ids:
        one_week_later = datetime.now() + timedelta(days=7)
        upcoming_tasks = (
            Task.query.filter(
                Task.project_id.in_(project_ids),
                Task.due_at.isnot(None),
                Task.due_at <= one_week_later,
                Task.status != "完了",
            )
            .order_by(Task.due_at)
            .limit(5)
            .all()
        )

    # ダッシュボードデータをまとめる
    dashboard_data = {
        "total_projects": total_projects,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "in_progress_tasks": in_progress_tasks,
        "my_tasks": my_tasks,
        "completion_rate": round(completion_rate, 1),
        "recent_tasks": recent_tasks,
        "upcoming_tasks": upcoming_tasks,
        "user_projects": user_projects[:5],  # 最新5プロジェクトのみ表示
    }

    return render_template("main/dashboard.html", **dashboard_data)


@main_bp.route("/about")
def about():
    """
    アプリケーションの概要ページ
    """
    return render_template("main/about.html")


@main_bp.route("/help")
@login_required
def help():
    """
    ヘルプページ
    アプリケーションの使い方を説明
    """
    return render_template("main/help.html")
