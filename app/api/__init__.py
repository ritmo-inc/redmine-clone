"""API module for RESTful endpoints."""

from flask import Blueprint


def create_api_blueprint() -> Blueprint:
    """API用のBlueprintを作成して返す"""
    api_bp = Blueprint("api", __name__, url_prefix="/api")

    # 各APIルートを登録
    from app.api.routes import register_api_routes

    register_api_routes(api_bp)

    return api_bp
