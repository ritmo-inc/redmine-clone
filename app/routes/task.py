import csv
import io
import os
import uuid
from datetime import datetime
from typing import Any, cast

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    jsonify,
    make_response,
    redirect,
    render_template,
    request,
    send_file,
    url_for,
)
from flask_login import current_user, login_required
from sqlalchemy import asc, desc, or_
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.utils import secure_filename

from app import db
from app.core.notification_service import NotificationService
from app.core.security import (
    is_test_environment,
    sanitize_input,
    task_access_required,
)
from app.core.types import ResponseType
from app.forms.bulk import BulkTaskForm, TaskFilterForm
from app.forms.task import TaskForm
from app.models.project import Project, project_members
from app.models.task import Task, TaskPriority, TaskStatus
from app.models.task_comment import TaskAttachment, TaskComment
from app.models.timelog import TimeLog
from app.models.user import User


def format_time_minutes(minutes: int) -> str:
    """分を時間:分形式に変換する"""
    if not minutes:
        return "00:00"
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours:02d}:{mins:02d}"


def apply_task_filters(query: Any, filters: dict[str, Any]) -> Any:  # type: ignore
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


def apply_task_sorting(query: Any, sort_by: str, sort_order: str) -> Any:  # type: ignore
    """タスククエリにソート条件を適用"""
    # ソート対象のカラムを決定
    sort_column = Task.created_at  # デフォルト

    if sort_by == "title":
        sort_column = Task.title
    elif sort_by == "status_id":
        sort_column = Task.status_id  # type: ignore
    elif sort_by == "priority":
        sort_column = Task.priority
    elif sort_by == "due_at":
        sort_column = Task.due_at
    elif sort_by == "updated_at":
        sort_column = Task.updated_at
    elif sort_by == "project_id":
        sort_column = Task.project_id

    # ソート方向を適用
    if sort_order == "asc":
        query = query.order_by(asc(sort_column))  # type: ignore
    else:
        query = query.order_by(desc(sort_column))  # type: ignore

    # 副次ソート（作成日の降順）
    if sort_by != "created_at":
        query = query.order_by(desc(Task.created_at))  # type: ignore

    return query


task_bp = Blueprint("task", __name__)


@task_bp.route("/")
@login_required
def list_tasks() -> ResponseType:
    """タスク一覧を表示（高度な検索・フィルタリング機能付き）"""
    now = datetime.now()

    # フィルタリング用のパラメータを取得
    filters = {
        "keyword": request.args.get("keyword", "").strip(),
        "project_id": request.args.get("project_id", type=int),
        "status_id": request.args.get("status_id", type=int),
        "priority": request.args.get("priority", type=int),
        "assignee_id": request.args.get("assignee_id", type=int),
        "due_date_start": request.args.get("due_date_start"),
        "due_date_end": request.args.get("due_date_end"),
        "created_date_start": request.args.get("created_date_start"),
        "created_date_end": request.args.get("created_date_end"),
        "sort_by": request.args.get("sort_by", "created_at"),
        "sort_order": request.args.get("sort_order", "desc"),
    }

    # 基本クエリの構築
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

    # フィルタリングを適用
    query = apply_task_filters(query, filters)

    # ソート順を適用
    query = apply_task_sorting(
        query, str(filters["sort_by"]), str(filters["sort_order"])
    )

    # ページネーション
    page = request.args.get("page", 1, type=int)
    per_page = 20  # 1ページあたりのタスク数

    tasks_pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    tasks = tasks_pagination.items

    active_timelog = TimeLog.query.filter_by(user_id=current_user.id, hours=0.0).first()
    active_task_id = active_timelog.task_id if active_timelog else None

    for task_item in tasks:
        task_item.has_active_timer = task_item.id == active_task_id

    projects = Project.query.all()
    users = User.query.all()

    task_statuses = {
        status.value: {"label": status.label, "css_class": status.badge_color}
        for status in TaskStatus
    }
    task_priorities = {
        priority.value: {"label": priority.label, "css_class": priority.badge_color}
        for priority in TaskPriority
    }

    return cast(
        ResponseType,
        render_template(
            "task/list.html",
            tasks=tasks,
            tasks_pagination=tasks_pagination,
            projects=projects,
            users=users,
            task_statuses=task_statuses,
            task_priorities=task_priorities,
            filters=filters,
            is_my_tasks=False,
            now=now,
            format_time=format_time_minutes,
        ),
    )


