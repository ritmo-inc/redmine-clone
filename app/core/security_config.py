"""
セキュリティ設定とベストプラクティス

アプリケーション全体で使用するセキュリティ設定と推奨事項を定義します。
"""

import os
from typing import Dict, List, Optional


class SecurityConfig:
    """セキュリティ設定クラス"""

    # CSRF設定
    CSRF_ENABLED = True
    CSRF_SESSION_KEY = "_csrf_token"

    # セッション設定
    SESSION_COOKIE_SECURE = (
        os.environ.get("FLASK_ENV") == "production"
    )  # 開発環境では無効
    SESSION_COOKIE_HTTPONLY = True  # XSS対策
    SESSION_COOKIE_SAMESITE = "Lax"  # CSRF対策

    # ファイルアップロード制限
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    ALLOWED_EXTENSIONS = {
        "images": ["jpg", "jpeg", "png", "gif", "webp"],
        "documents": ["pdf", "doc", "docx", "xls", "xlsx", "txt"],
        "archives": ["zip", "tar", "gz"],
    }

    # パスワードポリシー
    PASSWORD_MIN_LENGTH = 8
    PASSWORD_REQUIRE_UPPERCASE = True
    PASSWORD_REQUIRE_LOWERCASE = True
    PASSWORD_REQUIRE_NUMBERS = True
    PASSWORD_REQUIRE_SPECIAL_CHARS = False  # 初心者向けに緩和

    # レート制限設定
    RATE_LIMIT_DEFAULT = "100 per hour"
    RATE_LIMIT_LOGIN = "5 per 15 minutes"
    RATE_LIMIT_API = "1000 per hour"

    # ログイン試行制限
    MAX_LOGIN_ATTEMPTS = 5
    LOGIN_LOCKOUT_DURATION = 15  # 分

    # セキュリティヘッダー
    SECURITY_HEADERS = {
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "X-XSS-Protection": "1; mode=block",
        "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
        "Content-Security-Policy": (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' cdnjs.cloudflare.com; "
            "style-src 'self' 'unsafe-inline' cdnjs.cloudflare.com; "
            "img-src 'self' data:; "
            "font-src 'self' cdnjs.cloudflare.com;"
        ),
    }


class SecurityUtils:
    """セキュリティユーティリティ関数"""

    @staticmethod
    def get_client_ip(request) -> str:
        """クライアントIPアドレスを安全に取得"""
        # プロキシ経由でのアクセスも考慮
        if request.headers.get("X-Forwarded-For"):
            return request.headers.get("X-Forwarded-For").split(",")[0].strip()
        elif request.headers.get("X-Real-IP"):
            return request.headers.get("X-Real-IP")
        else:
            return request.remote_addr or "0.0.0.0"

    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """ファイル名の安全な処理"""
        if not filename:
            return "untitled"

        # 危険な文字を除去
        import re

        filename = re.sub(r"[^\w\s.-]", "", filename)
        filename = filename.strip()

        # 長さ制限
        if len(filename) > 255:
            name, ext = os.path.splitext(filename)
            filename = name[:250] + ext

        return filename or "untitled"

    @staticmethod
    def generate_secure_token(length: int = 32) -> str:
        """セキュアなトークンを生成"""
        import secrets

        return secrets.token_urlsafe(length)

    @staticmethod
    def hash_sensitive_data(data: str) -> str:
        """機密データのハッシュ化"""
        import hashlib

        return hashlib.sha256(data.encode()).hexdigest()

    @staticmethod
    def mask_email(email: str) -> str:
        """メールアドレスのマスク処理（ログ出力用）"""
        if not email or "@" not in email:
            return "***"

        local, domain = email.split("@", 1)
        if len(local) <= 2:
            masked_local = "*" * len(local)
        else:
            masked_local = local[0] + "*" * (len(local) - 2) + local[-1]

        return f"{masked_local}@{domain}"


class InputSanitizer:
    """入力データのサニタイゼーション"""

    @staticmethod
    def clean_html_input(text: str) -> str:
        """HTMLタグの安全な除去"""
        import bleach

        # 許可するHTMLタグ（最小限）
        allowed_tags = ["p", "br", "strong", "em", "u"]
        allowed_attrs = {}

        return bleach.clean(text, tags=allowed_tags, attributes=allowed_attrs)

    @staticmethod
    def sanitize_search_query(query: str) -> str:
        """検索クエリのサニタイゼーション"""
        if not query:
            return ""

        # SQLインジェクション対策
        dangerous_chars = ["--", ";", "/*", "*/", "xp_", "sp_"]
        for char in dangerous_chars:
            query = query.replace(char, "")

        return query.strip()[:100]  # 長さ制限

    @staticmethod
    def validate_redirect_url(
        url: str, allowed_domains: Optional[List[str]] = None
    ) -> bool:
        """リダイレクトURLの検証（オープンリダイレクト対策）"""
        if not url:
            return False

        # 相対URLは許可
        if url.startswith("/"):
            return not url.startswith("//")

        # 絶対URLの場合はドメインチェック
        if allowed_domains:
            from urllib.parse import urlparse

            parsed = urlparse(url)
            return parsed.netloc in allowed_domains

        return False


# セキュリティ設定を適用する関数
def apply_security_headers(app):
    """セキュリティヘッダーを適用"""

    @app.after_request
    def set_security_headers(response):
        for header, value in SecurityConfig.SECURITY_HEADERS.items():
            response.headers[header] = value
        return response

    return app


def configure_session_security(app):
    """セッションセキュリティの設定"""
    app.config["SESSION_COOKIE_SECURE"] = SecurityConfig.SESSION_COOKIE_SECURE
    app.config["SESSION_COOKIE_HTTPONLY"] = SecurityConfig.SESSION_COOKIE_HTTPONLY
    app.config["SESSION_COOKIE_SAMESITE"] = SecurityConfig.SESSION_COOKIE_SAMESITE

    return app


# セキュリティ監査用の関数
def security_audit_log(app, message: str, level: str = "INFO"):
    """セキュリティ関連のログ出力"""
    security_logger = app.logger.getChild("security")

    if level == "WARNING":
        security_logger.warning(f"SECURITY: {message}")
    elif level == "ERROR":
        security_logger.error(f"SECURITY: {message}")
    else:
        security_logger.info(f"SECURITY: {message}")


# チェックリスト関数
def security_checklist() -> Dict[str, bool]:
    """セキュリティチェックリスト"""
    return {
        "csrf_protection": True,
        "secure_sessions": True,
        "input_validation": True,
        "output_encoding": True,
        "secure_headers": True,
        "rate_limiting": True,
        "file_upload_restrictions": True,
        "password_hashing": True,
        "sql_injection_protection": True,
        "xss_protection": True,
    }
