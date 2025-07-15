"""Task CSV export functionality."""

import csv
import io

from flask import make_response, request
from flask_login import current_user

from app import db
from app.core.types import ResponseType
from app.models.project import Project, project_members
from app.models.task import Task
from app.routes.task.utils import apply_task_filters, apply_task_sorting


def export_csv() -> ResponseType:
    """タスク一覧をCSV形式でエクスポート"""
    try:
        # フィルタリング条件を取得
        filters = {
            "keyword": request.args.get("keyword", "").strip(),
            "project_id": int(request.args.get("project_id", 0)) or None,
            "status_id": int(request.args.get("status_id", 0)) or None,
            "assignee_id": int(request.args.get("assignee_id", 0)) or None,
            "priority": request.args.get("priority", type=int),
            "due_date_start": request.args.get("due_date_start"),
            "due_date_end": request.args.get("due_date_end"),
            "created_date_start": request.args.get("created_date_start"),
            "created_date_end": request.args.get("created_date_end"),
        }

        # 権限に応じたクエリ作成
        if current_user.is_admin:
            query = Task.query
        else:
            member_project_ids = (
                db.session.query(project_members.c.project_id)
                .filter(project_members.c.user_id == current_user.id)
                .subquery()
            )
            query = Task.query.join(Project).filter(
                (Project.created_by == current_user.id)
                | (Project.id.in_(db.session.query(member_project_ids.c.project_id)))
                | (Task.user_id == current_user.id)
            )

        # フィルタリングとソートを適用
        query = apply_task_filters(query, filters)
        sort_by = request.args.get("sort_by", "created_at")
        sort_order = request.args.get("sort_order", "desc")
        query = apply_task_sorting(query, sort_by, sort_order)

        # CSV出力用の文字列バッファを作成
        output = io.StringIO()
        writer = csv.writer(output)

        # ヘッダー行を書き込み
        writer.writerow(
            [
                "ID",
                "タイトル",
                "説明",
                "ステータス",
                "優先度",
                "プロジェクト",
                "担当者",
                "作成者",
                "作成日",
                "更新日",
                "期限日",
            ]
        )

        # タスクデータを書き込み
        for task in query.all():
            created_at_str = (
                task.created_at.strftime("%Y-%m-%d %H:%M:%S") if task.created_at else ""
            )
            updated_at_str = (
                task.updated_at.strftime("%Y-%m-%d %H:%M:%S") if task.updated_at else ""
            )

            writer.writerow(
                [
                    task.id,
                    task.title,
                    task.description or "",
                    task.status.label if task.status else "",
                    task.priority.label if task.priority else "",
                    task.project.title if task.project else "",
                    task.assignee.display_name if task.assignee else "",
                    task.creator.display_name if task.creator else "",
                    created_at_str,
                    updated_at_str,
                    task.due_at.strftime("%Y-%m-%d") if task.due_at else "",
                ]
            )

        # CSVファイルとしてレスポンスを作成
        output.seek(0)
        response = make_response(output.getvalue())
        response.headers["Content-Type"] = "text/csv; charset=utf-8"
        response.headers["Content-Disposition"] = "attachment; filename=tasks.csv"

        return response

    except Exception as e:
        from flask import current_app, flash, redirect, url_for

        current_app.logger.error(f"CSV export error: {e}")
        flash("CSVエクスポートに失敗しました。", "danger")
        return redirect(url_for("task.list_tasks"))
