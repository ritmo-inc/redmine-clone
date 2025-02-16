from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy.exc import IntegrityError

from app import db
from app.core.exceptions import ValidationError
from app.project.form import ProjectForm
from app.project.model import Project, ProjectStatus
from app.security import require_permission
from app.task.model import Task

project_bp = Blueprint("project", __name__)


@project_bp.route("/")
@login_required
def list():
    """プロジェクト一覧を表示"""
    projects = Project.query.order_by(Project.created_at.desc()).all()
    return render_template("project/list.html", projects=projects)


@project_bp.route("/<int:project_id>")
@login_required
def detail(project_id):
    """プロジェクト詳細を表示"""
    project = Project.query.get_or_404(project_id)
    return render_template("project/detail.html", project=project)


@project_bp.route("/new", methods=["GET", "POST"])
@login_required
@require_permission("create_project")
def new():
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
def edit(project_id):
    """プロジェクトの編集"""
    try:
        project = Project.query.get_or_404(project_id)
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
def delete(project_id):
    """プロジェクトの削除"""
    try:
        project = Project.query.get_or_404(project_id)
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
def bulk_delete():
    """プロジェクトの一括削除"""
    project_ids = request.form.getlist("selected_projects[]")
    if not project_ids:
        flash("プロジェクトが選択されていません。", "warning")
        return redirect(url_for("project.list"))

    Project.query.filter(Project.id.in_(project_ids)).delete(synchronize_session=False)
    db.session.commit()
    flash(f"{len(project_ids)}件のプロジェクトを削除しました。", "success")
    return redirect(url_for("project.list"))