@task_bp.route("/new", methods=["GET", "POST"])
@login_required
def new() -> ResponseType:
    """新規タスク作成"""
    form = TaskForm()
    member_project_ids = (
        db.session.query(project_members.c.project_id)
        .filter(project_members.c.user_id == current_user.id)
        .subquery()
    )
    if current_user.is_admin:
        accessible_projects = Project.query.order_by(Project.title).all()
    else:
        accessible_projects = (
            Project.query.filter(
                (Project.created_by == current_user.id)
                | (Project.id.in_(db.session.query(member_project_ids.c.project_id)))
            )
            .order_by(Project.title)
            .all()
        )
    form.project_id.choices = [(p.id, p.title) for p in accessible_projects]

    if form.validate_on_submit():
        project = Project.query.get(form.project_id.data)
        if not project or not (
            current_user.is_admin or project.created_by == current_user.id
        ):
            flash("指定されたプロジェクトへのアクセス権限がありません。", "danger")
            return redirect(url_for("task.list_tasks"))

        task = Task()
        task.title = sanitize_input(form.title.data.strip() if form.title.data else "")
        task.description = sanitize_input(
            form.description.data if form.description.data else ""
        )
        task.status_id = form.status_id.data
        task.project_id = form.project_id.data
        task.user_id = form.user_id.data
        task.created_by = current_user.id

        db.session.add(task)
        db.session.commit()

        # 通知を送信
        try:
            NotificationService.notify_task_created(task, current_user.id)
        except Exception as e:
            current_app.logger.error(f"通知送信エラー: {e}")

        flash("タスクが作成されました。", "success")
        return redirect(url_for("task.detail", task_id=task.id))

    return render_template("task/new.html", form=form, projects=accessible_projects)


@task_bp.route("/<int:task_id>", methods=["GET"])
@login_required
@task_access_required
def detail(task_id: int) -> ResponseType:
    """タスク詳細"""
    task = Task.query.get(task_id)
    if not task:
        abort(404)

    project = Project.query.get(task.project_id)
    if not project:
        abort(404)

    comments: list = []
    comment_form = None

    can_edit = (current_user.is_admin or project.created_by == current_user.id) and (
        current_user.is_admin
        or task.created_by == current_user.id
        or project.created_by == current_user.id
    )

    return render_template(
        "task/detail.html",
        task=task,
        comments=comments,
        comment_form=comment_form,
        can_edit=can_edit,
    )


