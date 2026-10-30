import os
from datetime import timedelta
from typing import Any

from dotenv import load_dotenv
from flask import Flask, current_app, redirect, render_template, url_for
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from markupsafe import Markup
from werkzeug.wrappers.response import Response

from app.core.error_handler import ErrorHandler, LogManager
from app.logging_config import setup_logging

# データベースとログインマネージャーの初期化
db: SQLAlchemy = SQLAlchemy()
login_manager: LoginManager = LoginManager()
login_manager.login_view = "user.login"  # type: ignore
login_manager.login_message = "このページにアクセスするにはログインが必要です。"
login_manager.login_message_category = "warning"
# render_as_batch: SQLite は ALTER TABLE でできることが少ないので、列の変更を「作り直してコピー」の形で生成させる
migrate: Migrate = Migrate(render_as_batch=True)
csrf: CSRFProtect = CSRFProtect()


# PostgreSQL に使うドライバ（pyproject.toml の psycopg[binary]）
POSTGRES_DRIVER = "psycopg"


def normalize_database_url(database_url: str, project_root: str) -> str:
    """DATABASE_URL を SQLAlchemy が engine を作れる形にそろえる

    - postgres:// と postgresql:// は postgresql+psycopg:// に書き換える
      （postgres:// は SQLAlchemy 1.4 で削除され、ドライバ名の無い postgresql:// は
      SQLAlchemy 2.0 では入れていない psycopg2 を選ぶため）
    - sqlite:/// の相対パスは、プロジェクト直下を起点にした絶対パスにする
    - それ以外のスキームは、黙って SQLite に切り替えずにエラーにする
    """
    if database_url in ("sqlite://", "sqlite:///:memory:"):
        return database_url
    if database_url.startswith("sqlite:///"):
        db_path = database_url[len("sqlite:///") :]
        if not os.path.isabs(db_path):
            db_path = os.path.join(project_root, db_path)
        return f"sqlite:///{db_path}"

    scheme, separator, rest = database_url.partition("://")
    if separator and scheme in ("postgres", "postgresql"):
        return f"postgresql+{POSTGRES_DRIVER}://{rest}"
    if separator and scheme == f"postgresql+{POSTGRES_DRIVER}":
        return database_url
    raise ValueError(
        f"DATABASE_URL のスキーム {scheme!r} には対応していません。"
        f"sqlite:/// か postgresql:// で始まる URL を設定してください。"
    )


