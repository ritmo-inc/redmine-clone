"""
プロジェクト管理機能 - 初心者向けシンプル実装
プロジェクトの作成、表示、編集、削除機能
"""

from datetime import datetime

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required

from app import db
from app.forms.project import ProjectForm, ProjectMemberForm
from app.models.project import Project, project_members
from app.models.task import Task
from app.models.user import User

project_bp = Blueprint("project", __name__)


def sanitize_input(text):
    """入力データの安全な処理"""
    if text:
        return text.strip()
    return ""


def check_project_access(project):
    """プロジェクトアクセス権限をチェック"""
    if not current_user.is_authenticated:
        return False

    # 管理者またはプロジェクト作成者はアクセス可能
    if current_user.is_admin or project.created_by == current_user.id:
        return True

    # プロジェクトメンバーもアクセス可能
    for member in project.members:
        if member.id == current_user.id:
            return True

    return False


def get_project_statistics(project_id: int) -> Dict[str, Any]:
    """プロジェクトの統計情報を取得"""
    # タスク統計
    total_tasks = Task.query.filter_by(project_id=project_id).count()
    completed_tasks = Task.query.filter_by(
        project_id=project_id, status_id=3  # DONE
    ).count()
    in_progress_tasks = Task.query.filter_by(
        project_id=project_id, status_id=2  # IN_PROGRESS
    ).count()

    # 完成率計算
    completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

    # 作業時間統計
    total_hours = (
        db.session.query(func.sum(TimeLog.hours))
        .join(Task)
        .filter(Task.project_id == project_id)
        .scalar()
        or 0
    )

    # 最近7日間のアクティビティ
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_tasks = (
        Task.query.filter(Task.project_id == project_id, Task.updated_at >= week_ago)
        .order_by(Task.updated_at.desc())
        .limit(5)
        .all()
    )

    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "in_progress_tasks": in_progress_tasks,
        "completion_rate": round(completion_rate, 1),
        "total_hours": round(total_hours, 1),
        "recent_tasks": recent_tasks,
        "pending_tasks": total_tasks - completed_tasks - in_progress_tasks,
    }


@project_bp.route("/")
@login_required
def list_projects() -> ResponseType:  # Renamed from list to avoid conflict
    """プロジェクト一覧を表示 (簡素化)"""
    page = request.args.get("page", 1, type=int)
    per_page = current_app.config.get("ITEMS_PER_PAGE", 20)

    if current_user.is_admin:
        projects_query = Project.query.order_by(Project.created_at.desc())
    else:
        member_project_ids = (
            db.session.query(project_members.c.project_id)
            .filter(project_members.c.user_id == current_user.id)
            .subquery()
        )
        projects_query = Project.query.filter(
            (Project.created_by == current_user.id)
            | (Project.id.in_(db.session.query(member_project_ids.c.project_id)))
        ).order_by(Project.created_at.desc())

    pagination = projects_query.paginate(page=page, per_page=per_page, error_out=False)
    projects = pagination.items

    return render_template(
        "project/list.html", projects=projects, pagination=pagination
    )


@project_bp.route("/<int:project_id>")
@login_required
@project_access_required
def detail(project_id: int) -> ResponseType:
    """プロジェクト詳細を表示 (簡素化)"""
    project = db.session.get(Project, project_id)
    if not project:
        flash("このプロジェクトは存在しません。", "danger")
        return redirect(url_for("project.list_projects"))

    tasks = (
        Task.query.filter_by(project_id=project_id)
        .order_by(Task.created_at.desc())
        .all()
    )
    now = datetime.utcnow()
    statistics = get_project_statistics(project_id)  # プロジェクト統計情報の取得
    return render_template(
        "project/detail.html",
        project=project,
        tasks=tasks,
        now=now,
        statistics=statistics,
    )


