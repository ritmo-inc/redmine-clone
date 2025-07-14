"""Security related utilities"""

import hashlib
import re
import secrets
from datetime import datetime, timedelta
from functools import wraps
from typing import Any, Callable, Optional

import bleach
from flask import abort, current_app, flash, request, session
from flask_login import current_user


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
    ]
    allowed_attrs = {"a": ["href", "title"]}

    clean_text = bleach.clean(
        text, tags=allowed_tags, attributes=allowed_attrs, strip=True
    )
    return str(clean_text)


def validate_password_strength(password: str) -> None:
    """
    パスワードの強度を検証する。最低限の要件を満たさない場合は例外を発生させる。

    Args:
        password (str): 検証するパスワード

    Raises:
        ValidationError: パスワードが要件を満たさない場合
    """
    from app.core.exceptions import ValidationError

    if len(password) < 8:
        raise ValidationError("パスワードは8文字以上である必要があります。")

    # 最低限、英数字の組み合わせを要求
    if not (re.search(r"[A-Za-z]", password) and re.search(r"\d", password)):
        raise ValidationError("パスワードは英字と数字を組み合わせてください。")


def is_test_environment() -> bool:
    """テスト環境かどうかを判定する共通関数

    YAGNIの法則により、常にFalse（本番環境）として扱うように簡略化します。

    Returns:
        bool: 常にFalse
    """
    return False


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

        from app.models.project import Project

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

        from app.models.task import Task

        task = Task.query.get_or_404(task_id)

        if current_user.is_admin:
            return f(*args, **kwargs)

        from app.models.project import Project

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


class SecurityManager:
    """セキュリティ管理クラス"""

    @staticmethod
    def generate_token(length: int = 32) -> str:
        """セキュアなトークンを生成"""
        return secrets.token_urlsafe(length)

    @staticmethod
    def hash_data(data: str, salt: Optional[str] = None) -> str:
        """データをハッシュ化"""
        if salt is None:
            salt = secrets.token_hex(16)

        combined = f"{data}{salt}"
        hash_obj = hashlib.sha256(combined.encode())
        return f"{salt}:{hash_obj.hexdigest()}"

    @staticmethod
    def verify_hash(data: str, hashed_data: str) -> bool:
        """ハッシュを検証"""
        try:
            salt, hash_value = hashed_data.split(":", 1)
            return SecurityManager.hash_data(data, salt) == hashed_data
        except ValueError:
            return False

    @staticmethod
    def rate_limit_check(
        identifier: str, max_attempts: int = 5, window_minutes: int = 15
    ) -> bool:
        """レート制限チェック"""
        current_time = datetime.utcnow()
        session_key = f"rate_limit_{identifier}"

        # セッションから試行履歴を取得
        attempts = session.get(session_key, [])

        # 時間窓外の試行を除去
        cutoff_time = current_time - timedelta(minutes=window_minutes)
        attempts = [
            attempt
            for attempt in attempts
            if datetime.fromisoformat(attempt) > cutoff_time
        ]

        # 制限チェック
        if len(attempts) >= max_attempts:
            return False

        # 現在の試行を記録
        attempts.append(current_time.isoformat())
        session[session_key] = attempts

        return True


def rate_limit(max_attempts: int = 5, window_minutes: int = 15) -> Callable:
    """レート制限デコレータ"""

    def decorator(f: Callable) -> Callable:
        @wraps(f)
        def decorated_function(*args: Any, **kwargs: Any) -> Any:
            # IPアドレスベースのレート制限
            identifier = request.remote_addr or "unknown"

            if not SecurityManager.rate_limit_check(
                identifier, max_attempts, window_minutes
            ):
                flash(
                    f"試行回数が上限に達しました。{window_minutes}分後に再試行してください。",
                    "error",
                )
                abort(429)  # Too Many Requests

            return f(*args, **kwargs)

        return decorated_function

    return decorator


def validate_file_upload(
    file: Any, allowed_extensions: Optional[list[str]] = None, max_size_mb: int = 5
) -> tuple[bool, str]:
    """ファイルアップロードの検証"""
    if not file or not file.filename:
        return False, "ファイルが選択されていません"

    # 拡張子チェック
    if allowed_extensions:
        file_ext = (
            file.filename.rsplit(".", 1)[1].lower() if "." in file.filename else ""
        )
        if file_ext not in allowed_extensions:
            return False, (
                "許可されていないファイル形式です。"
                f"対応形式: {', '.join(allowed_extensions)}"
            )

    # ファイルサイズチェック
    file.seek(0, 2)  # ファイル末尾に移動
    file_size = file.tell()
    file.seek(0)  # ファイル先頭に戻す

    max_size_bytes = max_size_mb * 1024 * 1024
    if file_size > max_size_bytes:
        return False, f"ファイルサイズが大きすぎます。上限: {max_size_mb}MB"

    return True, "OK"


def check_password_strength(password: str) -> tuple[bool, list[str]]:
    """パスワード強度をチェック"""
    errors = []

    if len(password) < 8:
        errors.append("パスワードは8文字以上である必要があります")

    if not re.search(r"[A-Z]", password):
        errors.append("大文字を1つ以上含む必要があります")

    if not re.search(r"[a-z]", password):
        errors.append("小文字を1つ以上含む必要があります")

    if not re.search(r"\d", password):
        errors.append("数字を1つ以上含む必要があります")

    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        errors.append("特殊文字を1つ以上含む必要があります")

    # 一般的な弱いパスワードをチェック
    weak_passwords = [
        "password",
        "12345678",
        "qwerty",
        "abc123",
        "password123",
        "admin",
        "test",
        "user",
    ]

    if password.lower() in weak_passwords:
        errors.append("一般的すぎるパスワードです")

    return len(errors) == 0, errors


class AuditLogger:
    """監査ログ機能"""

    @staticmethod
    def log_user_action(
        action: str, details: Optional[str] = None, user_id: Optional[int] = None
    ) -> None:
        """ユーザーアクションをログに記録"""
        if user_id is None and current_user.is_authenticated:
            user_id = current_user.id

        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "action": action,
            "user_id": user_id,
            "ip_address": request.remote_addr,
            "user_agent": request.headers.get("User-Agent", ""),
            "details": details,
        }

        current_app.logger.info(f"AUDIT: {log_entry}")

    @staticmethod
    def log_security_event(
        event_type: str, details: str, severity: str = "WARNING"
    ) -> None:
        """セキュリティイベントをログに記録"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type,
            "severity": severity,
            "ip_address": request.remote_addr,
            "user_agent": request.headers.get("User-Agent", ""),
            "details": details,
        }

        if severity == "CRITICAL":
            current_app.logger.critical(f"SECURITY: {log_entry}")
        elif severity == "ERROR":
            current_app.logger.error(f"SECURITY: {log_entry}")
        else:
            current_app.logger.warning(f"SECURITY: {log_entry}")