def create_app(config_object=None, instance_path=None):
    """
    Flaskアプリケーションを作成・設定する関数（アプリケーションファクトリパターン）

    【解説】
    - この関数は「アプリケーションファクトリパターン」を使用
    - テスト時と本番時で異なる設定を適用可能
    - データベース、認証、セキュリティ機能を初期化
    - Blueprint（機能ごとのモジュール）を登録

    Args:
        config_object: テスト用設定オブジェクト（任意）
        instance_path: instance フォルダの絶対パス（任意。省略するとプロジェクト直下の instance/）

    Returns:
        Flask: 設定済みのFlaskアプリケーション
    """
    # .envファイルを読み込む
    load_dotenv()

    app = Flask(__name__, instance_path=instance_path)

    # 基本設定
    # セキュリティ上重要: 本番環境では必ず環境変数で強力なキーを設定してください
    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY", "dev-key-change-in-production-warning"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=1)
    app.config["SESSION_COOKIE_SECURE"] = not app.debug
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16MB
    app.config["ITEMS_PER_PAGE"] = 20

    # config_objectが指定されている場合は設定を上書き
    if config_object:
        if isinstance(config_object, str):
            # 文字列の場合は設定クラス名として処理
            if config_object == "testing":
                from config import TestConfig

                app.config.from_object(TestConfig)
            else:
                app.config.from_object(config_object)
        elif isinstance(config_object, dict):
            app.config.update(config_object)
        else:
            app.config.from_object(config_object)

    # データベース設定（config_object に SQLALCHEMY_DATABASE_URI があればそれを、
    # 無ければ環境変数 DATABASE_URL を使う。どちらも無ければ instance/site.db）
    os.makedirs(app.instance_path, exist_ok=True)
    project_root = os.path.dirname(os.path.dirname(__file__))
    database_url = app.config.get("SQLALCHEMY_DATABASE_URI") or os.environ.get(
        "DATABASE_URL"
    )
    if database_url:
        app.config["SQLALCHEMY_DATABASE_URI"] = normalize_database_url(
            database_url, project_root
        )
    else:
        db_path = os.path.join(app.instance_path, "site.db")
        app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"

    # 基本設定の初期化
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    # エラーハンドリングとログの設定
    error_handler = ErrorHandler()
    error_handler.init_app(app)
    LogManager.setup_logging(app)

    # モデルのインポート（マイグレーション実行のため）
    try:
        from app.models import project, task, user

        # 将来実装予定のモデル（Day 12以降）
        # from app.models import notification, task_comment, timelog
    except ImportError as e:
        app.logger.warning(f"Model import warning: {e}")
        # 最低限必要なモデルのみインポート
        from app.models import project, task, user

    # ロギング設定
    if not app.debug and not app.testing:
        setup_logging(app)

    # エラーハンドリング
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    # nl2brフィルターの追加
    @app.template_filter("nl2br")
    def nl2br_filter(text):
        if not text:
            return ""
        return Markup(text.replace("\n", "<br>"))

    # 時間フォーマット用フィルター
    @app.template_filter("format_time")
    def format_time_filter(minutes):
        """分数を時間:分の形式にフォーマット"""
        if not minutes or minutes == 0:
            return "0:00"
        hours = minutes // 60
        mins = minutes % 60
        return f"{hours}:{mins:02d}"

    # 時間フォーマット用フィルター（時間単位）
    @app.template_filter("format_hours")
    def format_hours_filter(minutes):
        """分数を時間形式にフォーマット（例: 90分 → 1.5時間）"""
        if not minutes or minutes == 0:
            return "0時間"
        hours = minutes / 60
        if hours == int(hours):
            return f"{int(hours)}時間"
        else:
            return f"{hours:.1f}時間"

    # テンプレートでformat_timeを関数として使用できるようにグローバル登録
    @app.template_global("format_time")
    def format_time_global(minutes):
        """分数を時間:分の形式にフォーマット（グローバル関数）"""
        return format_time_filter(minutes)

    # テンプレートでformat_hoursを関数として使用できるようにグローバル登録
    @app.template_global("format_hours")
    def format_hours_global(minutes):
        """分数を時間形式にフォーマット（グローバル関数）"""
        return format_hours_filter(minutes)

    # Blueprint登録 - シンプル版（routesディレクトリ統一）
    # from app.routes.admin import admin_bp  # TODO: Day 13で実装予定
    from app.routes.comment import comment_bp  # Day 13: コメント機能
    from app.routes.dashboard import dashboard_bp
    from app.routes.main import main_bp

    # from app.routes.profile import profile_bp  # TODO: Day 14で実装予定
    from app.routes.project import project_bp
    from app.routes.report import report_bp  # Day 12: 統計機能
    from app.routes.search import search_bp
    from app.routes.task import task_bp
    from app.routes.user import user_bp

    # すべてのBlueprint登録
    app.register_blueprint(main_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(comment_bp)  # Day 13: コメント機能
    app.register_blueprint(project_bp)
    app.register_blueprint(task_bp)
    app.register_blueprint(report_bp)  # Day 12: 統計機能
    app.register_blueprint(search_bp)  # Day 11: 検索機能

    # ルートルート
    @app.route("/")
    def root() -> Response:
        return redirect(url_for("main.index"))

    # CLIコマンドの登録
    @app.cli.command()
    def seed() -> None:
        """シードデータを作成する"""
        from app.seed import seed_test_data

        seed_test_data()
        app.logger.info("シードデータを作成しました")

    return app


# ユーザーローダーの設定
@login_manager.user_loader  # type: ignore
def load_user(user_id):  # type: ignore[override]
    """ユーザーローダー - ログイン情報を更新"""
    from app.models.user import User

    try:
        user = db.session.get(User, int(user_id))
        if user:
            # ログイン時に情報を更新
            user.update_login_info()
            db.session.commit()
        return user
    except (ValueError, TypeError) as e:
        # ユーザーIDが不正な形式の場合
        current_app.logger.warning(f"Invalid user_id format: {user_id}, error: {e}")
        return None
    except Exception as e:
        # その他のデータベースエラーなど（重複除去）
        current_app.logger.error(f"Error loading user {user_id}: {e}")
        return None
