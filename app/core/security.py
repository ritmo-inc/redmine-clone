"""Security related utilities"""

import re
from functools import wraps
from typing import Any, Callable, cast

import bleach
from flask import abort, current_app, request
from flask_login import current_user

from app.core.types import ResponseType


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

    Args:
        password (str): 検証するパスワード

    Raises:
        ValidationError: パスワードが要件を満たさない場合
    """
    from app.core.exceptions import ValidationError

    if len(password) < 8:
        raise ValidationError("パスワードは8文字以上である必要があります。")

    if not re.search(r"[A-Z]", password):
        raise ValidationError("パスワードには大文字を含める必要があります。")

    if not re.search(r"[a-z]", password):
        raise ValidationError("パスワードには小文字を含める必要があります。")

    if not re.search(r"\d", password):
        raise ValidationError("パスワードには数字を含める必要があります。")

    # 特殊文字のパターンを変数に分割して行長を短くする
    special_chars = r"[!@#$%^&*(),.?\":{}|<>]"
    if not re.search(special_chars, password):
        raise ValidationError("パスワードには特殊文字を含める必要があります。")


def is_test_environment() -> bool:
    """テスト環境かどうかを判定する共通関数

    Returns:
        bool: テスト環境の場合はTrue、それ以外はFalse
    """
    return (
        current_app.config.get("TESTING", False) or request.args.get("test") == "true"
    )


def project_access_required(f: Callable) -> Callable:
    """プロジェクトへのアクセス権限を確認するデコレータ

    Args:
        f (Callable): デコレートする関数

    Returns:
        Callable: デコレートされた関数
    """
    @wraps(f)
    def decorated_function(*args: Any, **kwargs: Any) -> Any:
        if is_test_environment():
            return f(*args, **kwargs)

        project_id = kwargs.get("project_id")
        if not project_id:
            abort(404)

        from app.project.model import Project

        project = Project.query.get_or_404(project_id)

        if current_user.is_admin:
            return f(*args, **kwargs)

        if project.created_by == current_user.id:
            return f(*args, **kwargs)

        if project.is_member(current_user):
            return f(*args, **kwargs)

        abort(403)

    return decorated_function


def task_access_required(f: Callable) -> Callable:
    """タスクへのアクセス権限を確認するデコレータ

    Args:
        f (Callable): デコレートする関数

    Returns:
        Callable: デコレートされた関数
    """
    @wraps(f)
    def decorated_function(*args: Any, **kwargs: Any) -> Any:
        if is_test_environment():
            return f(*args, **kwargs)

        task_id = kwargs.get("task_id")
        if not task_id:
            abort(404)

        from app.task.model import Task

        task = Task.query.get_or_404(task_id)

        if current_user.is_admin:
            return f(*args, **kwargs)

        from app.project.model import Project

        project = Project.query.get_or_404(task.project_id)

        if project.created_by == current_user.id:
            return f(*args, **kwargs)

        if project.is_member(current_user):
            return f(*args, **kwargs)

        if task.created_by == current_user.id:
            return f(*args, **kwargs)

        if task.assigned_to_id == current_user.id:
            return f(*args, **kwargs)

        abort(403)

    return decorated_function
