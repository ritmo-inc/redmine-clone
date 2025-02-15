from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from app import db
from app.project.form import ProjectForm
from app.project.model import Project
from app.task.model import Task

project_bp = Blueprint("project", __name__)


@project_bp.route("/projects")
@login_required
def project_list():
    projects = Project.query.all()
    return render_template(
        "project/list.html", title="プロジェクト一覧", projects=projects
    )


@project_bp.route("/projects/<int:project_id>")
@login_required
def project_detail(project_id):  # renamed from project to project_detail
    project = Project.query.get_or_404(project_id)
    tasks = Task.query.filter_by(project_id=project_id).all()
    total_time = sum(task.time for task in tasks)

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
        "project/detail.html", project=project, tasks=tasks_data, total_time=total_time
    )


@project_bp.route("/projects/new", methods=["GET", "POST"])
@login_required
def create_project():  # renamed from new_project to create_project
    form = ProjectForm()
    if form.validate_on_submit():
        project = Project(title=form.title.data, description=form.description.data)
        db.session.add(project)
        db.session.commit()
        flash("プロジェクトが作成されました！", "success")
        return redirect(url_for("project.project_list"))

    return render_template(
        "project/new.html",  # changed from edit.html to new.html
        title="新規プロジェクト作成",
        form=form,
        button_text="作成",
    )


@project_bp.route("/projects/<int:project_id>/edit", methods=["GET", "POST"])
@login_required
def update_project(project_id):
    project = Project.query.get_or_404(project_id)
    form = ProjectForm()

    if form.validate_on_submit():
        project.title = form.title.data
        project.description = form.description.data
        db.session.commit()
        flash("プロジェクトが更新されました！", "success")
        return redirect(url_for("project.project_list"))
    elif request.method == "GET":
        form.title.data = project.title
        form.description.data = project.description

    return render_template(
        "project/edit.html", title="プロジェクトを編集", form=form, button_text="更新"
    )


@project_bp.route("/projects/<int:project_id>/delete", methods=["POST"])
@login_required
def delete_project(project_id):
    project = Project.query.get_or_404(project_id)
    db.session.delete(project)
    db.session.commit()
    flash("プロジェクトが削除されました！", "success")
    return redirect(url_for("project.project_list"))
