"""
プロジェクトAPI エンドポイント
"""

from flask import Blueprint, jsonify
from flask_login import login_required

from app.models.project import Project


def register_project_routes(api_bp: Blueprint) -> None:
    """プロジェクト関連のAPIルートを登録"""

    @api_bp.route("/projects")
    @login_required
    def get_projects():
        """プロジェクト一覧を取得"""
        projects = Project.query.order_by(Project.id.desc()).all()
        return jsonify(
            {
                "data": [
                    {"id": project.id, "title": project.title} for project in projects
                ]
            }
        )
