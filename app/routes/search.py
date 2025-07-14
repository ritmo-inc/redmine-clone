"""Advanced search routes for task management."""

import json
from datetime import datetime
from typing import cast

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import and_, func, or_

from app import db
from app.core.types import ResponseType
from app.forms.search import AdvancedSearchForm, SavedSearchForm
from app.models.project import Project, project_members
from app.models.saved_search import SavedSearch
from app.models.task import Task
from app.models.user import User

search_bp = Blueprint("search", __name__, url_prefix="/search")


def build_task_query(conditions: dict):
    """検索条件からSQLAlchemyクエリを構築"""
    query = Task.query

    # プロジェクトアクセス権限チェック
    if not current_user.is_admin:
        member_project_ids = (
            db.session.query(project_members.c.project_id)
            .filter(project_members.c.user_id == current_user.id)
            .subquery()
        )
        query = query.join(Project).filter(
            or_(
                Project.created_by == current_user.id,
                Project.id.in_(db.session.query(member_project_ids.c.project_id)),
                Task.user_id == current_user.id,
            )
        )

    # キーワード検索
    if conditions.get("keyword"):
        keyword = f"%{conditions['keyword']}%"
        query = query.filter(
            or_(Task.title.ilike(keyword), Task.description.ilike(keyword))
        )

    # プロジェクトフィルター
    if conditions.get("project_id"):
        query = query.filter(Task.project_id == conditions["project_id"])

    # ステータスフィルター
    if conditions.get("status_id"):
        query = query.filter(Task.status_id == conditions["status_id"])

    # 優先度フィルター
    if conditions.get("priority_id"):
        query = query.filter(Task.priority_id == conditions["priority_id"])

    # 担当者フィルター
    if conditions.get("assignee_id"):
        query = query.filter(Task.user_id == conditions["assignee_id"])

    # 作成者フィルター
    if conditions.get("created_by"):
        query = query.filter(Task.created_by == conditions["created_by"])

    # 期限日フィルター
    if conditions.get("due_date_from"):
        query = query.filter(Task.due_at >= conditions["due_date_from"])

    if conditions.get("due_date_to"):
        query = query.filter(Task.due_at <= conditions["due_date_to"])

    # 作成日フィルター
    if conditions.get("created_from"):
        query = query.filter(Task.created_at >= conditions["created_from"])

    if conditions.get("created_to"):
        # 1日の終わりまでを含める
        end_date = datetime.combine(
            datetime.strptime(conditions["created_to"], "%Y-%m-%d").date(),
            datetime.max.time(),
        )
        query = query.filter(Task.created_at <= end_date)

    # 作業時間フィルター
    if conditions.get("time_spent_min") or conditions.get("time_spent_max"):
        # TimeLogと結合して作業時間を計算
        from app.models.timelog import TimeLog

        subquery = (
            db.session.query(
                TimeLog.task_id, func.sum(TimeLog.hours).label("total_hours")
            )
            .group_by(TimeLog.task_id)
            .subquery()
        )

        query = query.outerjoin(subquery, Task.id == subquery.c.task_id)

        if conditions.get("time_spent_min"):
            min_hours = float(conditions["time_spent_min"]) / 60
            query = query.filter(
                or_(
                    subquery.c.total_hours >= min_hours,
                    subquery.c.total_hours.is_(None),
                )
            )

        if conditions.get("time_spent_max"):
            max_hours = float(conditions["time_spent_max"]) / 60
            query = query.filter(
                or_(
                    subquery.c.total_hours <= max_hours,
                    subquery.c.total_hours.is_(None),
                )
            )

    # ソート
    sort_by = conditions.get("sort_by", "created_at")
    sort_order = conditions.get("sort_order", "desc")

    if hasattr(Task, sort_by):
        column = getattr(Task, sort_by)
        if sort_order == "asc":
            query = query.order_by(column.asc())
        else:
            query = query.order_by(column.desc())
    else:
        query = query.order_by(Task.created_at.desc())

    return query


