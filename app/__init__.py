import os
from datetime import timedelta
from typing import Any, Dict, Optional, Tuple, Union, cast

from flask import Flask, flash, redirect, render_template, session, url_for
from flask_caching import Cache
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from markupsafe import Markup
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.pool import NullPool
from werkzeug.exceptions import HTTPException
from werkzeug.wrappers.response import Response

from app.logging_config import setup_logging
from app.security import SecurityMiddleware

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from sqlalchemy.orm.decl_api import DeclarativeMeta

db: SQLAlchemy = SQLAlchemy()
if TYPE_CHECKING:
    from typing import cast
    Model = cast(DeclarativeMeta, db.Model)
migrate: Migrate = Migrate()
security: SecurityMiddleware = SecurityMiddleware()
cache: Cache = Cache()
csrf: CSRFProtect = CSRFProtect()


def create_app(config_object: Optional[Dict[str, Any]] = None) -> Flask:
    app = Flask(__name__)

    # 基本設定
    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY", "render-deployment-fixed-key-for-production"
    )
    if app.config["SECRET_KEY"].startswith("render-deployment-fixed-key"):
        app.logger.warning(
            "デフォルトの SECRET_KEY が使用されています。セキュリティのために環境変数で設定することを推奨します。"
        )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=1)
    app.config["SESSION_COOKIE_SECURE"] = not app.debug
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16MB
    app.config["ITEMS_PER_PAGE"] = 20

    # キャッシュ設定
    app.config["CACHE_TYPE"] = "simple"
    app.config["CACHE_DEFAULT_TIMEOUT"] = 300

    # データベース設定
    if app.testing:
        app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
        app.config["WTF_CSRF_ENABLED"] = False
    elif os.environ.get("DATABASE_URL"):
        app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL")
    else:
        db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "simple.db")
        app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
        app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

        # Ensure the database file exists and has proper permissions
        if not os.path.exists(db_path):
            with open(db_path, "w"):
                pass
            os.chmod(db_path, 0o777)  # rwxrwxrwx
        else:
            os.chmod(db_path, 0o777)  # rwxrwxrwx

        app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
            "connect_args": {"check_same_thread": False},
        }

        app.logger.info(f"Using database at: {db_path}")
        app.logger.info(f"Database file exists: {os.path.exists(db_path)}")
        app.logger.info(
            f"Database file permissions: {oct(os.stat(db_path).st_mode)[-3:]}"
        )
        dir_permissions = oct(os.stat(os.path.dirname(db_path)).st_mode)[-3:]
        app.logger.info(f"Directory permissions: {dir_permissions}")

        try:
            import sqlite3

            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            app.logger.info("SQLite direct connection test successful")
            conn.close()
        except Exception as e:
            app.logger.error(f"SQLite direct connection test failed: {e}")
            app.logger.error(f"Error type: {type(e).__name__}")

    # config_objectが指定されている場合は設定を上書き
    if config_object:
        app.config.update(config_object)

    # 基本設定の初期化
    db.init_app(app)
    migrate.init_app(app, db)
    security.init_app(app)
    cache.init_app(app)
    csrf.init_app(app)

    from app.context_processors import inject_user

    app.context_processor(inject_user)

    # ロギング設定
    if not app.debug and not app.testing:
        if not os.path.exists("logs"):
            os.mkdir("logs")
        setup_logging(app)

    # エラーハンドリング
    @app.errorhandler(404)
    def not_found_error(error: HTTPException) -> Tuple[str, int]:
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(error: HTTPException) -> Tuple[str, int]:
        db.session.rollback()
        return render_template("errors/500.html"), 500

    @app.errorhandler(SQLAlchemyError)
    def handle_db_error(error: SQLAlchemyError) -> Response:
        db.session.rollback()
        flash("データベースエラーが発生しました。", "danger")
        return redirect(url_for("simple_main.simple_home"))

    # nl2brフィルターの追加
    @app.template_filter("nl2br")
    def nl2br_filter(text: Optional[str]) -> Union[str, Markup]:
        if not text:
            return ""
        return Markup(text.replace("\n", "<br>"))

    # Blueprint登録
    from app.main.route import main
    from app.main.simple_route import simple_main
    from app.project.route import project_bp
    from app.task.route import report_bp, task_bp
    from app.timelog.route import timelog
    from app.user.direct_login import direct_login_bp
    from app.user.route import user
    from app.user.simple_login import simple_login

    app.register_blueprint(user)
    app.register_blueprint(main)
    app.register_blueprint(simple_main)
    app.register_blueprint(task_bp, url_prefix="/task")
    app.register_blueprint(report_bp)
    app.register_blueprint(project_bp, url_prefix="/projects")
    app.register_blueprint(timelog)
    app.register_blueprint(simple_login)
    app.register_blueprint(direct_login_bp)

    # ルートルート
    @app.route("/")
    def index() -> Response:
        """ルートURLへのアクセスを処理"""
        if "user_id" in session:
            return redirect(url_for("simple_main.simple_home"))

        return redirect(url_for("direct_login.direct_login_simple"))

    @app.route("/test")
    def test_route() -> str:
        """テスト用の単純なルート"""
        return "Test route works!"

    return app


# ユーザーローダー関数は不要になりました - セッションベース認証に移行
# @login_manager.user_loader
# def load_user(user_id: str) -> Optional[Any]:
#     from app.user.model import User
#     try:
#         return User.query.get(int(user_id))
#     except Exception:
#         return None
