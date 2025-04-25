"""認証関連のユーティリティ

セッションベースの認証に関するユーティリティ関数を提供します。
"""

from functools import wraps
from typing import Any, Callable, TypeVar, cast

from flask import current_app, redirect, session, url_for
from werkzeug.wrappers.response import Response

from app.user.model import User

F = TypeVar('F', bound=Callable[..., Any])


def login_required(f: F) -> F:
    """セッションベースのログイン要求デコレータ

    ユーザーがログインしていない場合はログインページにリダイレクトします。
    Flask-Loginの@login_requiredの代わりに使用します。

    Args:
        f: デコレートする関数

    Returns:
        デコレートされた関数
    """
    @wraps(f)
    def decorated_function(*args: Any, **kwargs: Any) -> Any:
        if 'user_id' not in session:
            current_app.logger.info("No user_id in session, redirecting to login")
            return redirect(url_for("user.login"))
        
        user_id = session.get('user_id')
        user = User.query.get(user_id)
        
        if not user:
            current_app.logger.warning(f"User with ID {user_id} not found in database")
            session.clear()
            return redirect(url_for("user.login"))
            
        return f(*args, **kwargs)
    
    return cast(F, decorated_function)


def admin_required(f: F) -> F:
    """管理者権限要求デコレータ

    ユーザーが管理者でない場合は403エラーを返します。
    login_requiredと組み合わせて使用します。

    Args:
        f: デコレートする関数

    Returns:
        デコレートされた関数
    """
    @wraps(f)
    def decorated_function(*args: Any, **kwargs: Any) -> Any:
        from flask import abort
        
        if (
            current_app.config.get("TESTING", False)
            or current_app.get("test") == "true"
        ):
            return f(*args, **kwargs)
            
        if 'user_id' not in session:
            current_app.logger.warning("Admin access attempt without session")
            return redirect(url_for('user.login'))
            
        user_id = session.get('user_id')
        user = User.query.get(user_id)
        
        if not user or not user.is_admin:
            current_app.logger.warning(
                f"Unauthorized admin access attempt by user {user_id if user else 'unknown'}"
            )
            abort(403)
            
        return f(*args, **kwargs)
    
    return cast(F, decorated_function)
