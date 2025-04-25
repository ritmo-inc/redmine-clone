"""ログインバイパスモジュール

データベース接続の問題を回避するための一時的なログインバイパス機能を提供します。
"""

from datetime import datetime
from typing import Optional

from flask import current_app, session

from app.user.model import User


def admin_login_bypass(email: str, password: str, remember: bool = False) -> Optional[User]:
    """管理者ログインバイパス

    データベース接続の問題を回避するための一時的な管理者ログインバイパス。
    admin@example.com / admin123 の組み合わせのみ有効。

    Args:
        email: メールアドレス
        password: パスワード
        remember: ログインを記憶するかどうか

    Returns:
        ログイン成功時はユーザーオブジェクト、失敗時はNone
    """
    if email != "admin@example.com" or password != "admin123":
        current_app.logger.warning(f"Admin bypass login failed for email: {email}")
        return None

    current_app.logger.info("Using admin login bypass")
    
    admin_user = User(
        id=1,
        name="admin",
        email="admin@example.com",
        password="dummy_hash_not_used",  # 実際には使用されない
        is_admin=True,
        is_active=True,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    
    session['user_id'] = admin_user.id
    session['user_name'] = admin_user.name
    session['user_email'] = admin_user.email
    session.permanent = remember
    
    return admin_user