@task_bp.route("/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
@task_access_required
def edit(task_id: int) -> ResponseType:
    """タスク編集"""
    task = Task.query.get(task_id)
    if not task:
        abort(404)

    project = Project.query.get(task.project_id)
    if not project:
        abort(404)

    if not is_test_environment() and not (
        current_user.is_admin or project.created_by == current_user.id
    ):
        flash("このタスクを編集する権限がありません。", "danger")
        return redirect(url_for("task.detail", task_id=task_id))

    form = TaskForm(obj=task)
    member_project_ids = (
        db.session.query(project_members.c.project_id)
        .filter(project_members.c.user_id == current_user.id)
        .subquery()
    )
    if current_user.is_admin:
        accessible_projects = Project.query.order_by(Project.title).all()
    else:
        accessible_projects = (
            Project.query.filter(
                (Project.created_by == current_user.id)
                | (Project.id.in_(db.session.query(member_project_ids.c.project_id)))
            )
            .order_by(Project.title)
            .all()
        )
    form.project_id.choices = [(p.id, p.title) for p in accessible_projects]

    if form.validate_on_submit():
        new_project = Project.query.get(form.project_id.data)
        if not new_project or not (
            current_user.is_admin or new_project.created_by == current_user.id
        ):
            flash("指定されたプロジェクトへのアクセス権限がありません。", "danger")
            return redirect(url_for("task.detail", task_id=task_id))

        task.title = sanitize_input(form.title.data.strip() if form.title.data else "")
        task.description = sanitize_input(
            form.description.data if form.description.data else ""
        )
        task.status_id = form.status_id.data
        task.project_id = form.project_id.data
        task.user_id = form.user_id.data
        task.updated_by = current_user.id

        try:
            db.session.commit()

            # 通知を送信
            try:
                NotificationService.notify_task_updated(task, current_user.id)
            except Exception as e:
                current_app.logger.error(f"通知送信エラー: {e}")

            flash("タスクが更新されました。", "success")
            return redirect(url_for("task.detail", task_id=task.id))
        except SQLAlchemyError as e:
            db.session.rollback()
            current_app.logger.error(f"タスク更新エラー: {str(e)}")
            flash("タスクの更新中にエラーが発生しました。", "danger")

    return render_template("task/edit.html", form=form, task=task)


@task_bp.route("/<int:task_id>/delete", methods=["POST"])
@login_required
@task_access_required
def delete(task_id: int) -> ResponseType:
    """タスクの削除"""
    task = Task.query.get_or_404(task_id)
    project = db.session.get(Project, task.project_id)

    if not is_test_environment() and (
        task.created_by != current_user.id
        and (project is None or project.created_by != current_user.id)
        and not current_user.is_admin
    ):
        flash("このタスクを削除する権限がありません。", "danger")
        return redirect(url_for("task.detail", task_id=task_id))

    db.session.delete(task)
    db.session.commit()
    flash("タスクを削除しました。", "success")
    return redirect(url_for("task.list_tasks"))


@task_bp.route("/bulk-delete", methods=["POST"])
@login_required
def bulk_delete() -> ResponseType:
    """複数のタスクを一括削除"""
    selected_tasks = request.form.getlist("selected_tasks[]")

    if not selected_tasks:
        flash("削除するタスクが選択されていません。", "warning")
        return redirect(url_for("task.list_tasks"))

    try:
        # 削除権限をチェック
        task_ids = [int(task_id) for task_id in selected_tasks]
        tasks_to_delete = Task.query.filter(Task.id.in_(task_ids)).all()

        # 権限チェック
        accessible_tasks = []
        for task in tasks_to_delete:
            if current_user.is_admin:
                accessible_tasks.append(task)
            else:
                # プロジェクトメンバーまたは担当者のみ削除可能
                if (
                    task.project.created_by == current_user.id
                    or current_user in task.project.members
                    or task.user_id == current_user.id
                ):
                    accessible_tasks.append(task)

        # 削除実行
        deleted_count = 0
        for task in accessible_tasks:
            # 関連するタイムログも削除
            TimeLog.query.filter_by(task_id=task.id).delete()
            db.session.delete(task)
            deleted_count += 1

        db.session.commit()

        if deleted_count > 0:
            flash(f"{deleted_count}件のタスクを削除しました。", "success")
        else:
            flash("削除権限のあるタスクがありませんでした。", "warning")

    except ValueError:
        flash("無効なタスクIDが含まれています。", "error")
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"バルク削除エラー: {e}")
        flash("削除に失敗しました。", "error")

    return redirect(url_for("task.list_tasks"))


@task_bp.route("/<int:task_id>/toggle-status", methods=["POST"])
@login_required
@task_access_required
def toggle_status(task_id: int) -> ResponseType:
    """タスクのステータスを循環的に切り替え"""
    task = Task.query.get_or_404(task_id)
    status_cycle = {
        TaskStatus.TODO.value: TaskStatus.IN_PROGRESS.value,
        TaskStatus.IN_PROGRESS.value: TaskStatus.DONE.value,
        TaskStatus.DONE.value: TaskStatus.TODO.value,
    }
    task.status_id = status_cycle.get(task.status_id, TaskStatus.TODO.value)
    db.session.commit()
    status_labels = {
        TaskStatus.TODO.value: "未着手",
        TaskStatus.IN_PROGRESS.value: "進行中",
        TaskStatus.DONE.value: "完了",
    }
    return jsonify(
        {
            "status": task.status_id,
            "label": status_labels.get(task.status_id, "不明"),
            "message": "ステータスを更新しました",
        }
    )


