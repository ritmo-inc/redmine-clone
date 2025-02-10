from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import login_required

from app import db
from app.project.form import ProjectForm
from app.project.model import Project

project_bp = Blueprint("project", __name__)


@project_bp.route("/project/new", methods=["GET", "POST"])
@login_required
def new_project():
    form = ProjectForm()
    if form.validate_on_submit():
        project = Project(
            title=form.title.data,  # nameからtitleに変更
            description=form.description.data,
        )
        db.session.add(project)
        db.session.commit()
        flash("プロジェクトが作成されました！", "success")
        return redirect(url_for("main.home"))
    return render_template(
        "project/edit.html", title="プロジェクトを追加", form=form, button_text="追加"
    )


@project_bp.route("/project/<int:project_id>")
@login_required
def project(project_id):
    project = Project.query.get_or_404(project_id)
    return render_template("project/detail.html", title=project.name, project=project)


@project_bp.route("/project/<int:project_id>/update", methods=["GET", "POST"])
@login_required
def update_project(project_id):
    project = Project.query.get_or_404(project_id)
    form = ProjectForm()
    if form.validate_on_submit():
        project.name = form.name.data
        project.description = form.description.data
        db.session.commit()
        flash("プロジェクトが更新されました！", "success")
        return redirect(url_for("project.project", project_id=project.id))
    elif request.method == "GET":
        form.name.data = project.name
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
    return redirect(url_for("main.home"))


@project_bp.route("/projects")
@login_required
def project_list():
    projects = Project.query.all()
    return render_template(
        "project/list.html", title="プロジェクト一覧", projects=projects
    )
