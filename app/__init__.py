import os
from datetime import timedelta
from typing import Any, Dict, Optional, Tuple, Union, cast

from flask import Flask, flash, redirect, render_template, url_for
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from markupsafe import Markup
from sqlalchemy.exc import SQLAlchemyError

# SQLAlchemy 2.0の新しい基本クラス
from sqlalchemy.orm import DeclarativeBase
from werkzeug.exceptions import HTTPException
from werkzeug.wrappers.response import Response

from app.logging_config import setup_logging
from app.security import SecurityMiddleware


class Base(DeclarativeBase):
    pass


# データベースとログインマネージャーの初期化
db: SQLAlchemy = SQLAlchemy(model_class=Base)
login_manager: LoginManager = LoginManager()
login_manager.login_view = "user.login"  # Blueprint名を正しく設定
login_manager.login_message = "このページにアクセスするにはログインが必要です。"
login_manager.login_message_category = "warning"
migrate: Migrate = Migrate()
security: SecurityMiddleware = SecurityMiddleware()
csrf: CSRFProtect = CSRFProtect()


def create_app(config_object: Optional[Dict[str, Any]] = None) -> Flask:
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
        db_path = "/tmp/redmine_clone_site.db"

        if not os.path.exists(db_path):
            try:
                open(db_path, "w").close()
                os.chmod(db_path, 0o666)
                print(f"Created database file at {db_path}")
            except Exception as e:
                print(f"Warning: Could not create database file: {e}")

        app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
        print(f"Database URL: {app.config['SQLALCHEMY_DATABASE_URI']}")

    # config_objectが指定されている場合は設定を上書き
    if config_object:
        app.config.update(config_object)

    # 基本設定の初期化
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    security.init_app(app)
    csrf.init_app(app)

    with app.app_context():
        db.create_all()
        app.logger.info("Database tables created")

    # ロギング設定
    setup_logging(app)

    # エラーハンドリング
    @app.errorhandler(404)
    def not_found_error(error: HTTPException) -> Tuple[str, int]:
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(error: HTTPException) -> Tuple[str, int]:
        db.session.rollback()
        app.logger.error(f"500 Error: {error}", exc_info=True)
        return render_template("errors/500.html"), 500

    # nl2brフィルターの追加
    @app.template_filter("nl2br")
    def nl2br_filter(text: Optional[str]) -> Union[str, Markup]:
        if not text:
            return ""
        return Markup(text.replace("\n", "<br>"))

    # Blueprint登録
    from app.api.time_tracking import api_bp
    from app.main.route import main
    from app.project.route import project_bp
    from app.report.route import bp as report_bp
    from app.task.route import task_bp
    from app.task.timer_route import register_timer_routes
    from app.timelog.route import timelog_bp
    from app.user.route import user_bp

    # タイマールートの登録（Blueprintを登録する前に行う必要がある）
    register_timer_routes(task_bp)

    app.register_blueprint(user_bp)
    app.register_blueprint(main)
    app.register_blueprint(task_bp, url_prefix="/task")
    app.register_blueprint(project_bp, url_prefix="/projects")
    app.register_blueprint(timelog_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(report_bp)

    # ルートルート
    @app.route("/")
    def root() -> Response:
        return redirect(url_for("main.home"))
        
    @app.route("/health")
    def health() -> Dict[str, str]:
        return {"status": "ok"}

    return app


# ユーザーローダーの設定
@login_manager.user_loader  # type: ignore
def load_user(user_id: str) -> Optional[Any]:  # 型アノテーションを修正
    # ここでUserモデルを直接インポートして使用
    from app.user.model import User

    try:
        return User.query.get(int(user_id))
    except Exception:
        return None
