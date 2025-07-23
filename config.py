import os


class Config:
    """アプリケーションの基本設定"""

    # セキュリティキー（Flask アプリの暗号化用）
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-secret-key"

    # データベース設定
    SQLALCHEMY_DATABASE_URI = (
        os.environ.get("DATABASE_URL")
        or f"sqlite:///{os.path.join(os.path.dirname(__file__), 'instance', 'site.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ページ表示件数
    ITEMS_PER_PAGE = 20


class TestConfig(Config):
    """テスト用設定"""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