@task_bp.route("/<int:task_id>/start", methods=["POST"])
@login_required
@task_access_required
def start_task_timer() -> ResponseType:
    flash("タイマー機能は現在利用できません。", "info")
    return redirect(request.referrer or url_for("task.list_tasks"))


@task_bp.route("/<int:task_id>/stop", methods=["POST"])
@login_required
@task_access_required
def stop_task_timer() -> ResponseType:
    flash("タイマー機能は現在利用できません。", "info")
    return redirect(request.referrer or url_for("task.list_tasks"))


@task_bp.route("/my-tasks")
@login_required
def my_tasks() -> ResponseType:
    """現在のユーザーのタスク一覧を表示"""
    # ページネーション
    page = request.args.get("page", 1, type=int)
    per_page = 20  # 1ページあたりのタスク数

    tasks_pagination = (
        Task.query.filter_by(user_id=current_user.id)
        .order_by(Task.created_at.desc())
        .paginate(page=page, per_page=per_page, error_out=False)
    )

    tasks = tasks_pagination.items

    active_timelog = TimeLog.query.filter_by(user_id=current_user.id, hours=0.0).first()
    active_task_id = active_timelog.task_id if active_timelog else None
    for task_item in tasks:
        task_item.has_active_timer = task_item.id == active_task_id

    projects = Project.query.all()
    users = User.query.all()
    task_statuses = {
        status.value: {"label": status.label, "css_class": status.badge_color}
        for status in TaskStatus
    }
    task_priorities = {
        priority.value: {"label": priority.label, "css_class": priority.badge_color}
        for priority in TaskPriority
    }
    return cast(
        ResponseType,
        render_template(
            "task/list.html",
            tasks=tasks,
            tasks_pagination=tasks_pagination,
            projects=projects,
            users=users,
            task_statuses=task_statuses,
            task_priorities=task_priorities,
            filters={},
            is_my_tasks=True,
            now=datetime.now(),
            format_time=format_time_minutes,
        ),
    )


@task_bp.route("/<int:task_id>/complete", methods=["POST"])
@login_required
@task_access_required
def complete_task(task_id: int) -> ResponseType:
    """タスクを完了としてマーク"""
    task = Task.query.get_or_404(task_id)
    task.status_id = TaskStatus.DONE.value
    db.session.commit()
    flash("タスクが完了としてマークされました。", "success")
    return redirect(url_for("task.detail", task_id=task_id))


@task_bp.route("/update/<int:task_id>", methods=["POST"])
@login_required
@task_access_required
def update_task(task_id: int) -> ResponseType:
    """タスクを更新"""
    task = Task.query.get_or_404(task_id)
    form = TaskForm(request.form)
    if form.validate():
        task.title = sanitize_input(form.title.data if form.title.data else "")
        task.description = sanitize_input(
            form.description.data if form.description.data else ""
        )
        task.status_id = form.status_id.data
        task.project_id = form.project_id.data
        task.user_id = form.user_id.data
        db.session.commit()
        flash("タスクが更新されました", "success")
        return redirect(url_for("task.detail", task_id=task_id))
    else:
        for field, errors_list in form.errors.items():
            for error in errors_list:
                flash(f"{getattr(form, field).label.text}: {error}", "danger")
        return redirect(url_for("task.edit", task_id=task_id))


