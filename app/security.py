# security.py
from functools import wraps
from typing import Any, Callable, Optional, TypeVar, cast

import bleach
from flask import Flask, abort, request
from flask_login import current_user
from flask_wtf.csrf import CSRFProtect

# 型変数の定義
F = TypeVar("F", bound=Callable[..., Any])


def require_permission(permission: str) -> Callable[[F], F]:
    """権限チェックのデコレータ"""
    def decorator(f: F) -> F:
        @wraps(f)
        def decorated_function(*args: Any, **kwargs: Any) -> Any:
            if not current_user.is_authenticated:
                abort(401)
            
            # 管理者は全ての権限を持つ
            if current_user.is_admin:
                return f(*args, **kwargs)
            
            # 権限チェックロジック（簡略化）
            if permission == "admin" and not current_user.is_admin:
                abort(403)
                
            return f(*args, **kwargs)
        return cast(F, decorated_function)
    return decorator


class SecurityMiddleware:
    """セキュリティ設定を管理するミドルウェア"""
    
    def __init__(self, app: Optional[Flask] = None):
        self.app = app
        if app is not None:
            self.init_app(app)
    
    def init_app(self, app: Flask) -> None:
        """アプリケーションにセキュリティ設定を適用"""
        # CSRFプロテクション
        if not hasattr(app, 'csrf'):
            csrf = CSRFProtect()
            csrf.init_app(app)
            app.csrf = csrf
        
        # セキュリティヘッダーの設定
        @app.after_request
        def set_security_headers(response):
            """セキュリティヘッダーを設定"""
            response.headers['X-Content-Type-Options'] = 'nosniff'
            response.headers['X-Frame-Options'] = 'DENY'
            response.headers['X-XSS-Protection'] = '1; mode=block'
            
            # HTTPSでない場合はSTSヘッダーを設定しない
            if request.is_secure:
                response.headers['Strict-Transport-Security'] = (
                    'max-age=31536000; includeSubDomains'
                )
            
            return response


def sanitize_input(text: str) -> str:
    """
    入力テキストをサニタイズして安全にする
    
    Args:
        text: サニタイズするテキスト
        
    Returns:
        str: サニタイズされたテキスト
    """
    if not text:
        return ""
    
    # HTMLタグを除去し、危険な文字をエスケープ
    allowed_tags = ['b', 'i', 'u', 'em', 'strong', 'p', 'br']
    allowed_attributes: dict[str, list[str]] = {}
    
    cleaned = bleach.clean(
        text,
        tags=allowed_tags,
        attributes=allowed_attributes,
        strip=True
    )
    
    return cleaned.strip()


def validate_password_strength(password: str) -> None:
    """
    パスワード強度を検証する
    
    Args:
        password: 検証するパスワード
        
    Raises:
        ValueError: パスワードが要件を満たさない場合
    """
    if len(password) < 8:
        raise ValueError("パスワードは8文字以上である必要があります")
    
    if not any(c.isupper() for c in password):
        raise ValueError("パスワードには大文字を含める必要があります")
    
    if not any(c.islower() for c in password):
        raise ValueError("パスワードには小文字を含める必要があります")
    
    if not any(c.isdigit() for c in password):
        raise ValueError("パスワードには数字を含める必要があります")
