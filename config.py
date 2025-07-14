import os
from datetime import timedelta


class Config:
    """アプリケーションの設定クラス"""

    # 基本設定
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-key-please-change-in-production"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    PERMANENT_SESSION_LIFETIME = timedelta(days=1)
    SESSION_COOKIE_SECURE = False  # 開発環境ではFalse
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    ITEMS_PER_PAGE = 20

    # キャッシュ設定
    CACHE_TYPE = "simple"
    CACHE_DEFAULT_TIMEOUT = 300

    # データベース設定
    SQLALCHEMY_DATABASE_URI = (
        os.environ.get("DATABASE_URL")
        or f"sqlite:///{os.path.join(os.path.dirname(__file__), 'instance', 'site.db')}"
    )

    # ファイルアップロード設定
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB


class TestConfig(Config):
    """テスト用の設定クラス"""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    SERVER_NAME = "localhost.localdomain"
