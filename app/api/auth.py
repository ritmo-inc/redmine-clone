"""API endpoints for authentication."""

from flask import Blueprint, jsonify
from flask_login import current_user, login_required

api_auth_bp = Blueprint("api_auth", __name__, url_prefix="/api/auth")


@api_auth_bp.route("/", methods=["GET"])
@login_required
def index() -> tuple:
    """現在のログインユーザー情報を取得するAPIエンドポイント"""
    return jsonify(current_user.to_dict())
