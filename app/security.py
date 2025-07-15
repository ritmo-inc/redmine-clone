# security.py
from functools import wraps
from typing import Any, Callable, Optional, TypeVar, cast

import bleach
from flask import Flask, abort, current_app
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
            if hasattr(current_user, "is_admin") and current_user.is_admin:
                return f(*args, **kwargs)

            # 権限チェックロジック（シンプル版）
            if permission == "admin" and not getattr(current_user, "is_admin", False):
                abort(403)

            return f(*args, **kwargs)

        return cast(F, decorated_function)

    return decorator


class SecurityMiddleware:
    """セキュリティ設定を管理するミドルウェア"""

    def __init__(self, app: Optional[Flask] = None) -> None:
        self.csrf = CSRFProtect()
        if app is not None:
            self.init_app(app)

    def init_app(self, app: Flask) -> None:
        """アプリケーションに基本的なセキュリティ設定を適用します"""
        # CSRF保護を有効化
        self.csrf.init_app(app)


def sanitize_input(text: str) -> str:
    """
    HTMLタグを安全にサニタイズする

    Args:
        text (str): サニタイズする文字列

    Returns:
        str: サニタイズされた文字列
    """
    if not text:
        return ""

    allowed_tags = [
        "a",
        "abbr",
        "acronym",
        "b",
        "blockquote",
        "code",
        "em",
        "i",
        "li",
        "ol",
        "p",
        "pre",
        "strong",
        "ul",
        "br",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
    ]
    allowed_attrs = {"a": ["href", "title"], "abbr": ["title"], "acronym": ["title"]}

    # 行長制限に対応して引数を分割
    clean_text = bleach.clean(
        text, tags=allowed_tags, attributes=allowed_attrs, strip=True
    )
    return str(clean_text)


def validate_password_strength(password: str) -> None:
    """
    パスワードの強度を検証する。要件を満たさない場合は例外を発生させる。
    YAGNIの法則に従って簡素化。

    Args:
        password (str): 検証するパスワード

    Raises:
        ValidationError: パスワードが要件を満たさない場合
    """
    from app.core.exceptions import ValidationError

    if len(password) < 8:
        raise ValidationError("パスワードは8文字以上である必要があります。")

    # 基本的な文字種チェック
    has_letter = any(c.isalpha() for c in password)
    has_digit = any(c.isdigit() for c in password)

    if not has_letter or not has_digit:
        raise ValidationError("パスワードは英字と数字を含む必要があります。")

    # 弱いパスワードのチェック
    weak_passwords = ["password", "12345678", "password123", "admin", "user"]
    if password.lower() in weak_passwords:
        raise ValidationError("一般的すぎるパスワードは使用できません。")


def is_test_environment() -> bool:
    """テスト環境かどうかを判定する"""
    return current_app.config.get("TESTING", False)
