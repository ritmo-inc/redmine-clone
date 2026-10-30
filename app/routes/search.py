# -*- coding: utf-8 -*-
"""検索機能のルート - Day 11: 検索機能"""

from flask import Blueprint, render_template, request
from flask_login import current_user, login_required
from sqlalchemy import or_

from app import db
from app.forms.search import SearchForm
from app.models.project import Project
from app.models.task import Task
from app.routes.task import _accessible_projects

search_bp = Blueprint("search", __name__, url_prefix="/search")


@search_bp.route("/")
@login_required
def index():
    """検索画面メイン"""
    form = SearchForm()

    # フォーム選択肢の設定
    setup_form_choices(form)

    # 検索結果
    tasks = []
    projects = []
    total_count = 0

    # URLパラメータから検索条件を取得
    keyword = request.args.get("keyword", "").strip()
    project_id = request.args.get("project_id", type=int)
    status = request.args.get("status", "all")
    priority = request.args.get("priority", "all")
    assigned_to = request.args.get("assigned_to", type=int)

    # 検索条件が指定されている場合は検索実行
    if keyword or project_id or (status != "all") or (priority != "all") or assigned_to:
        # フォームに検索条件を設定
        form.keyword.data = keyword
        form.project_id.data = project_id
        form.status.data = status
        form.priority.data = priority
        form.assigned_to.data = assigned_to

        # タスク検索
        tasks = search_tasks(form)

        # プロジェクト検索（キーワードがある場合のみ）
        if keyword:
            projects = search_projects(keyword)

        total_count = len(tasks) + len(projects)

    return render_template(
        "search/index.html",
        form=form,
        tasks=tasks,
        projects=projects,
        total_count=total_count,
    )


def setup_form_choices(form):
    """フォームの選択肢を設定（見られるプロジェクトと、そのメンバー）"""
    projects = sorted(_accessible_projects(), key=lambda p: p.name)
    form.project_id.choices = [(0, "すべてのプロジェクト")] + [
        (p.id, p.name) for p in projects
    ]

    members = {member.id: member for p in projects for member in p.members}
    users = sorted(members.values(), key=lambda u: u.display_name or u.name)
    form.assigned_to.choices = [(0, "すべての担当者")] + [
        (u.id, u.display_name or u.name) for u in users
    ]


def search_tasks(form):
    """タスク検索の実行"""
    query = db.select(Task)

    # 自分が関わるタスクのみ
    query = query.filter(
        or_(Task.assignee_id == current_user.id, Task.created_by == current_user.id)
    )

    # キーワード検索
    if form.keyword.data:
        keyword = f"%{form.keyword.data}%"
        query = query.filter(
            or_(Task.title.like(keyword), Task.description.like(keyword))
        )

    # プロジェクトフィルター
    if form.project_id.data:
        query = query.filter(Task.project_id == form.project_id.data)

    # ステータスフィルター
    if form.status.data and form.status.data != "all":
        query = query.filter(Task.status == form.status.data)

    # 優先度フィルター
    if form.priority.data and form.priority.data != "all":
        query = query.filter(Task.priority == int(form.priority.data))

    # 担当者フィルター
    if form.assigned_to.data:
        query = query.filter(Task.assignee_id == form.assigned_to.data)

    # 期限フィルター
    if form.date_from.data:
        query = query.filter(Task.due_date >= form.date_from.data)
    if form.date_to.data:
        query = query.filter(Task.due_date <= form.date_to.data)

    query = query.order_by(Task.updated_at.desc()).limit(100)
    return db.session.execute(query).scalars().all()


def search_projects(keyword):
    """見られるプロジェクトから、名前か説明にキーワードを含むものを新しい順に10件"""
    search_term = f"%{keyword}%"
    project_ids = [p.id for p in _accessible_projects()]
    query = (
        db.select(Project)
        .filter(
            Project.id.in_(project_ids),
            or_(Project.name.like(search_term), Project.description.like(search_term)),
        )
        .order_by(Project.updated_at.desc())
        .limit(10)
    )
    return db.session.execute(query).scalars().all()
