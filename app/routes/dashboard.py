"""
ダッシュボード機能 - 初心者向けシンプル実装
プロジェクトとタスクの概要を表示する画面
"""

from datetime import datetime

from flask import Blueprint, render_template
from flask_login import current_user, login_required

from app.models import Project, Task

# ダッシュボード用のBlueprint（画面の設計図）を作成
dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@login_required
def index():
    """
    ダッシュボードのメイン画面
    ユーザーのプロジェクトとタスクの状況を表示します
    """

    # ステップ1: ユーザーが作成したプロジェクトを取得
    user_projects = Project.query.filter_by(created_by=current_user.id).all()

    # ステップ2: 基本的な統計情報を計算
    project_count = len(user_projects)

    # 全タスクを一度に取得（効率的なデータベースアクセス）
    all_tasks = []
    for project in user_projects:
        project_tasks = Task.query.filter_by(project_id=project.id).all()
        all_tasks.extend(project_tasks)

    # タスクの状況を集計
    total_tasks = len(all_tasks)
    completed_count = 0
    in_progress_count = 0

    for task in all_tasks:
        if task.status_id == 3:  # 完了済み
            completed_count += 1
        elif task.status_id == 2:  # 進行中
            in_progress_count += 1

    # ステップ3: 最近更新されたタスク（上位10件）を取得
    recent_tasks = sorted(
        all_tasks, key=lambda x: x.updated_at or x.created_at, reverse=True
    )[:10]

    # ステップ4: 今日が期限のタスクを抽出
    today = datetime.now().date()
    due_today_tasks = []

    for task in all_tasks:
        # 期限が今日で、まだ完了していないタスク
        if task.due_at and task.due_at.date() == today and task.status_id != 3:
            due_today_tasks.append(task)

    # ステップ5: 画面表示用のデータを準備
    # 完了率を計算（割り算でエラーが出ないよう注意）
    if total_tasks > 0:
        completion_rate = round((completed_count / total_tasks) * 100, 1)
    else:
        completion_rate = 0

    # 統計情報をまとめる
    statistics = {
        "project_count": project_count,
        "total_tasks": total_tasks,
        "completed_tasks": completed_count,
        "in_progress_tasks": in_progress_count,
        "completion_rate": completion_rate,
        "due_today_count": len(due_today_tasks),
    }

    # グラフ表示用のデータ
    chart_data = {
        "completed": completed_count,
        "in_progress": in_progress_count,
        "other": total_tasks - completed_count - in_progress_count,
    }

    # テンプレートにデータを渡して画面を表示
    return render_template(
        "dashboard/index.html",
        stats=statistics,
        recent_tasks=recent_tasks,
        due_today_tasks=due_today_tasks,
        projects=user_projects,
        chart_data=chart_data,
    )