@search_bp.route("/advanced", methods=["GET", "POST"])
@login_required
def advanced() -> ResponseType:
    """高度な検索画面"""
    form = AdvancedSearchForm()

    # プロジェクト選択肢の設定
    if current_user.is_admin:
        projects = Project.query.order_by(Project.title).all()
    else:
        member_project_ids = (
            db.session.query(project_members.c.project_id)
            .filter(project_members.c.user_id == current_user.id)
            .subquery()
        )
        projects = (
            Project.query.filter(
                or_(
                    Project.created_by == current_user.id,
                    Project.id.in_(db.session.query(member_project_ids.c.project_id)),
                )
            )
            .order_by(Project.title)
            .all()
        )

    form.project_id.choices = [("", "すべて")] + [(p.id, p.title) for p in projects]

    # ユーザー選択肢の設定
    users = User.query.filter_by(is_active=True).order_by(User.name).all()
    form.assignee_id.choices = [("", "すべて")] + [(u.id, u.name) for u in users]
    form.created_by.choices = [("", "すべて")] + [(u.id, u.name) for u in users]

    tasks = []
    total_count = 0

    if form.validate_on_submit():
        # 検索条件の構築
        conditions = {}

        for field_name in [
            "keyword",
            "project_id",
            "status_id",
            "priority_id",
            "assignee_id",
            "created_by",
            "time_spent_min",
            "time_spent_max",
            "sort_by",
            "sort_order",
        ]:
            value = getattr(form, field_name).data
            if value:
                conditions[field_name] = value

        # 日付フィールドの処理
        for date_field in [
            "due_date_from",
            "due_date_to",
            "created_from",
            "created_to",
        ]:
            date_value = getattr(form, date_field).data
            if date_value:
                conditions[date_field] = date_value.strftime("%Y-%m-%d")

        # 検索実行
        query = build_task_query(conditions)
        tasks = query.limit(100).all()  # 最大100件に制限
        total_count = query.count()

        # 保存済み検索の処理
        if "save_search" in request.form:
            save_form = SavedSearchForm()
            if save_form.validate():
                saved_search = SavedSearch(
                    name=save_form.name.data,
                    user_id=current_user.id,
                    conditions=json.dumps(conditions, ensure_ascii=False),
                )
                db.session.add(saved_search)
                db.session.commit()
                flash(f"検索条件「{save_form.name.data}」を保存しました。", "success")

    # 保存済み検索一覧
    saved_searches = (
        SavedSearch.query.filter(
            or_(SavedSearch.user_id == current_user.id, SavedSearch.is_public == True)
        )
        .order_by(SavedSearch.created_at.desc())
        .limit(10)
        .all()
    )

    return cast(
        ResponseType,
        render_template(
            "search/advanced.html",
            form=form,
            tasks=tasks,
            total_count=total_count,
            saved_searches=saved_searches,
        ),
    )


@search_bp.route("/saved/<int:search_id>")
@login_required
def load_saved_search(search_id: int) -> ResponseType:
    """保存済み検索の実行"""
    saved_search = SavedSearch.query.get_or_404(search_id)

    # アクセス権限チェック
    if not (saved_search.user_id == current_user.id or saved_search.is_public):
        flash("この検索条件にアクセスする権限がありません。", "danger")
        return redirect(url_for("search.advanced"))

    # 使用回数を増加
    saved_search.increment_use_count()

    # 検索条件を取得してクエリパラメータとしてリダイレクト
    conditions = saved_search.get_conditions()

    return redirect(url_for("search.advanced", **conditions))


@search_bp.route("/saved/<int:search_id>/delete", methods=["POST"])
@login_required
def delete_saved_search(search_id: int) -> ResponseType:
    """保存済み検索の削除"""
    saved_search = SavedSearch.query.get_or_404(search_id)

    # 削除権限チェック
    if saved_search.user_id != current_user.id and not current_user.is_admin:
        flash("この検索条件を削除する権限がありません。", "danger")
        return redirect(url_for("search.advanced"))

    search_name = saved_search.name
    db.session.delete(saved_search)
    db.session.commit()

    flash(f"保存済み検索「{search_name}」を削除しました。", "success")
    return redirect(url_for("search.advanced"))


@search_bp.route("/api/suggestions")
@login_required
def search_suggestions():
    """検索候補のAPI"""
    query = request.args.get("q", "").strip()

    if len(query) < 2:
        return jsonify([])

    suggestions = []

    # タスクタイトルから候補を取得
    tasks = Task.query.filter(Task.title.ilike(f"%{query}%")).limit(5).all()

    for task in tasks:
        suggestions.append(
            {
                "type": "task",
                "label": task.title,
                "value": task.title,
                "url": url_for("task.detail", task_id=task.id),
            }
        )

    # プロジェクト名から候補を取得
    projects = Project.query.filter(Project.title.ilike(f"%{query}%")).limit(3).all()

    for project in projects:
        suggestions.append(
            {
                "type": "project",
                "label": project.title,
                "value": project.title,
                "url": url_for("project.detail", project_id=project.id),
            }
        )

    return jsonify(suggestions[:8])  # 最大8件
