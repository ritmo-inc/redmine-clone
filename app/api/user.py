"""API endpoints for users."""

from typing import Tuple, Union

from flask import Blueprint, Response, jsonify
from flask_login import current_user, login_required

from app.user.model import User

api_user_bp = Blueprint("api_user", __name__, url_prefix="/api/users")


@api_user_bp.route("/", methods=["GET"])
@login_required
def get_users() -> Union[Response, Tuple[Response, int]]:
    """ユーザー一覧を取得するAPIエンドポイント"""
    if not current_user.is_admin:
        return jsonify({"error": "管理者権限が必要です。"}), 403

    users = User.query.all()
    return jsonify([user.to_dict() for user in users])


@api_user_bp.route("/<int:user_id>", methods=["GET"])
@login_required
def get_user(user_id: int) -> Union[Response, Tuple[Response, int]]:
    """ユーザー詳細を取得するAPIエンドポイント"""
    if not current_user.is_admin and current_user.id != user_id:
        return (
            jsonify({"error": "このユーザー情報にアクセスする権限がありません。"}),
            403,
        )

    user = User.query.get_or_404(user_id)
    return jsonify(user.to_dict())


@api_user_bp.route("/current", methods=["GET"])
@login_required
def get_current_user() -> Union[Response, Tuple[Response, int]]:
    """現在のログインユーザー情報を取得するAPIエンドポイント"""
    return jsonify(current_user.to_dict())
