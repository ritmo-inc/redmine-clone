"""
ユーザーAPI エンドポイント
"""

from flask import Blueprint, jsonify
from flask_login import login_required

from app.models.user import User


def register_user_routes(api_bp: Blueprint) -> None:
    """ユーザー関連のAPIルートを登録"""

    @api_bp.route("/users")
    @login_required
    def get_users():
        """ユーザー一覧を取得"""
        users = User.query.order_by(User.id.desc()).all()
        return jsonify(
            {
                "data": [
                    {
                        "id": user.id,
                        "username": user.username,
                        "display_name": user.display_name,
                    }
                    for user in users
                ]
            }
        )
