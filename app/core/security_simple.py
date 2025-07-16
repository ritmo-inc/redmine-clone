"""初心者向け　セキュリティ機能 - 学習しやすいシンプル版"""

import re
import secrets
from functools import wraps

import bleach
from flask import Flask, abort, flash, redirect, url_for
from flask_login import current_user


class SecurityMiddleware:
    """セキュリティミドルウェア（初心者向けシンプル版）"""

    def __init__(self):
        self.app = None

    def init_app(self, app: Flask):
        """Flaskアプリケーションにセキュリティ設定を適用"""
        self.app = app

        # セキュリティヘッダーの設定
        @app.after_request
        def add_security_headers(response):
            response.headers["X-Content-Type-Options"] = "nosniff"
            response.headers["X-Frame-Options"] = "DENY"
            response.headers["X-XSS-Protection"] = "1; mode=block"
            return response


def performance_monitor_middleware(app: Flask):
    """パフォーマンス監視ミドルウェア（簡略版）"""

    @app.before_request
    def before_request():
        # 簡単なリクエスト監視（必要に応じて拡張）
        pass

    @app.after_request
    def after_request(response):
        # 簡単なレスポンス監視（必要に応じて拡張）
        return response


def login_required_simple(f):
    """
    ログイン必須デコレータ（初心者向けシンプル版）

    使い方:
    @login_required_simple
    def my_view():
        return "ログインユーザーのみアクセス可能"
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("ログインが必要です", "warning")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)

    return decorated_function


def admin_required_simple(f):
    """
    管理者権限必須デコレータ（初心者向けシンプル版）

    使い方:
    @admin_required_simple
    def admin_view():
        return "管理者のみアクセス可能"
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("ログインが必要です", "warning")
            return redirect(url_for("auth.login"))

        if not getattr(current_user, "is_admin", False):
            flash("管理者権限が必要です", "error")
            return abort(403)

        return f(*args, **kwargs)

    return decorated_function


def clean_html_simple(text):
    """
    HTMLタグを安全に削除する（初心者向けシンプル版）

    Args:
        text (str): 清潔にしたい文字列

    Returns:
        str: 安全な文字列

    例:
        clean_html_simple('<script>alert("危険")</script>こんにちは')
        # 結果: 'こんにちは'
    """
    if not text:
        return ""

    # 初心者向け：基本的なHTMLタグのみ許可
    allowed_tags = ["p", "br", "strong", "em", "ul", "ol", "li"]

    return bleach.clean(text, tags=allowed_tags, strip=True)


def validate_email_simple(email):
    """
    メールアドレスの基本チェック（初心者向けシンプル版）

    Args:
        email (str): チェックしたいメールアドレス

    Returns:
        bool: True = 正しい形式, False = 間違った形式

    例:
        validate_email_simple('test@example.com')  # True
        validate_email_simple('invalid-email')     # False
    """
    if not email:
        return False

    # 基本的なメールアドレスのパターン
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def generate_secure_token():
    """
    安全なランダムトークンを生成（初心者向けシンプル版）

    Returns:
        str: 32文字のランダム文字列

    使用例:
        reset_token = generate_secure_token()
        # 結果: 'a1b2c3d4e5f6...' (32文字)
    """
    return secrets.token_urlsafe(32)


def check_password_strength(password):
    """
    パスワードの強度をチェック（初心者向けシンプル版）

    Args:
        password (str): チェックしたいパスワード

    Returns:
        tuple: (bool: 強度OK?, list: エラーメッセージ)

    例:
        is_strong, errors = check_password_strength('abc123')
        # 結果: (False, ['8文字以上にしてください', '大文字を含めてください'])
    """
    errors = []

    if len(password) < 8:
        errors.append("8文字以上にしてください")

    if not re.search(r"[A-Z]", password):
        errors.append("大文字を含めてください")

    if not re.search(r"[a-z]", password):
        errors.append("小文字を含めてください")

    if not re.search(r"\d", password):
        errors.append("数字を含めてください")

    return len(errors) == 0, errors


def validate_file_upload(file):
    """
    ファイルアップロードの安全性チェック（初心者向けシンプル版）

    Args:
        file: Flaskのファイルオブジェクト

    Returns:
        tuple: (bool: 安全?, str: エラーメッセージ)

    例:
        is_safe, error = validate_file_upload(uploaded_file)
        if not is_safe:
            flash(error, 'error')
    """
    if not file or file.filename == "":
        return False, "ファイルが選択されていません"

    # 許可する拡張子（初心者向け：画像とドキュメントのみ）
    allowed_extensions = {
        ".jpg",
        ".jpeg",
        ".png",
        ".gif",
        ".pdf",
        ".txt",
        ".doc",
        ".docx",
    }

    # ファイル名から拡張子を取得
    file_ext = (
        "." + file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    )

    if file_ext not in allowed_extensions:
        return (
            False,
            f'許可されていないファイル形式です。許可形式: {", ".join(allowed_extensions)}',
        )

    # ファイルサイズチェック（5MB制限）
    file.seek(0, 2)  # ファイルの末尾に移動
    file_size = file.tell()
    file.seek(0)  # ファイルの先頭に戻す

    max_size = 5 * 1024 * 1024  # 5MB
    if file_size > max_size:
        return False, "ファイルサイズは5MB以下にしてください"

    return True, ""


# 学習用：セキュリティのベストプラクティス
SECURITY_TIPS = {
    "パスワード": [
        "8文字以上の長さにする",
        "大文字、小文字、数字を混ぜる",
        "辞書にある単語を避ける",
        "定期的に変更する",
    ],
    "ファイルアップロード": [
        "許可する拡張子を制限する",
        "ファイルサイズを制限する",
        "ファイル名をサニタイズする",
        "アップロード先を適切に設定する",
    ],
    "HTMLタグ": [
        "ユーザー入力をサニタイズする",
        "許可するタグを最小限にする",
        "XSS攻撃を防ぐ",
        "出力時にエスケープする",
    ],
}
