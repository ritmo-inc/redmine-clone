"""Task utilities and helper functions."""

from datetime import datetime
from typing import Any

from sqlalchemy import or_

from app.models.task import Task


def format_time_minutes(minutes: int) -> str:
    """分を時間:分形式に変換する"""
    if not minutes:
        return "00:00"
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours:02d}:{mins:02d}"


def apply_task_filters(query: Any, filters: dict[str, Any]) -> Any:
    """タスククエリにフィルタリング条件を適用"""
    # キーワード検索（タイトルまたは説明に含まれる）
    if filters["keyword"]:
        keyword = f"%{filters['keyword']}%"
        query = query.filter(
            or_(Task.title.ilike(keyword), Task.description.ilike(keyword))
        )

    # プロジェクトフィルタ
    if filters["project_id"]:
        query = query.filter(Task.project_id == filters["project_id"])

    # ステータスフィルタ
    if filters["status_id"]:
        query = query.filter(Task.status_id == filters["status_id"])

    # 優先度フィルタ
    if filters["priority"]:
        query = query.filter(Task.priority == filters["priority"])

    # 担当者フィルタ
    if filters["assignee_id"]:
        query = query.filter(Task.user_id == filters["assignee_id"])

    # 期限日フィルタ
    if filters["due_date_start"]:
        try:
            start_date = datetime.strptime(filters["due_date_start"], "%Y-%m-%d").date()
            query = query.filter(Task.due_at >= start_date)
        except ValueError:
            pass

    if filters["due_date_end"]:
        try:
            end_date = datetime.strptime(filters["due_date_end"], "%Y-%m-%d").date()
            query = query.filter(Task.due_at <= end_date)
        except ValueError:
            pass

    # 作成日フィルタ
    if filters["created_date_start"]:
        try:
            start_date = datetime.strptime(filters["created_date_start"], "%Y-%m-%d")
            query = query.filter(Task.created_at >= start_date)
        except ValueError:
            pass

    if filters["created_date_end"]:
        try:
            end_date = datetime.strptime(filters["created_date_end"], "%Y-%m-%d")
            query = query.filter(Task.created_at <= end_date)
        except ValueError:
            pass

    return query


def apply_task_sorting(query: Any, sort_by: str, sort_order: str = "desc") -> Any:
    """タスククエリにソート条件を適用"""
    from sqlalchemy import asc, desc

    sort_column_map = {
        "created_at": Task.created_at,
        "updated_at": Task.updated_at,
        "due_at": Task.due_at,
        "priority": Task.priority,
        "title": Task.title,
        "status_id": Task.status_id,
    }

    column = sort_column_map.get(sort_by, Task.created_at)
    
    if sort_order == "asc":
        return query.order_by(asc(column))
    else:
        return query.order_by(desc(column))
