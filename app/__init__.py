import os
from datetime import timedelta
from typing import Any, Dict, Optional, Tuple, Union, cast

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, url_for
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from markupsafe import Markup
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.exceptions import HTTPException
from werkzeug.wrappers.response import Response

from app.core.error_handler import ErrorHandler, LogManager
from app.core.performance import performance_monitor_middleware
from app.logging_config import setup_logging
from app.security import SecurityMiddleware

# データベースとログインマネージャーの初期化
db: SQLAlchemy = SQLAlchemy()
login_manager: LoginManager = LoginManager()
login_manager.login_view = "user.login"  # Blueprint名の変更を反映
login_manager.login_message = "このページにアクセスするにはログインが必要です。"
login_manager.login_message_category = "warning"
migrate: Migrate = Migrate()
security: SecurityMiddleware = SecurityMiddleware()
csrf: CSRFProtect = CSRFProtect()


def create_app(config_object: Optional[Dict[str, Any]] = None) -> Flask:
    # .envファイルを読み込む
    load_dotenv()

    app = Flask(__name__)

    # 基本設定
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "default-development-key")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=1)
    app.config["SESSION_COOKIE_SECURE"] = not app.debug
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16MB
    app.config["ITEMS_PER_PAGE"] = 20

    # データベース設定
    if app.testing:
        app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
        app.config["WTF_CSRF_ENABLED"] = False
    else:
        # 絶対パスでインスタンスディレクトリを作成
        project_root = os.path.dirname(os.path.dirname(__file__))
        instance_path = os.path.join(project_root, "instance")
        os.makedirs(instance_path, exist_ok=True)

        # データベースファイルの絶対パス
        db_path = os.path.join(instance_path, "site.db")

        # 環境変数のDATABASE_URLがあればそれを使用、なければ絶対パスで設定
        database_url = os.environ.get("DATABASE_URL")
        if database_url and database_url.startswith("sqlite:///"):
            # 相対パスの場合は絶対パスに変換
            if not database_url.startswith("sqlite:////"):
                relative_path = database_url[10:]  # "sqlite:///"を除去
                if not os.path.isabs(relative_path):
                    db_path = os.path.join(project_root, relative_path)
                    database_url = f"sqlite:///{db_path}"
            app.config["SQLALCHEMY_DATABASE_URI"] = database_url
        else:
            app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"

    # config_objectが指定されている場合は設定を上書き
    if config_object:
        app.config.update(config_object)

    # 基本設定の初期化
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    security.init_app(app)
    csrf.init_app(app)

    # エラーハンドリングとログの設定
    error_handler = ErrorHandler()
    error_handler.init_app(app)
    LogManager.setup_logging(app)

    # パフォーマンス監視の有効化
    performance_monitor_middleware(app)

    # モデルのインポート（マイグレーション実行のため）
    from app.models import notification, project, task, task_comment, timelog, user

    # ロギング設定
    if not app.debug and not app.testing:
        setup_logging(app)

    # エラーハンドリング
    @app.errorhandler(404)
    def not_found_error(error: HTTPException) -> Tuple[str, int]:
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(error: HTTPException) -> Tuple[str, int]:
        db.session.rollback()
        return render_template("errors/500.html"), 500

    # nl2brフィルターの追加
    @app.template_filter("nl2br")
    def nl2br_filter(text: Optional[str]) -> Union[str, Markup]:
        if not text:
            return ""
        return Markup(text.replace("\n", "<br>"))

    # Blueprint登録
    from app.main.route import main_bp
    from app.routes.notification import notification_bp
    from app.routes.project import project_bp
    from app.routes.report import report_bp
    from app.routes.task import task_bp
    from app.routes.timelog import timelog_bp
    from app.routes.user import user_bp

    app.register_blueprint(user_bp)
    app.register_blueprint(project_bp)
    app.register_blueprint(task_bp)
    app.register_blueprint(timelog_bp)
    app.register_blueprint(report_bp)
    app.register_blueprint(notification_bp)
    app.register_blueprint(main_bp)

    # ルートルート
    @app.route("/")
    def root() -> Response:
        return redirect(url_for("main.home"))

    # CLIコマンドの登録
    @app.cli.command()
    def seed() -> None:
        """シードデータを作成する"""
        from app.seed import seed_test_data

        seed_test_data()
        print("シードデータを作成しました")

    return app


# ユーザーローダーの設定
@login_manager.user_loader  # type: ignore
def load_user(user_id: str) -> Optional[Any]:  # 型アノテーションを修正
    # ここでUserモデルを直接インポートして使用
    from app.models.user import User

    try:
        return User.query.get(int(user_id))
    except Exception:
        return None

    # ログイン情報を更新（ユーザーがログインしたとき）
    @login_manager.user_loader
    def load_user(user_id):
        from app.models.user import User

        user = User.query.get(int(user_id))
        if user:
            # ログイン時に情報を更新
            user.update_login_info()
            db.session.commit()
        return user
