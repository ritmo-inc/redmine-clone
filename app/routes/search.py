# -*- coding: utf-8 -*-
"""検索機能のルート - Day 11: 検索機能"""

from flask import Blueprint, redirect, render_template, request, url_for, flash, current_app
from flask_login import current_user, login_required
from sqlalchemy import and_, or_

from app import db
from app.forms.search import SearchForm
from app.models.project import Project, project_members
from app.models.task import Task

search_bp = Blueprint("search", __name__, url_prefix="/search")


@search_bp.route("/")
@login_required
def index():
    """検索画面メイン"""
    form = SearchForm()

    # 検索結果
    tasks = []
    projects = []
    total_count = 0

    try:
        # フォーム選択肢の設定
        setup_form_choices(form)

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

    except Exception as e:
        current_app.logger.error(f"Search error: {str(e)}")
        flash("検索中にエラーが発生しました。もう一度お試しください。", "error")

    return render_template(
        "search/index.html",
        form=form,
        tasks=tasks,
        projects=projects,
        total_count=total_count,
    )


@search_bp.route("/quick")
@login_required
def quick_search():
    """クイック検索（ナビバーから）"""
    keyword = request.args.get("q", "").strip()

    if not keyword:
        return redirect(url_for("search.index"))

    tasks = []
    projects = []

    try:
        # 簡易検索実行
        tasks = (
            Task.query.filter(
                and_(
                    # 自分が関わるタスクのみ
                    or_(
                        Task.assignee_id == current_user.id,
                        Task.created_by == current_user.id,
                    ),
                    # キーワード検索
                    or_(Task.title.contains(keyword), Task.description.contains(keyword)),
                )
            )
            .order_by(Task.updated_at.desc())
            .limit(20)
            .all()
        )

        projects = get_user_projects_with_keyword(keyword)

    except Exception as e:
        current_app.logger.error(f"Quick search error: {str(e)}")
        flash("検索中にエラーが発生しました。もう一度お試しください。", "error")

    return render_template(
        "search/quick_results.html",
        keyword=keyword,
        tasks=tasks,
        projects=projects,
        total_count=len(tasks) + len(projects),
    )


def setup_form_choices(form):
    """フォームの選択肢を設定"""
    # プロジェクト選択肢
    projects = get_user_projects()
    form.project_id.choices = [("", "すべてのプロジェクト")] + [
        (p.id, p.title) for p in projects
    ]

    # 担当者選択肢
    users = get_project_members()
    form.assigned_to.choices = [("", "すべての担当者")] + [
        (u.id, u.display_name_or_name) for u in users
    ]


def get_user_projects():
    """ユーザーが関わるプロジェクト一覧を取得"""
    # 作成したプロジェクト
    owned_projects = Project.query.filter_by(created_by=current_user.id).all()

    # メンバーとして参加しているプロジェクト
    member_projects = (
        db.session.query(Project)
        .join(project_members)
        .filter(project_members.c.user_id == current_user.id)
        .all()
    )

    # 重複除去
    project_ids = set()
    all_projects = []
    for project in owned_projects + member_projects:
        if project.id not in project_ids:
            all_projects.append(project)
            project_ids.add(project.id)

    return sorted(all_projects, key=lambda p: p.title)


def get_user_projects_with_keyword(keyword):
    """キーワードでプロジェクト検索"""
    search_term = f"%{keyword}%"

    # 作成したプロジェクト
    owned_projects = Project.query.filter(
        and_(
            Project.created_by == current_user.id,
            or_(Project.title.like(search_term), Project.description.like(search_term)),
        )
    ).all()

    # メンバーとして参加しているプロジェクト
    member_projects = (
        db.session.query(Project)
        .join(project_members)
        .filter(
            and_(
                project_members.c.user_id == current_user.id,
                or_(
                    Project.title.like(search_term),
                    Project.description.like(search_term),
                ),
            )
        )
        .all()
    )

    # 重複除去
    project_ids = set()
    all_projects = []
    for project in owned_projects + member_projects:
        if project.id not in project_ids:
            all_projects.append(project)
            project_ids.add(project.id)

    return sorted(all_projects, key=lambda p: p.updated_at, reverse=True)[:10]


def get_project_members():
    """プロジェクトメンバー一覧を取得"""
    # ユーザーが関わるプロジェクトのメンバーを取得
    projects = get_user_projects()

    user_ids = set()
    users = []

    for project in projects:
        # プロジェクト作成者
        if project.creator and project.creator.id not in user_ids:
            users.append(project.creator)
            user_ids.add(project.creator.id)

        # プロジェクトメンバー
        for member in project.members:
            if member.id not in user_ids:
                users.append(member)
                user_ids.add(member.id)

    return sorted(users, key=lambda u: u.display_name_or_name)


def search_tasks(form):
    """タスク検索の実行"""
    query = Task.query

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
        query = query.filter(Task.due_at >= form.date_from.data)
    if form.date_to.data:
        query = query.filter(Task.due_at <= form.date_to.data)

    return query.order_by(Task.updated_at.desc()).limit(100).all()


def search_projects(keyword):
    """プロジェクト検索の実行"""
    return get_user_projects_with_keyword(keyword)[:20]
