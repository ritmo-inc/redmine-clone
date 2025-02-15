from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from app import db
from app.project.form import ProjectForm
from app.project.model import Project
from app.task.model import Task

project_bp = Blueprint("project", __name__)


@project_bp.route("/project/new", methods=["GET", "POST"])
@login_required
def new_project():
    form = ProjectForm()
    if form.validate_on_submit():
        project = Project(title=form.title.data, description=form.description.data)
        db.session.add(project)
        db.session.commit()
        flash("プロジェクトが作成されました！", "success")
        return redirect(url_for("project.project_list"))
    return render_template(
        "project/edit.html", title="プロジェクトを追加", form=form, button_text="追加"
    )


@project_bp.route("/project/<int:project_id>")
@login_required
def project(project_id):
    project = Project.query.get_or_404(project_id)
    tasks = Task.query.filter_by(project_id=project_id).all()
    total_time = sum(task.time for task in tasks)
    tasks_data = []
    for task in tasks:
        task_data = {
            "title": task.title,
            "status": task.get_status_label(),
            "priority": task.get_priority_label(),
            "time": task.time,
        }
        if hasattr(task, "start_date") and hasattr(task, "end_date"):
            task_data.update(
                {
                    "start_date": (
                        task.start_date.isoformat() if task.start_date else None
                    ),
                    "end_date": task.end_date.isoformat() if task.end_date else None,
                }
            )
        tasks_data.append(task_data)

    return render_template(
        "project/detail.html", project=project, tasks=tasks_data, total_time=total_time
    )


@project_bp.route("/project/<int:project_id>/update", methods=["GET", "POST"])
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


@project_bp.route("/project/<int:project_id>/delete", methods=["POST"])
@login_required
def delete_project(project_id):
    project = Project.query.get_or_404(project_id)
    db.session.delete(project)
    db.session.commit()
    flash("プロジェクトが削除されました！", "success")
    return redirect(url_for("project.project_list"))


@project_bp.route("/projects")
@login_required
def project_list():
    projects = Project.query.all()
    return render_template(
        "project/list.html", title="プロジェクト一覧", projects=projects
    )