@project_bp.route("/new", methods=["GET", "POST"])
@login_required
def new() -> ResponseType:
    """新規プロジェクト作成 (簡素化)"""
    form = ProjectForm()
    if form.validate_on_submit():
        try:
            title_data = form.title.data
            description_data = form.description.data
            project = Project(
                title=sanitize_input(title_data.strip() if title_data else ""),
                description=sanitize_input(
                    description_data if description_data else ""
                ),
                status=form.status.data,
                created_by=current_user.id,
            )
            project.members.append(current_user)
            db.session.add(project)
            db.session.commit()
            flash("プロジェクトが作成されました。", "success")
            return redirect(url_for("project.detail", project_id=project.id))
        except IntegrityError:
            db.session.rollback()
            flash("同じ名前のプロジェクトが既に存在します。", "danger")
        except Exception:
            db.session.rollback()
            flash("プロジェクトの作成に失敗しました。", "danger")
    return render_template("project/new.html", form=form)


@project_bp.route("/<int:project_id>/edit", methods=["GET", "POST"])
@login_required
@project_access_required
def edit(project_id: int) -> ResponseType:
    """プロジェクトの編集 (簡素化)"""
    project = db.session.get(Project, project_id)
    if not project:
        flash("このプロジェクトは存在しません。", "danger")
        return redirect(url_for("project.list_projects"))

    if not (current_user.is_admin or project.created_by == current_user.id):
        flash("このプロジェクトを編集する権限がありません。", "danger")
        return redirect(url_for("project.detail", project_id=project_id))

    form = ProjectForm(obj=project)
    if form.validate_on_submit():
        try:
            title_data = form.title.data
            description_data = form.description.data
            project.title = sanitize_input(title_data.strip() if title_data else "")
            project.description = sanitize_input(
                description_data if description_data else ""
            )
            project.status = form.status.data
            db.session.commit()
            flash("プロジェクトを更新しました。", "success")
            return redirect(url_for("project.detail", project_id=project.id))
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"プロジェクト更新エラー: {str(e)}")
            flash("プロジェクトの更新に失敗しました。", "danger")
            return redirect(url_for("project.list_projects"))
    return render_template("project/edit.html", form=form, project=project)


@project_bp.route("/<int:project_id>/delete", methods=["POST"])
@login_required
@project_access_required
def delete(project_id: int) -> ResponseType:
    """プロジェクトの削除 (簡素化)"""
    project = db.session.get(Project, project_id)
    if not project:
        flash("このプロジェクトは存在しません。", "danger")
        return redirect(url_for("project.list_projects"))

    if not (current_user.is_admin or project.created_by == current_user.id):
        flash("このプロジェクトを削除する権限がありません。", "danger")
        return redirect(url_for("project.detail", project_id=project_id))
    try:
        Task.query.filter_by(project_id=project_id).delete()
        db.session.delete(project)
        db.session.commit()
        flash("プロジェクトが削除されました！", "success")
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"プロジェクト削除エラー: {str(e)}")
        flash("プロジェクトの削除に失敗しました。", "danger")
    return redirect(url_for("project.list_projects"))


@project_bp.route("/<int:project_id>/members")
@login_required
@project_access_required
def members(project_id: int) -> ResponseType:
    """プロジェクトメンバー一覧表示 (簡素化)"""
    project = db.session.get(Project, project_id)
    if not project:
        flash("このプロジェクトは存在しません。", "danger")
        return redirect(url_for("project.list_projects"))

    can_manage = current_user.is_admin or project.created_by == current_user.id
    eligible_users = []
    if can_manage:
        project_member_ids = [member.id for member in project.members]
        eligible_users = User.query.filter(
            User.is_active.is_(True), User.id.notin_(project_member_ids)
        ).all()

    form = ProjectMemberForm()
    form.user_id.choices = [
        (user.id, f"{user.name} ({user.email})") for user in eligible_users
    ]

    return render_template(
        "project/members.html", project=project, form=form, can_manage=can_manage
    )


