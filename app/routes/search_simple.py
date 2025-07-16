# -*- coding: utf-8 -*-
"""
シンプル検索機能 - 初心者向け実装
基本的なキーワード検索機能のみを提供
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.models.project import Project
from app.models.task import Task

# 検索機能用のBlueprint（画面の設計図）を作成
search_bp = Blueprint("search", __name__, url_prefix="/search")


@search_bp.route("/", methods=["GET", "POST"])
@login_required
def simple_search():
    """
    シンプル検索機能
    タスクのタイトルや説明からキーワード検索します
    """
    tasks = []
    keyword = ""

    if request.method == "POST":
        # フォームからキーワードを取得
        keyword = request.form.get("keyword", "").strip()

        if keyword:
            # データベースからキーワードに該当するタスクを検索
            # ※初心者にもわかりやすいシンプルなクエリ
            tasks = (
                Task.query.filter(
                    Task.title.contains(keyword)  # タイトルに含まれる
                    | Task.description.contains(keyword)  # または説明に含まれる
                )
                .order_by(Task.created_at.desc())
                .limit(50)
                .all()
            )

            # 権限チェック: 自分がアクセスできるタスクのみに絞り込み
            accessible_tasks = []
            for task in tasks:
                # プロジェクトを取得
                project = Project.query.get(task.project_id)
                if project:
                    # 管理者または作成者またはメンバーの場合
                    if (
                        current_user.is_admin
                        or project.created_by == current_user.id
                        or current_user in project.members
                    ):
                        accessible_tasks.append(task)

            tasks = accessible_tasks

    return render_template("search/simple.html", tasks=tasks, keyword=keyword)


@search_bp.route("/project/<int:project_id>")
@login_required
def search_in_project(project_id):
    """
    プロジェクト内検索
    指定したプロジェクト内のタスクのみを検索します
    """
    # プロジェクトを取得
    project = Project.query.get_or_404(project_id)

    # アクセス権限をチェック
    if not (
        current_user.is_admin
        or project.created_by == current_user.id
        or current_user in project.members
    ):
        flash("このプロジェクトにアクセスする権限がありません", "error")
        return redirect(url_for("main.home"))

    # プロジェクト内のタスクを取得
    tasks = (
        Task.query.filter_by(project_id=project_id)
        .order_by(Task.created_at.desc())
        .all()
    )

    return render_template("search/project.html", tasks=tasks, project=project)
