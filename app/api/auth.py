"""
認証API エンドポイント
"""

from flask import Blueprint, jsonify
from flask_login import current_user, login_required


def register_auth_routes(api_bp: Blueprint) -> None:
    """認証関連のAPIルートを登録"""

    @api_bp.route("/auth")
    @login_required
    def get_current_user():
        """現在ログイン中のユーザー情報を取得"""
        return jsonify(
            {
                "data": {
                    "id": current_user.id,
                    "username": current_user.username,
                    "display_name": current_user.display_name,
                    "email": current_user.email,
                    "role": current_user.role,
                }
            }
        )
