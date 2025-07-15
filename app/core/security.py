"""Security related utilities - 初心者向けシンプル版"""

import hashlib
import re
import secrets
from functools import wraps
from typing import Any, Callable, Optional

import bleach
from flask import Flask, abort
from flask_login import current_user
from flask_wtf.csrf import CSRFProtect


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
    return clean_text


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


def is_test_environment() -> bool:
    """テスト環境かどうかを判定"""
    import os

    return (
        os.environ.get("FLASK_ENV") == "testing"
        or os.environ.get("TESTING", "").lower() == "true"
    )


def validate_password_strength(password: str) -> bool:
    """
    パスワード強度を検証する（初心者向けシンプル版）

    Args:
        password (str): 検証するパスワード

    Returns:
        bool: パスワードが有効かどうか
    """
    if len(password) < 8:
        return False

    # 英数字が含まれているかをチェック
    has_letter = re.search(r"[a-zA-Z]", password) is not None
    has_number = re.search(r"\d", password) is not None

    return has_letter and has_number


def admin_required(f: Callable) -> Callable:
    """管理者権限が必要なルートのデコレータ"""

    @wraps(f)
    def decorated_function(*args: Any, **kwargs: Any) -> Any:
        if not current_user.is_authenticated:
            abort(401)
        if not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)

    return decorated_function


def project_access_required(f: Callable) -> Callable:
    """プロジェクトアクセス権限が必要なルートのデコレータ"""
    from app.models.project import Project

    @wraps(f)
    def decorated_function(*args: Any, **kwargs: Any) -> Any:
        if not current_user.is_authenticated:
            abort(401)

        # プロジェクトIDを取得
        project_id = kwargs.get("project_id") or kwargs.get("id")
        if not project_id:
            abort(400)

        project = Project.query.get_or_404(project_id)

        # アクセス権限をチェック
        if current_user.is_admin:
            return f(*args, **kwargs)

        if project.created_by == current_user.id:
            return f(*args, **kwargs)

        if project.is_member(current_user):
            return f(*args, **kwargs)

        abort(403)

    return decorated_function


def task_access_required(f: Callable) -> Callable:
    """タスクアクセス権限が必要なルートのデコレータ"""
    from app.models.project import Project
    from app.models.task import Task

    @wraps(f)
    def decorated_function(*args: Any, **kwargs: Any) -> Any:
        if not current_user.is_authenticated:
            abort(401)

        task_id = kwargs.get("task_id") or kwargs.get("id")
        if not task_id:
            abort(400)

        task = Task.query.get_or_404(task_id)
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
    """シンプルなセキュリティ管理クラス"""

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
    """パスワード強度をチェック（初心者向け簡易版）"""
    errors = []

    if len(password) < 8:
        errors.append("パスワードは8文字以上である必要があります")

    if not re.search(r"[A-Za-z]", password):
        errors.append("英字を1つ以上含む必要があります")

    if not re.search(r"\d", password):
        errors.append("数字を1つ以上含む必要があります")

    # 一般的な弱いパスワードをチェック
    weak_passwords = ["password", "123456", "password123", "admin", "user"]
    if password.lower() in weak_passwords:
        errors.append("一般的すぎるパスワードは使用できません")

    return len(errors) == 0, errors


class FileValidator:
    """ファイル検証クラス"""

    ALLOWED_EXTENSIONS = {
        "image": ["jpg", "jpeg", "png", "gif", "webp"],
        "document": ["pdf", "doc", "docx", "txt", "rtf"],
        "spreadsheet": ["xls", "xlsx", "csv"],
        "archive": ["zip", "rar", "7z"],
    }

    @staticmethod
    def is_allowed_file(filename: str, file_type: str = "image") -> bool:
        """ファイルが許可された形式かチェック"""
        if not filename or "." not in filename:
            return False

        ext = filename.rsplit(".", 1)[1].lower()
        allowed = FileValidator.ALLOWED_EXTENSIONS.get(file_type, [])
        return ext in allowed

    @staticmethod
    def get_file_size(file: Any) -> int:
        """ファイルサイズを取得（バイト単位）"""
        file.seek(0, 2)  # ファイル末尾に移動
        size = file.tell()
        file.seek(0)  # ファイル先頭に戻す
        return size

    @staticmethod
    def validate_image_file(file: Any, max_size_mb: int = 5) -> tuple[bool, str]:
        """画像ファイルの検証"""
        if not file or not file.filename:
            return False, "ファイルが選択されていません"

        # 拡張子チェック
        if not FileValidator.is_allowed_file(file.filename, "image"):
            return False, "画像ファイルのみアップロード可能です"

        # ファイルサイズチェック
        file_size = FileValidator.get_file_size(file)
        max_size_bytes = max_size_mb * 1024 * 1024

        if file_size > max_size_bytes:
            return False, f"ファイルサイズが大きすぎます。上限: {max_size_mb}MB"

        return True, "OK"
