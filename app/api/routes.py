"""API routes for the application."""

from typing import Any  # noqa: F401

from flask import Blueprint, Flask

from app.api.auth import api_auth_bp
from app.api.project import api_project_bp
from app.api.task import api_task_bp
from app.api.user import api_user_bp

api_bp = Blueprint("api", __name__, url_prefix="/api")


def register_api_routes(app: Flask) -> None:
    """Register API routes with the Flask application."""
    app.register_blueprint(api_bp)
    app.register_blueprint(api_task_bp)
    app.register_blueprint(api_user_bp)
    app.register_blueprint(api_project_bp)
    app.register_blueprint(api_auth_bp)