@project_bp.route("/<int:project_id>/members/add", methods=["POST"])
@login_required
@project_access_required
def add_member(project_id: int) -> ResponseType:
    """プロジェクトメンバー追加 (簡素化)"""
    project = db.session.get(Project, project_id)
    if not project:
        flash("このプロジェクトは存在しません。", "danger")
        return redirect(url_for("project.list_projects"))

    if not (current_user.is_admin or project.created_by == current_user.id):
        flash("メンバーを追加する権限がありません。", "danger")
        return redirect(url_for("project.members", project_id=project_id))

    form = ProjectMemberForm(request.form)
    project_member_ids = [member.id for member in project.members]
    eligible_users = User.query.filter(
        User.is_active.is_(True), User.id.notin_(project_member_ids)
    ).all()
    form.user_id.choices = [
        (user.id, f"{user.name} ({user.email})") for user in eligible_users
    ]

    if form.validate_on_submit():
        try:
            user = db.session.get(User, form.user_id.data)
            if not user:
                flash("指定されたユーザーが見つかりません。", "danger")
            elif user in project.members:
                flash("このユーザーは既にプロジェクトメンバーです。", "warning")
            else:
                project.members.append(user)
                db.session.commit()
                flash(f"{user.name}をプロジェクトメンバーに追加しました。", "success")
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"メンバー追加エラー: {str(e)}")
            flash("メンバー追加中にエラーが発生しました。", "danger")
    else:
        for field, errors_list in form.errors.items():  # Renamed errors to errors_list
            for error in errors_list:
                flash(f"{getattr(form, field).label.text}: {error}", "danger")

    return redirect(url_for("project.members", project_id=project_id))


@project_bp.route("/<int:project_id>/members/<int:user_id>/remove", methods=["POST"])
@login_required
@project_access_required
def remove_member(project_id: int, user_id: int) -> ResponseType:
    """プロジェクトメンバー削除 (簡素化)"""
    project = db.session.get(Project, project_id)
    if not project:
        flash("このプロジェクトは存在しません。", "danger")
        return redirect(url_for("project.list_projects"))

    if not (current_user.is_admin or project.created_by == current_user.id):
        flash("メンバーを削除する権限がありません。", "danger")
        return redirect(url_for("project.members", project_id=project_id))
    user = db.session.get(User, user_id)
    if not user:
        flash("指定されたユーザーが見つかりません。", "danger")
    elif user.id == project.created_by:
        flash("プロジェクト作成者を削除することはできません。", "warning")
    elif user not in project.members:
        flash("このユーザーはプロジェクトメンバーではありません。", "warning")
    else:
        try:
            Task.query.filter_by(project_id=project_id, user_id=user_id).update(
                {"user_id": None}
            )
            project.members.remove(user)
            db.session.commit()
            flash(f"{user.name}をプロジェクトから削除しました。", "success")
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"メンバー削除エラー: {str(e)}")
            flash("メンバー削除中にエラーが発生しました。", "danger")

    return redirect(url_for("project.members", project_id=project_id))


@project_bp.route("/<int:project_id>/analytics")
@login_required
@project_access_required
def analytics(project_id: int) -> ResponseType:
    """プロジェクト分析画面"""
    project = Project.query.get_or_404(project_id)

    # 詳細統計の取得
    statistics = get_project_statistics(project_id)

    # メンバー別統計
    member_stats = []
    for member in project.members:
        member_tasks = Task.query.filter_by(
            project_id=project_id, user_id=member.id
        ).count()
        member_completed = Task.query.filter_by(
            project_id=project_id, user_id=member.id, status_id=3
        ).count()
        member_hours = (
            db.session.query(func.sum(TimeLog.hours))
            .join(Task)
            .filter(Task.project_id == project_id, Task.user_id == member.id)
            .scalar()
            or 0
        )

        completion_rate = (
            (member_completed / member_tasks * 100) if member_tasks > 0 else 0
        )

        member_stats.append(
            {
                "user": member,
                "total_tasks": member_tasks,
                "completed_tasks": member_completed,
                "completion_rate": completion_rate,
                "total_hours": round(member_hours, 1),
            }
        )

    # 週間進捗データ（過去4週間）
    weekly_progress = []
    for week in range(4):
        week_start = datetime.utcnow() - timedelta(weeks=week + 1)
        week_end = datetime.utcnow() - timedelta(weeks=week)

        week_completed = Task.query.filter(
            Task.project_id == project_id,
            Task.status_id == 3,  # DONE
            Task.updated_at >= week_start,
            Task.updated_at < week_end,
        ).count()

        weekly_progress.append(
            {
                "week": (
                    f"{week_start.strftime('%m/%d')} - " f"{week_end.strftime('%m/%d')}"
                ),
                "completed_tasks": week_completed,
            }
        )

    return render_template(
        "project/analytics.html",
        project=project,
        statistics=statistics,
        member_stats=member_stats,
        weekly_progress=weekly_progress,
    )
