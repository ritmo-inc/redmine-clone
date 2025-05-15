from datetime import datetime

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required
from sqlalchemy.exc import IntegrityError

from app import db
from app.core.security import (
    project_access_required,
    sanitize_input,
)
from app.core.types import ResponseType
from app.project.form import ProjectForm, ProjectMemberForm
from app.project.model import Project
from app.task.model import Task
from app.timelog.model import TimeLog
from app.user.model import User

project_bp = Blueprint("project", __name__)


@project_bp.route("/")
@project_bp.route("")
@login_required
def list_projects() -> ResponseType:  # Renamed from list to avoid conflict
    """プロジェクト一覧を表示 (簡素化)"""
    page = request.args.get("page", 1, type=int)
    per_page = current_app.config.get("ITEMS_PER_PAGE", 20)

    projects_query = Project.query.order_by(Project.created_at.desc())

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
    return render_template("project/detail.html", project=project, tasks=tasks, now=now)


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
                user_id=current_user.id,
            )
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

    if not (current_user.role_id == 1 or project.user_id == current_user.id):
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

    if not (current_user.role_id == 1 or project.user_id == current_user.id):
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

    can_manage = current_user.role_id == 1 or project.user_id == current_user.id
    eligible_users = []
    if can_manage:
        eligible_users = User.query.all()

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

    if not (current_user.role_id == 1 or project.user_id == current_user.id):
        flash("メンバーを追加する権限がありません。", "danger")
        return redirect(url_for("project.members", project_id=project_id))

    form = ProjectMemberForm(request.form)
    eligible_users = User.query.all()
    form.user_id.choices = [
        (user.id, f"{user.name} ({user.email})") for user in eligible_users
    ]

    if form.validate_on_submit():
        try:
            user = db.session.get(User, form.user_id.data)
            if not user:
                flash("指定されたユーザーが見つかりません。", "danger")
            else:
                db.session.commit()
                flash(f"{user.name}をプロジェクトに追加しました。", "success")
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

    if not (current_user.role_id == 1 or project.user_id == current_user.id):
        flash("メンバーを削除する権限がありません。", "danger")
        return redirect(url_for("project.members", project_id=project_id))
    user = db.session.get(User, user_id)
    if not user:
        flash("指定されたユーザーが見つかりません。", "danger")
    elif user.id == project.user_id:
        flash("プロジェクト作成者を削除することはできません。", "warning")
    else:
        try:
            Task.query.filter_by(project_id=project_id, user_id=user_id).update(
                {"user_id": None}
            )
            db.session.commit()
            flash(f"{user.name}をプロジェクトから削除しました。", "success")
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"メンバー削除エラー: {str(e)}")
            flash("メンバー削除中にエラーが発生しました。", "danger")

    return redirect(url_for("project.members", project_id=project_id))


@project_bp.route("/<int:project_id>/charts")
@login_required
@project_access_required
def charts(project_id: int) -> ResponseType:
    """プロジェクトの分析チャートを表示"""
    project = db.session.get(Project, project_id)
    if not project:
        flash("このプロジェクトは存在しません。", "danger")
        return redirect(url_for("project.list_projects"))

    project_members = []

    task_ids = [task.id for task in Task.query.filter_by(project_id=project_id).all()]

    if task_ids:
        user_ids = (
            db.session.query(TimeLog.user_id)
            .filter(TimeLog.task_id.in_(task_ids))
            .distinct()
            .all()
        )
        user_ids = [user_id[0] for user_id in user_ids]

        for user_id in user_ids:
            user = db.session.get(User, user_id)
            if user:
                total_hours = (
                    db.session.query(db.func.sum(TimeLog.hours))
                    .filter(TimeLog.user_id == user_id, TimeLog.task_id.in_(task_ids))
                    .scalar()
                    or 0
                )

                task_count = Task.query.filter_by(
                    project_id=project_id, user_id=user_id
                ).count()

                avg_hours = 0
                if task_count > 0:
                    avg_hours = total_hours / task_count
                
                project_members.append(
                    {
                        "id": user.id,
                        "name": user.name,
                        "total_hours": total_hours,
                        "task_count": task_count,
                        "avg_hours": avg_hours,
                    }
                )

    return render_template(
        "project/charts.html", project=project, project_members=project_members
    )
