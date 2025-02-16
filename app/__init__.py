import os
from datetime import timedelta

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, url_for
from flask_caching import Cache
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_talisman import Talisman
from sqlalchemy.exc import SQLAlchemyError

from app.logging_config import setup_logging
from app.security import SecurityMiddleware
from config import Config, DevelopmentConfig

load_dotenv()

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "user.login"
login_manager.login_message = "このページにアクセスするにはログインが必要です。"
login_manager.login_message_category = "warning"
migrate = Migrate()
limiter = Limiter(key_func=get_remote_address)
security = SecurityMiddleware()
cache = Cache()


def create_app(config_class=DevelopmentConfig):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # 基本設定の初期化
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    limiter.init_app(app)
    security.init_app(app)

    # キャッシュ設定
    cache_config = {
        "CACHE_TYPE": app.config.get("CACHE_TYPE", "SimpleCache"),
        "CACHE_DEFAULT_TIMEOUT": app.config.get("CACHE_DEFAULT_TIMEOUT", 300),
    }
    cache.init_app(app, config=cache_config)

    # ロギング設定
    setup_logging(app)

    # エラーハンドリング
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    @app.errorhandler(SQLAlchemyError)
    def handle_db_error(error):
        db.session.rollback()
        flash("データベースエラーが発生しました。", "danger")
        return redirect(url_for("main.home"))

    # Blueprint登録
    from app.main.route import main
    from app.project.route import project_bp
    from app.task.route import report_bp, task_bp
    from app.user.route import user

    app.register_blueprint(user)
    app.register_blueprint(main)
    app.register_blueprint(task_bp)
    app.register_blueprint(report_bp)
    app.register_blueprint(project_bp, url_prefix="/projects")

    # グローバルなレート制限の設定
    @app.route("/")
    @limiter.limit("1000/day;100/hour;10/minute")
    def root():
        return redirect(url_for("main.home"))

    return app


from app.user.model import User


@login_manager.user_loader
def load_user(user_id):
    try:
        return User.query.get(int(user_id))
    except:
        return None