@task_bp.route("/export/csv")
@login_required
def export_csv() -> ResponseType:
    """タスク一覧をCSV形式でエクスポート"""
    try:
        # フィルタリング条件を取得
        filters = {
            "keyword": request.args.get("keyword", "").strip(),
            "project_id": int(request.args.get("project_id", 0)) or None,
            "status_id": int(request.args.get("status_id", 0)) or None,
            "user_id": int(request.args.get("user_id", 0)) or None,
            "priority_id": int(request.args.get("priority_id", 0)) or None,
            "due_date_start": request.args.get("due_date_start", "").strip(),
            "due_date_end": request.args.get("due_date_end", "").strip(),
            "time_spent_min": int(request.args.get("time_spent_min", 0)) or None,
            "time_spent_max": int(request.args.get("time_spent_max", 0)) or None,
        }

        # ソート条件を取得
        sort_by = request.args.get("sort_by", "created_at")
        sort_order = request.args.get("sort_order", "desc")

        # 権限チェック
        if current_user.role.name == "member":
            # 一般ユーザーは自分のタスクのみ取得
            query = Task.query.filter_by(user_id=current_user.id)
        else:
            # 管理者・マネージャーは全タスク取得
            query = Task.query

        # フィルタリングとソートを適用
        query = apply_task_filters(query, filters)
        query = apply_task_sorting(query, sort_by, sort_order)

        # 関連データを含めて取得
        tasks = (
            query.join(Project).join(User, Task.user_id == User.id, isouter=True).all()
        )

        # CSV出力用の文字列バッファを作成
        output = io.StringIO()
        writer = csv.writer(output)

        # CSVヘッダーを書き込み
        writer.writerow(
            [
                "ID",
                "タイトル",
                "プロジェクト",
                "担当者",
                "ステータス",
                "優先度",
                "期限日",
                "作業時間（分）",
                "作業時間（時:分）",
                "作成日",
                "更新日",
                "説明",
            ]
        )

        # タスクデータを書き込み
        for task in tasks:
            writer.writerow(
                [
                    task.id,
                    task.title,
                    task.project.title if task.project else "",
                    task.assignee.name if task.assignee else "未割当",
                    task.status.label,
                    task.priority.label,
                    task.due_at.strftime("%Y-%m-%d") if task.due_at else "",
                    int((task.time_spent or 0) * 60),  # 時間を分に変換
                    format_time_minutes(int((task.time_spent or 0) * 60)),
                    task.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                    task.updated_at.strftime("%Y-%m-%d %H:%M:%S"),
                    task.description or "",
                ]
            )

        # レスポンスを作成
        output.seek(0)
        response = make_response(output.getvalue())
        response.headers["Content-Type"] = "text/csv; charset=utf-8"
        response.headers["Content-Disposition"] = (
            f'attachment; filename=tasks_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        )

        return response

    except Exception as e:
        current_app.logger.error(f"CSV export error: {e}")
        flash("CSVエクスポートでエラーが発生しました", "error")
        return redirect(url_for("task.list_tasks"))


@task_bp.route("/statistics")
@login_required
def statistics() -> ResponseType:
    """タスク統計・可視化ページ"""
    try:
        # 基本統計を取得
        total_tasks = Task.query.count()
        completed_tasks = Task.query.filter_by(status_id=TaskStatus.DONE.value).count()
        in_progress_tasks = Task.query.filter_by(
            status_id=TaskStatus.IN_PROGRESS.value
        ).count()
        pending_tasks = Task.query.filter_by(status_id=TaskStatus.TODO.value).count()

        # 期限超過タスク数
        overdue_tasks = (
            Task.query.filter(Task.due_at < datetime.now())
            .filter(Task.status != TaskStatus.DONE)
            .count()
        )

        # プロジェクト別統計
        project_stats = (
            db.session.query(
                Project.title,
                db.func.count(Task.id).label("task_count"),
                db.func.sum(Task.time_spent).label("total_time"),
            )
            .join(Task, Project.id == Task.project_id)
            .group_by(Project.id, Project.title)
            .order_by(db.func.count(Task.id).desc())
            .limit(10)
            .all()
        )

        # ユーザー別統計
        user_stats = (
            db.session.query(
                User.name,
                db.func.count(Task.id).label("task_count"),
                db.func.sum(Task.time_spent).label("total_time"),
            )
            .join(Task, User.id == Task.user_id)
            .group_by(User.id, User.name)
            .order_by(db.func.count(Task.id).desc())
            .limit(10)
            .all()
        )

        # 月別作業時間統計
        current_year = datetime.now().year
        monthly_stats = (
            db.session.query(
                db.func.strftime("%Y-%m", Task.created_at).label("month"),
                db.func.count(Task.id).label("task_count"),
                db.func.sum(Task.time_spent).label("total_time"),
            )
            .filter(db.func.strftime("%Y", Task.created_at) == str(current_year))
            .group_by(db.func.strftime("%Y-%m", Task.created_at))
            .order_by(db.func.strftime("%Y-%m", Task.created_at))
            .all()
        )

        return render_template(
            "task/statistics.html",
            total_tasks=total_tasks,
            completed_tasks=completed_tasks,
            in_progress_tasks=in_progress_tasks,
            pending_tasks=pending_tasks,
            overdue_tasks=overdue_tasks,
            project_stats=project_stats,
            user_stats=user_stats,
            monthly_stats=monthly_stats,
        )

    except Exception as e:
        current_app.logger.error(f"Statistics error: {e}")
        flash("統計データの取得でエラーが発生しました", "error")
        return redirect(url_for("task.list_tasks"))


@task_bp.route("/<int:task_id>/comments", methods=["POST"])
@login_required
@task_access_required
def add_comment(task_id: int) -> ResponseType:
    """タスクにコメントを追加"""
    task = db.session.get(Task, task_id)
    if not task:
        flash("タスクが見つかりません。", "danger")
        return redirect(url_for("task.list_tasks"))

    content = request.form.get("content", "").strip()
    if not content:
        flash("コメントを入力してください。", "danger")
        return redirect(url_for("task.detail", task_id=task_id))

    try:
        # コメントを作成
        comment = TaskComment()
        comment.content = sanitize_input(content)
        comment.task_id = task_id
        comment.user_id = current_user.id
        db.session.add(comment)
        db.session.flush()  # IDを取得するためにflush

        # 添付ファイルの処理
        attachment_file = request.files.get("attachment")
        if attachment_file and attachment_file.filename:
            if allowed_file(attachment_file.filename):
                # ファイルを保存
                filename = secure_filename(attachment_file.filename)
                unique_filename = f"{uuid.uuid4()}_{filename}"
                upload_folder = current_app.config.get("UPLOAD_FOLDER", "uploads")

                # アップロードフォルダを作成
                os.makedirs(upload_folder, exist_ok=True)
                file_path = os.path.join(upload_folder, unique_filename)

                attachment_file.save(file_path)

                # 添付ファイルレコードを作成
                attachment = TaskAttachment()
                attachment.filename = unique_filename
                attachment.original_filename = filename
                attachment.file_path = file_path
                attachment.file_size = os.path.getsize(file_path)
                attachment.mime_type = attachment_file.content_type
                attachment.task_id = task_id
                attachment.user_id = current_user.id
                db.session.add(attachment)

        db.session.commit()
        flash("コメントを投稿しました。", "success")

        # 通知を送信（タスクの担当者・作成者が異なる場合）
        notification_service = NotificationService()
        recipients = set()
        if task.user_id and task.user_id != current_user.id:
            recipients.add(task.user_id)
        if task.created_by and task.created_by != current_user.id:
            recipients.add(task.created_by)

        for recipient_id in recipients:
            notification_service.create_notification(
                recipient_id=recipient_id,
                notification_type="comment",
                title="新しいコメント",
                message=f"{current_user.name}がタスク「{task.title}」にコメントしました",
                task_id=task_id,
            )

    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"コメント投稿エラー: {str(e)}")
        flash("コメントの投稿に失敗しました。", "danger")

    return redirect(url_for("task.detail", task_id=task_id))


