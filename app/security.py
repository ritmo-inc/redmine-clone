# security.py
from functools import wraps

from flask import abort, current_app
from flask_login import current_user
from flask_wtf.csrf import CSRFProtect


def require_permission(permission):
    """権限チェックのデコレータ"""

    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.has_permission(permission):
                abort(403)
            return f(*args, **kwargs)

        return decorated_function

    return decorator


class SecurityMiddleware:
    """セキュリティ設定を管理するミドルウェア"""

    def __init__(self, app=None):
        self.csrf = CSRFProtect()
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        self.csrf.init_app(app)

        @app.after_request
        def add_security_headers(response):
            """セキュリティヘッダーを追加"""
            # 本番環境でのみ厳格なセキュリティ設定を適用
            if not app.config.get(
                "DEBUG", False
            ):  # DEBUGがFalseの場合は本番環境とみなす
                response.headers["Strict-Transport-Security"] = (
                    "max-age=31536000; includeSubDomains"
                )
                response.headers["Content-Security-Policy"] = (
                    "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; style-src 'self' 'unsafe-inline';"
                )

            # 共通のセキュリティヘッダー
            response.headers["X-Content-Type-Options"] = "nosniff"
            response.headers["X-Frame-Options"] = "SAMEORIGIN"
            response.headers["X-XSS-Protection"] = "1; mode=block"
            response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
            response.headers["Permissions-Policy"] = (
                "geolocation=(), microphone=(), camera=()"
            )

            return response
