from flask import Blueprint, render_template, url_for, flash, redirect, request, abort
from app import db
from app.projects.forms import ProjectForm
from app.projects.models import Project
from flask_login import login_required

projects = Blueprint("projects", __name__)


@projects.route("/project/new", methods=["GET", "POST"])
@login_required
def new_project():
    form = ProjectForm()
    if form.validate_on_submit():
        project = Project(name=form.name.data, description=form.description.data)
        db.session.add(project)
        db.session.commit()
        flash("プロジェクトが作成されました！", "success")
        return redirect(url_for("main.home"))
    return render_template(
        "edit_project.html", title="プロジェクトを追加", form=form, button_text="追加"
    )


@projects.route("/project/<int:project_id>")
@login_required
def project(project_id):
    project = Project.query.get_or_404(project_id)
    return render_template("project.html", title=project.name, project=project)


@projects.route("/project/<int:project_id>/update", methods=["GET", "POST"])
@login_required
def update_project(project_id):
    project = Project.query.get_or_404(project_id)
    form = ProjectForm()
    if form.validate_on_submit():
        project.name = form.name.data
        project.description = form.description.data
        db.session.commit()
        flash("プロジェクトが更新されました！", "success")
        return redirect(url_for("projects.project", project_id=project.id))
    elif request.method == "GET":
        form.name.data = project.name
        form.description.data = project.description
    return render_template(
        "edit_project.html", title="プロジェクトを編集", form=form, button_text="更新"
    )


@projects.route("/project/<int:project_id>/delete", methods=["POST"])
@login_required
def delete_project(project_id):
    project = Project.query.get_or_404(project_id)
    db.session.delete(project)
    db.session.commit()
    flash("プロジェクトが削除されました！", "success")
    return redirect(url_for("main.home"))
