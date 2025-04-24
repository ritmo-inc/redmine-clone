import os
from datetime import timedelta
from typing import Any, Dict, Optional, Tuple, Union, cast

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    def load_dotenv():
        pass

from flask import Flask, flash, redirect, render_template, url_for
from flask_caching import Cache
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from markupsafe import Markup
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.exceptions import HTTPException
from werkzeug.wrappers.response import Response

from app.logging_config import setup_logging
from app.security import SecurityMiddleware

# load_dotenv() already called above

# データベースとログインマネージャーの初期化
db: SQLAlchemy = SQLAlchemy()
login_manager: LoginManager = LoginManager()
login_manager.login_view = "user.login"
login_manager.login_message = "このページにアクセスするにはログインが必要です。"
login_manager.login_message_category = "warning"
migrate: Migrate = Migrate()
security: SecurityMiddleware = SecurityMiddleware()
cache: Cache = Cache()
csrf: CSRFProtect = CSRFProtect()


def create_app(config_object: Optional[Dict[str, Any]] = None) -> Flask:
    app = Flask(__name__)

    # 基本設定
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")
    if not app.config["SECRET_KEY"]:
        if app.debug or app.testing:
            app.config["SECRET_KEY"] = "dev-key-please-change-in-production"
            app.logger.warning(
                "開発用の SECRET_KEY が使用されています。本番環境では必ず環境変数で設定してください。"
            )
        else:
            raise RuntimeError(
                "SECRET_KEY 環境変数が設定されていません。本番環境では必須です。"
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
    else:
        base_dir = os.path.dirname(os.path.dirname(__file__))
        db_path = os.path.join(base_dir, "instance", "site.db")
        app.config["SQLALCHEMY_DATABASE_URI"] = (
            os.environ.get("DATABASE_URL") or f"sqlite:///{db_path}"
        )

    # config_objectが指定されている場合は設定を上書き
    if config_object:
        app.config.update(config_object)

    # 基本設定の初期化
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    security.init_app(app)
    cache.init_app(app)
    csrf.init_app(app)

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
        return redirect(url_for("main.home"))

    # nl2brフィルターの追加
    @app.template_filter("nl2br")
    def nl2br_filter(text: Optional[str]) -> Union[str, Markup]:
        if not text:
            return ""
        return Markup(text.replace("\n", "<br>"))

    # Blueprint登録
    from app.main.route import main
    from app.project.route import project_bp
    from app.task.route import report_bp, task_bp
    from app.timelog.route import timelog
    from app.user.route import user

    app.register_blueprint(user)
    app.register_blueprint(main)
    app.register_blueprint(task_bp, url_prefix="/task")
    app.register_blueprint(report_bp)
    app.register_blueprint(project_bp, url_prefix="/projects")
    app.register_blueprint(timelog)

    # ルートルート
    @app.route("/")
    def root() -> Response:
        return redirect(url_for("main.home"))

    return app


# ユーザーローダーの設定
@login_manager.user_loader  # type: ignore
def load_user(user_id: str) -> Optional[Any]:
    # ここでUserモデルを直接インポートして使用
    from app.user.model import User

    try:
        return User.query.get(int(user_id))
    except Exception:
        return None
