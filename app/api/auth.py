"""API endpoints for authentication."""

from typing import Tuple, Union

from flask import Blueprint, Response, jsonify
from flask_login import current_user, login_required

api_auth_bp = Blueprint("api_auth", __name__, url_prefix="/api/auth")


@api_auth_bp.route("/", methods=["GET"])
@login_required
def index() -> Union[Response, Tuple[Response, int]]:
    """現在のログインユーザー情報を取得するAPIエンドポイント"""
    return jsonify(current_user.to_dict())