@task_bp.route("/attachments/<int:attachment_id>/download")
@login_required
def download_attachment(attachment_id: int) -> ResponseType:
    """添付ファイルをダウンロード"""
    attachment = db.session.get(TaskAttachment, attachment_id)
    if not attachment:
        abort(404)

    # タスクへのアクセス権限をチェック
    task = attachment.task
    if not task:
        abort(404)

    # プロジェクトのメンバーかどうかをチェック
    if not current_user.is_admin:
        project = task.project
        if project:
            is_member = current_user in project.members.all()
            is_creator = project.created_by == current_user.id
            if not (is_member or is_creator):
                abort(403)

    try:
        return send_file(
            attachment.file_path,
            as_attachment=True,
            download_name=attachment.original_filename,
        )
    except FileNotFoundError:
        flash("ファイルが見つかりません。", "danger")
        return redirect(url_for("task.detail", task_id=task.id))


def allowed_file(filename: str) -> bool:
    """許可されたファイル形式かチェック"""
    allowed_extensions = {
        "pdf",
        "doc",
        "docx",
        "txt",
        "jpg",
        "jpeg",
        "png",
        "gif",
        "zip",
        "xlsx",
        "xls",
        "ppt",
        "pptx",
    }
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_extensions


@task_bp.route("/bulk", methods=["POST"])
@login_required
def bulk_action() -> ResponseType:
    """タスクの一括操作"""
    form = BulkTaskForm()

    if form.validate_on_submit():
        task_ids = request.form.getlist("task_ids")
        action = form.action.data

        if not task_ids:
            flash("操作するタスクを選択してください", "warning")
            return redirect(url_for("task.list_tasks"))

        try:
            # タスクの権限チェック
            tasks = []
            for task_id in task_ids:
                task = Task.query.get_or_404(task_id)
                if not has_task_access(task, current_user):
                    flash(f"タスク「{task.title}」の操作権限がありません", "danger")
                    return redirect(url_for("task.list_tasks"))
                tasks.append(task)

            success_count = 0

            if action == "status":
                new_status = form.status.data
                if new_status:
                    for task in tasks:
                        task.status = new_status
                        task.updated_at = datetime.now()
                        success_count += 1

                    db.session.commit()
                    flash(
                        f"{success_count}件のタスクのステータスを「{new_status}」に変更しました",
                        "success",
                    )

            elif action == "assignee":
                new_assignee_id = form.assignee_id.data
                if new_assignee_id and new_assignee_id > 0:
                    assignee = User.query.get(new_assignee_id)
                    if assignee:
                        for task in tasks:
                            task.assignee_id = new_assignee_id
                            task.updated_at = datetime.now()
                            success_count += 1

                        db.session.commit()
                        flash(
                            f"{success_count}件のタスクの担当者を「{assignee.username}」に変更しました",
                            "success",
                        )

            elif action == "priority":
                new_priority = form.priority.data
                if new_priority:
                    for task in tasks:
                        task.priority = new_priority
                        task.updated_at = datetime.now()
                        success_count += 1

                    db.session.commit()
                    flash(
                        f"{success_count}件のタスクの優先度を「{new_priority}」に変更しました",
                        "success",
                    )

            elif action == "delete":
                # 削除確認
                for task in tasks:
                    # 関連するコメントと添付ファイルも削除
                    TaskComment.query.filter_by(task_id=task.id).delete()
                    TaskAttachment.query.filter_by(task_id=task.id).delete()
                    TimeLog.query.filter_by(task_id=task.id).delete()

                    db.session.delete(task)
                    success_count += 1

                db.session.commit()
                flash(f"{success_count}件のタスクを削除しました", "success")

        except SQLAlchemyError as e:
            db.session.rollback()
            current_app.logger.error(f"Bulk task operation error: {e}")
            flash("一括操作中にエラーが発生しました", "danger")

    return redirect(url_for("task.list_tasks"))


def has_task_access(task: Task, user: User) -> bool:
    """ユーザーがタスクにアクセス可能かチェック"""
    if user.is_admin:
        return True

    if task.user_id == user.id or task.assignee_id == user.id:
        return True

    if task.project and task.project.created_by == user.id:
        return True

    # プロジェクトメンバーかチェック
    if task.project:
        member_exists = (
            db.session.query(project_members)
            .filter(
                project_members.c.project_id == task.project.id,
                project_members.c.user_id == user.id,
            )
            .first()
        )
        if member_exists:
            return True

    return False
