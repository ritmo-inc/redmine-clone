# -*- coding: utf-8 -*-

from datetime import timedelta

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
    # FlaskForm は GET では URL の値を読まないので、request.args を渡して全部の欄に入れる
    form = SearchForm(request.args)
    # 空白だけのキーワードは条件なしとして扱う
    form.keyword.data = (form.keyword.data or "").strip()

    # フォーム選択肢の設定
    setup_form_choices(form)

    # 検索結果
    tasks = []
    projects = []
    total_count = 0

    # 検索条件が指定されている場合は検索実行
    if (
        form.keyword.data
        or form.project_id.data
        or form.status.data != "all"
        or form.priority.data != "all"
        or form.assigned_to.data
        or form.date_from.data
        or form.date_to.data
    ):
        # タスク検索
        tasks = search_tasks(form)

        # プロジェクト検索（キーワードがある場合のみ）
        if form.keyword.data:
            projects = search_projects(form.keyword.data)

        total_count = len(tasks) + len(projects)

    return render_template(
        "search/index.html",
        form=form,
        tasks=tasks,
        projects=projects,
        total_count=total_count,
    )


def setup_form_choices(form):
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
    query = db.select(Task)

    # 自分が関わるタスクのみ
    query = query.filter(
        or_(Task.assignee_id == current_user.id, Task.created_by == current_user.id)
    )

    # キーワード検索
    if form.keyword.data:
        keyword = f"%{form.keyword.data}%"
        query = query.filter(
            or_(Task.title.ilike(keyword), Task.description.ilike(keyword))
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
        # due_date は日時なので、終了日の 00:00 より後も含めるよう翌日の 0 時より前で比べる
        query = query.filter(Task.due_date < form.date_to.data + timedelta(days=1))

    query = query.order_by(Task.updated_at.desc()).limit(100)
    return db.session.execute(query).scalars().all()


def search_projects(keyword):
    pattern = f"%{keyword}%"
    project_ids = [p.id for p in _accessible_projects()]
    query = (
        db.select(Project)
        .filter(
            Project.id.in_(project_ids),
            or_(Project.name.ilike(pattern), Project.description.ilike(pattern)),
        )
        .order_by(Project.updated_at.desc())
        .limit(10)
    )
    return db.session.execute(query).scalars().all()
