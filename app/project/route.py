from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy.exc import IntegrityError

from app import db
from app.core.exceptions import ValidationError
from app.project.form import ProjectForm
from app.project.model import Project
from app.security import require_permission
from app.task.model import Task

project_bp = Blueprint("project", __name__)


@project_bp.route("/")
@login_required
def project_list():
    try:
        projects = Project.query.all()
        return render_template(
            "project/list.html", title="プロジェクト一覧", projects=projects
        )
    except Exception as e:
        flash("プロジェクト一覧の取得に失敗しました。", "danger")
        return redirect(url_for("main.home"))


@project_bp.route("/<int:project_id>")
@login_required
def project_detail(project_id):
    try:
        project = Project.query.get_or_404(project_id)
        tasks = Task.query.filter_by(project_id=project_id).all()
        total_time = sum(task.time for task in tasks if task.time)
        tasks_data = []
        for task in tasks:
            task_data = {
                "id": task.id,
                "title": task.title,
                "status": task.get_status_label(),
                "priority": task.get_priority_label(),
                "time": task.time,
                "due_at": task.due_at.strftime("%Y-%m-%d") if task.due_at else None,
            }
            tasks_data.append(task_data)
        return render_template(
            "project/detail.html",
            project=project,
            tasks=tasks_data,
            total_time=total_time,
        )
    except Exception as e:
        flash("プロジェクトの詳細情報の取得に失敗しました。", "danger")
        return redirect(url_for("project.project_list"))


@project_bp.route("/new", methods=["GET", "POST"])
@login_required
@require_permission("create_project")
def create_project():
    form = ProjectForm()
    if form.validate_on_submit():
        try:
            project = Project(
                title=form.title.data,
                description=form.description.data,
                created_by=current_user.id,
            )
            db.session.add(project)
            db.session.commit()
            flash("プロジェクトが作成されました！", "success")
            return redirect(url_for("project.project_list"))
        except IntegrityError:
            db.session.rollback()
            flash("同じ名前のプロジェクトが既に存在します。", "danger")
        except Exception as e:
            db.session.rollback()
            flash("プロジェクトの作成に失敗しました。", "danger")
    return render_template(
        "project/new.html", title="新規プロジェクト作成", form=form, button_text="作成"
    )


@project_bp.route("/<int:project_id>/edit", methods=["GET", "POST"])
@login_required
@require_permission("edit_project")
def update_project(project_id):
    try:
        project = Project.query.get_or_404(project_id)
        if not current_user.can_edit_project(project):
            flash("このプロジェクトを編集する権限がありません。", "danger")
            return redirect(url_for("project.project_detail", project_id=project_id))

        form = ProjectForm()
        if form.validate_on_submit():
            project.title = form.title.data
            project.description = form.description.data
            project.status = form.status.data
            db.session.commit()
            flash("プロジェクトが更新されました！", "success")
            return redirect(url_for("project.project_list"))
        elif request.method == "GET":
            form.title.data = project.title
            form.description.data = project.description
            form.status.data = project.status
        return render_template(
            "project/edit.html",
            title="プロジェクトを編集",
            form=form,
            button_text="更新",
        )
    except Exception as e:
        flash("プロジェクトの更新に失敗しました。", "danger")
        return redirect(url_for("project.project_list"))


@project_bp.route("/<int:project_id>/delete", methods=["POST"])
@login_required
@require_permission("delete_project")
def delete_project(project_id):
    try:
        project = Project.query.get_or_404(project_id)
        if not current_user.can_delete_project(project):
            flash("このプロジェクトを削除する権限がありません。", "danger")
            return redirect(url_for("project.project_detail", project_id=project_id))

        # 関連するタスクを確認
        tasks = Task.query.filter_by(project_id=project_id).all()
        if tasks:
            flash("タスクが存在するプロジェクトは削除できません。", "warning")
            return redirect(url_for("project.project_detail", project_id=project_id))

        db.session.delete(project)
        db.session.commit()
        flash("プロジェクトが削除されました！", "success")
        return redirect(url_for("project.project_list"))
    except Exception as e:
        db.session.rollback()
        flash("プロジェクトの削除に失敗しました。", "danger")
        return redirect(url_for("project.project_list"))
