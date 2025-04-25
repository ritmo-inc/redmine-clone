import os
from datetime import timedelta
from typing import Any, Dict, Optional, Tuple, Union, cast

from flask import Flask, flash, redirect, render_template, url_for
from flask_caching import Cache
from flask_login import LoginManager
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

# データベースとログインマネージャーの初期化
db: SQLAlchemy = SQLAlchemy()
login_manager: LoginManager = LoginManager()
login_manager.login_view = "user.login"  # Set login view
login_manager.login_message = "このページにアクセスするにはログインが必要です。"
login_manager.login_message_category = "warning"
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
        base_dir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
        instance_dir = os.path.join(base_dir, "instance")
        
        if not os.path.exists(instance_dir):
            os.makedirs(instance_dir, exist_ok=True)
            os.chmod(instance_dir, 0o777)  # Full permissions
        
        db_path = os.path.join(instance_dir, "site.db")
        
        # Ensure the database file exists and has proper permissions
        if not os.path.exists(db_path):
            with open(db_path, 'w') as f:
                pass
            os.chmod(db_path, 0o666)  # rw-rw-rw-
        else:
            os.chmod(db_path, 0o666)  # rw-rw-rw-
        
        app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}?mode=rwc"
        app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
            "poolclass": NullPool,
            "connect_args": {
                "check_same_thread": False,
                "uri": True
            }
        }
        
        app.logger.info(f"Using database at: {db_path}")
        app.logger.info(f"Database file exists: {os.path.exists(db_path)}")
        
        if os.path.exists(db_path):
            try:
                os.chmod(db_path, 0o777)  # Ensure database file has full permissions
                app.logger.info(f"Database file permissions: {oct(os.stat(db_path).st_mode)[-3:]}")
                app.logger.info(f"Database directory permissions: {oct(os.stat(instance_dir).st_mode)[-3:]}")
            except Exception as e:
                app.logger.error(f"Error setting database permissions: {e}")
        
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
    login_manager.init_app(app)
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
    def index() -> Response:
        """ルートURLへのアクセスを処理"""
        from flask import redirect, url_for, session
        
        if 'user_id' in session:
            return redirect(url_for('main.home'))
        
        return redirect(url_for('user.login'))
        
    @app.route("/test")
    def test_route() -> str:
        """テスト用の単純なルート"""
        return "Test route works!"
        
    @app.route("/login", methods=["GET", "POST"])
    @app.route("/user/login", methods=["GET", "POST"])
    @app.route("/user/direct-login", methods=["GET", "POST"])
    def direct_login() -> str | Response:
        """直接ログイン処理（リダイレクトなし）"""
        from flask import request, flash, render_template, session, redirect, url_for
        from app.user.login_bypass import admin_login_bypass
        from app.user.service import UserService
        
        app.logger.info(f"Session before login: {session}")
        app.logger.info(f"Request method: {request.method}")
        
        if 'user_id' in session:
            app.logger.info(f"User already logged in: {session.get('user_name')}")
            return redirect(url_for('main.home'))
            
        if request.method == "POST":
            if app.config.get("TESTING") or app.config.get("DEBUG"):
                app.logger.warning("CSRF validation skipped in testing/debug mode")
            else:
                csrf_token = request.form.get("csrf_token")
                if not csrf_token:
                    app.logger.error("CSRF token missing in form submission")
                    flash("セキュリティトークンが不足しています。ページを再読み込みしてください。", "danger")
                    return render_template("user/login.html", title="Login")
            
            email = request.form.get("email", "")
            password = request.form.get("password", "")
            remember = bool(request.form.get("remember"))
            
            app.logger.info(f"Login attempt for email: {email}")
            
            user = admin_login_bypass(email, password, remember)
            
            if not user:
                user = UserService.authenticate(email, password)
                
            if user:
                session['user_id'] = user.id
                session['user_name'] = user.name
                session['user_email'] = user.email
                
                app.logger.info(f"Login successful for user: {user.id}")
                app.logger.info(f"Session after login: {session}")
                
                flash("ログインしました。", "success")
                return redirect(url_for('main.home'))
            else:
                app.logger.warning(f"Login failed for email: {email}")
                flash("ログインに失敗しました。メールアドレスまたはパスワードが正しくありません。", "danger")
        
        return render_template("user/login.html", title="Login")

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
