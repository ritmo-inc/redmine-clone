"""API endpoints for projects."""

from typing import Tuple, Union

from flask import Blueprint, Response, jsonify
from flask_login import current_user, login_required

from app import db
from app.project.model import Project, project_members

api_project_bp = Blueprint("api_project", __name__, url_prefix="/api/projects")


@api_project_bp.route("/", methods=["GET"])
@login_required
def get_projects() -> Union[Response, Tuple[Response, int]]:
    """プロジェクト一覧を取得するAPIエンドポイント"""
    if current_user.is_admin:
        projects = Project.query.all()
    else:
        member_project_ids = (
            db.session.query(project_members.c.project_id)
            .filter(project_members.c.user_id == current_user.id)
            .subquery()
        )

        projects = Project.query.filter(
            (Project.created_by == current_user.id)
            | (Project.id.in_(db.session.query(member_project_ids.c.project_id)))
        ).all()

    return jsonify([project.to_dict() for project in projects])


@api_project_bp.route("/<int:project_id>", methods=["GET"])
@login_required
def get_project(project_id: int) -> Union[Response, Tuple[Response, int]]:
    """プロジェクト詳細を取得するAPIエンドポイント"""
    project = Project.query.get_or_404(project_id)

    if not (
        current_user.is_admin
        or project.created_by == current_user.id
        or project.is_member(current_user)
    ):
        return (
            jsonify({"error": "このプロジェクトにアクセスする権限がありません。"}),
            403,
        )

    return jsonify(project.to_dict())
