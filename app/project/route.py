from typing import List, Tuple, Union

from flask import (
    Blueprint,
    Response,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required
from sqlalchemy.exc import IntegrityError

from app import db
from app.core.exceptions import ValidationError
from app.project.form import ProjectForm, ProjectMemberForm
from app.project.model import Project, ProjectStatus
from app.security import require_permission
from app.task.model import Task
from app.user.model import User, project_members

project_bp = Blueprint("project", __name__)


@project_bp.route("/")
@login_required
def list() -> str:
    """プロジェクト一覧を表示"""
    # 管理者は全プロジェクトを表示
    if current_user.is_admin:
        projects = Project.query.order_by(Project.created_at.desc()).all()
    else:
        # 一般ユーザーはアクセス権のあるプロジェクトのみ表示
        # 自分が作成したプロジェクト、メンバーになっているプロジェクト、タスク割当のあるプロジェクトを取得
        # プロジェクトメンバーの中間テーブルからプロジェクトIDを取得
        member_project_ids = db.session.query(project_members.c.project_id).filter(
            project_members.c.user_id == current_user.id
        ).subquery()

        projects = (
            Project.query.filter(
                (Project.created_by == current_user.id)
                | (Project.id.in_(member_project_ids))
            )
            .order_by(Project.created_at.desc())
            .all()
        )

        # タスクが割り当てられているプロジェクトも表示
        task_projects = (
            Task.query.filter_by(user_id=current_user.id)
            .with_entities(Task.project_id)
            .distinct()
            .all()
        )
        task_project_ids = [p[0] for p in task_projects]

        for project_id in task_project_ids:
            project = Project.query.get(project_id)
            if project and project not in projects:
                projects.append(project)

    return render_template("project/list.html", projects=projects)


@project_bp.route("/<int:project_id>")
@login_required
def detail(project_id: int) -> str:
    """プロジェクト詳細を表示"""
    project = Project.query.get_or_404(project_id)

    # アクセス権のチェック
    if not project.is_accessible_by(current_user):
        flash("このプロジェクトへのアクセス権限がありません。", "danger")
        return redirect(url_for("project.list"))

    return render_template("project/detail.html", project=project)


@project_bp.route("/new", methods=["GET", "POST"])
@login_required
@require_permission("create_project")
def new() -> Union[str, Response]:
    """新規プロジェクト作成"""
    form = ProjectForm()
    if form.validate_on_submit():
        try:
            project = Project(
                title=form.title.data,
                description=form.description.data,
                status=form.status.data,
                start_date=form.start_date.data,
                end_date=form.end_date.data,
                created_by=current_user.id,
            )
            project.members.append(current_user)  # 作成者をメンバーに追加
            db.session.add(project)
            db.session.commit()
            flash("プロジェクトを作成しました。", "success")
            return redirect(url_for("project.detail", project_id=project.id))
        except IntegrityError:
            db.session.rollback()
            flash("同じ名前のプロジェクトが既に存在します。", "danger")
        except Exception as e:
            db.session.rollback()
            flash("プロジェクトの作成に失敗しました。", "danger")
    return render_template("project/new.html", form=form)


@project_bp.route("/<int:project_id>/edit", methods=["GET", "POST"])
@login_required
@require_permission("edit_project")
def edit(project_id: int) -> Union[str, Response]:
    """プロジェクトの編集"""
    try:
        project = Project.query.get_or_404(project_id)

        # アクセス権のチェック
        if not project.is_accessible_by(current_user):
            flash("このプロジェクトへのアクセス権限がありません。", "danger")
            return redirect(url_for("project.list"))

        if not current_user.can_edit_project(project):
            flash("このプロジェクトを編集する権限がありません。", "danger")
            return redirect(url_for("project.detail", project_id=project_id))

        form = ProjectForm(obj=project)
        if form.validate_on_submit():
            project.title = form.title.data
            project.description = form.description.data
            project.status = form.status.data
            project.start_date = form.start_date.data
            project.end_date = form.end_date.data
            db.session.commit()
            flash("プロジェクトを更新しました。", "success")
            return redirect(url_for("project.detail", project_id=project.id))
        elif request.method == "GET":
            form.title.data = project.title
            form.description.data = project.description
            form.status.data = project.status
        return render_template("project/edit.html", form=form, project=project)
    except Exception as e:
        flash("プロジェクトの更新に失敗しました。", "danger")
        return redirect(url_for("project.list"))


@project_bp.route("/<int:project_id>/delete", methods=["POST"])
@login_required
@require_permission("delete_project")
def delete(project_id: int) -> Response:
    """プロジェクトの削除"""
    try:
        project = Project.query.get_or_404(project_id)

        # アクセス権のチェック
        if not project.is_accessible_by(current_user):
            flash("このプロジェクトへのアクセス権限がありません。", "danger")
            return redirect(url_for("project.list"))

        if not current_user.can_delete_project(project):
            flash("このプロジェクトを削除する権限がありません。", "danger")
            return redirect(url_for("project.detail", project_id=project_id))

        # 関連するタスクを確認
        tasks = Task.query.filter_by(project_id=project_id).all()
        if tasks:
            flash("タスクが存在するプロジェクトは削除できません。", "warning")
            return redirect(url_for("project.detail", project_id=project_id))

        db.session.delete(project)
        db.session.commit()
        flash("プロジェクトが削除されました！", "success")
        return redirect(url_for("project.list"))
    except Exception as e:
        db.session.rollback()
        flash("プロジェクトの削除に失敗しました。", "danger")
        return redirect(url_for("project.list"))


@project_bp.route("/bulk-delete", methods=["POST"])
@login_required
def bulk_delete() -> Response:
    """プロジェクトの一括削除"""
    project_ids = request.form.getlist("selected_projects[]")
    if not project_ids:
        flash("プロジェクトが選択されていません。", "warning")
        return redirect(url_for("project.list"))

    # アクセス権のあるプロジェクトのみ削除
    accessible_projects = []
    for project_id in project_ids:
        project = Project.query.get(project_id)
        if (
            project
            and project.is_accessible_by(current_user)
            and (current_user.is_admin or project.created_by == current_user.id)
        ):
            accessible_projects.append(project)

    for project in accessible_projects:
        db.session.delete(project)

    db.session.commit()
    flash(f"{len(accessible_projects)}件のプロジェクトを削除しました。", "success")
    return redirect(url_for("project.list"))


@project_bp.route("/<int:project_id>/members")
@login_required
def members(project_id: int) -> str:
    """プロジェクトメンバー一覧表示"""
    project = Project.query.get_or_404(project_id)

    # アクセス権のチェック
    if not project.is_accessible_by(current_user):
        flash("このプロジェクトへのアクセス権限がありません。", "danger")
        return redirect(url_for("project.list"))

    # メンバー管理はプロジェクト作成者か管理者のみ可能
    can_manage = current_user.is_admin or project.created_by == current_user.id

    # プロジェクトに招待可能なユーザー（まだメンバーでないアクティブユーザー）
    eligible_users = []
    if can_manage:
        all_users = User.query.filter_by(is_active=True).all()
        project_member_ids = [member.id for member in project.members]
        eligible_users = [
            user for user in all_users if user.id not in project_member_ids
        ]

    form = ProjectMemberForm()
    form.user_id.choices = [
        (user.id, f"{user.name} ({user.email})") for user in eligible_users
    ]

    return render_template(
        "project/members.html", project=project, form=form, can_manage=can_manage
    )


@project_bp.route("/<int:project_id>/members/add", methods=["POST"])
@login_required
def add_member(project_id: int) -> Response:
    """プロジェクトメンバー追加"""
    project = Project.query.get_or_404(project_id)

    # 権限チェック：プロジェクト作成者または管理者のみが追加可能
    if not current_user.is_admin and project.created_by != current_user.id:
        flash("メンバーを追加する権限がありません。", "danger")
        return redirect(url_for("project.members", project_id=project_id))

    form = ProjectMemberForm()

    # プロジェクトに招待可能なユーザー（まだメンバーでないアクティブユーザー）
    all_users = User.query.filter_by(is_active=True).all()
    project_member_ids = [member.id for member in project.members]
    eligible_users = [user for user in all_users if user.id not in project_member_ids]
    form.user_id.choices = [
        (user.id, f"{user.name} ({user.email})") for user in eligible_users
    ]

    if form.validate_on_submit():
        try:
            user_id = form.user_id.data
            user = User.query.get(user_id)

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
            flash("メンバー追加中にエラーが発生しました。", "danger")

    return redirect(url_for("project.members", project_id=project_id))


@project_bp.route("/<int:project_id>/members/<int:user_id>/remove", methods=["POST"])
@login_required
def remove_member(project_id: int, user_id: int) -> Response:
    """プロジェクトメンバー削除"""
    project = Project.query.get_or_404(project_id)

    # 権限チェック：プロジェクト作成者または管理者のみが削除可能
    if not current_user.is_admin and project.created_by != current_user.id:
        flash("メンバーを削除する権限がありません。", "danger")
        return redirect(url_for("project.members", project_id=project_id))

    try:
        user = User.query.get(user_id)

        if not user:
            flash("指定されたユーザーが見つかりません。", "danger")
        elif user.id == project.created_by:
            flash("プロジェクト作成者を削除することはできません。", "warning")
        elif user not in project.members:
            flash("このユーザーはプロジェクトメンバーではありません。", "warning")
        else:
            # メンバー削除前に、このユーザーに割り当てられたタスクを確認
            assigned_tasks = Task.query.filter_by(
                project_id=project_id, user_id=user_id
            ).all()
            if assigned_tasks:
                for task in assigned_tasks:
                    task.user_id = None  # 担当者をnullに

                flash(
                    f"{user.name}に割り当てられていた{len(assigned_tasks)}件のタスクの担当者を解除しました。",
                    "warning",
                )

            project.members.remove(user)
            db.session.commit()
            flash(f"{user.name}をプロジェクトから削除しました。", "success")
    except Exception as e:
        db.session.rollback()
        flash("メンバー削除中にエラーが発生しました。", "danger")

    return redirect(url_for("project.members", project_id=project_id))
