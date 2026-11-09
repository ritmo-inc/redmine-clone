import os
import re

from dotenv import load_dotenv
from flask import Flask, current_app
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from markupsafe import Markup, escape
from sqlalchemy.orm import DeclarativeBase

from app.core.error_handler import register_error_handlers
from app.logging_config import setup_logging


# db.Model は実行時に作られるクラスで、mypy が親クラスとして扱えない。
# DeclarativeBase を継承した Base を SQLAlchemy(model_class=Base) に渡し、モデルは Base を継承する
class Base(DeclarativeBase):
    pass


# データベースとログインマネージャーの初期化
db: SQLAlchemy = SQLAlchemy(model_class=Base)
login_manager: LoginManager = LoginManager()
login_manager.login_view = "user.login"
login_manager.login_message = "このページにアクセスするにはログインが必要です。"
login_manager.login_message_category = "warning"
# render_as_batch: SQLite は ALTER TABLE でできることが少ないので、列の変更を「作り直してコピー」の形で生成させる
migrate: Migrate = Migrate(render_as_batch=True)
csrf: CSRFProtect = CSRFProtect()


# PostgreSQL に使うドライバ（pyproject.toml の psycopg[binary]）
POSTGRES_DRIVER = "psycopg"
_URL_SCHEME = re.compile(r"[A-Za-z][A-Za-z0-9+.-]*")


def normalize_database_url(database_url: str, project_root: str) -> str:
    # sqlite:/// の相対パスは、起動した場所ではなくプロジェクト直下を起点にする
    if database_url in ("sqlite://", "sqlite:///:memory:"):
        return database_url
    if database_url.startswith("sqlite:///"):
        db_path = database_url[len("sqlite:///") :]
        if not os.path.isabs(db_path):
            db_path = os.path.join(project_root, db_path)
        return f"sqlite:///{db_path}"
    return _postgres_url(database_url)


def _postgres_url(database_url: str) -> str:
    # postgres:// は SQLAlchemy 1.4 で削除され、ドライバ名の無い postgresql:// は SQLAlchemy 2.0 では
    # 入れていない psycopg2 を選ぶ。どちらも postgresql+psycopg:// に書き換え、それ以外はエラーにする
    scheme, separator, rest = database_url.partition("://")
    if separator and scheme in ("postgres", "postgresql"):
        return f"postgresql+{POSTGRES_DRIVER}://{rest}"
    if separator and scheme == f"postgresql+{POSTGRES_DRIVER}":
        return database_url
    # "://" が無い URL では partition が URL 全体を scheme に返し、パスワードも含まれる。
    # スキームとして読める形（RFC 3986 の ALPHA *( ALPHA / DIGIT / "+" / "-" / "." )）の
    # ときだけ文面に入れる
    if separator and _URL_SCHEME.fullmatch(scheme):
        shown = f"スキーム {scheme!r} "
    else:
        shown = "値（スキームを読み取れない形）"
    raise ValueError(
        f"DATABASE_URL の{shown}には対応していません。"
        f"sqlite:/// か postgresql:// で始まる URL を設定してください。"
    )


def create_app(config_object=None, instance_path=None):
    # .envファイルを読み込む
    load_dotenv()

    app = Flask(__name__, instance_path=instance_path)

    # 基本設定（config.py の Config）。そのあと環境で決まる値を足す
    app.config.from_object("config.Config")
    # セキュリティ上重要: 本番環境では必ず環境変数で強力なキーを設定してください
    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY", "dev-key-change-in-production-warning"
    )
    # HTTPS のときだけ Cookie を送る（flask run --debug の http://127.0.0.1 では送れるよう外す）
    app.config["SESSION_COOKIE_SECURE"] = not app.debug

    # config_object（テストの設定など）が指定されていれば上書きする
    if isinstance(config_object, dict):
        app.config.update(config_object)
    elif config_object is not None:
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

    # 403・404・500 のエラーページ
    register_error_handlers(app)

    # モデルのインポート（マイグレーション実行のため）
    from app import models

    # ロギング設定
    if not app.debug and not app.testing:
        setup_logging(app)

    # nl2brフィルターの追加
    @app.template_filter("nl2br")
    def nl2br_filter(text):
        if not text:
            return ""
        # 先に escape してから <br> を足す。escape しないまま Markup にすると、
        # 入力に含まれる <script> がそのまま HTML として出てしまう
        lines = str(text).split("\n")
        return Markup("<br>").join(escape(line) for line in lines)

    # 時間フォーマット用フィルター
    @app.template_filter("format_time")
    def format_time_filter(minutes):
        if not minutes:
            return "0:00"
        minutes = int(
            minutes
        )  # time_spent は Float 列なので、表示の前に整数の分にそろえる
        hours = minutes // 60
        mins = minutes % 60
        return f"{hours}:{mins:02d}"

    from app.routes.comment import comment_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.main import main_bp
    from app.routes.project import project_bp
    from app.routes.report import report_bp
    from app.routes.search import search_bp
    from app.routes.task import task_bp
    from app.routes.user import user_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(comment_bp)
    app.register_blueprint(project_bp)
    app.register_blueprint(task_bp)
    app.register_blueprint(report_bp)
    app.register_blueprint(search_bp)

    # CLIコマンドの登録
    @app.cli.command()
    def seed() -> None:
        from app.seed import seed_test_data

        seed_test_data()
        app.logger.info("シードデータを作成しました")

    @app.cli.command("check-classes")
    def check_classes() -> None:
        """テンプレートの class / hx-* 属性の打ち間違いを一覧する。

        意味のあるクラス（tokens.css 3 節）と Bootstrap 5.3 の既知クラスに
        当てはまらない class 名、既知でない hx-* 属性を ファイル名:行 で出す。
        見た目が崩れる・HTMX が動かない原因の9割は名前の打ち間違い。
        """
        import re
        from pathlib import Path

        # tokens.css に定義した意味のあるクラス一覧（3 節）
        semantic = {
            "page",
            "page-header",
            "page-title",
            "page-subtitle",
            "page-actions",
            "section-title",
            "stat-card",
            "stat-icon",
            "icon-success",
            "icon-info",
            "icon-warning",
            "stat-label",
            "stat-value",
            "status-badge",
            "status-todo",
            "status-doing",
            "status-done",
            "empty-state",
            "empty-state-icon",
            "empty-state-title",
            "empty-state-body",
            "table-card",
            "detail-list",
            "comment",
            "comment-avatar",
            "comment-meta",
            "comment-author",
            "comment-body",
            "user-avatar",
            "avatar-admin",
            "auth-page",
            "auth-card",
            "auth-brand",
            "auth-links",
            "error-page",
            "error-code",
            "error-title",
            "error-body",
            "hero",
            "hero-title",
            "hero-body",
            "feature-grid",
            "feature-card",
            "search-hit",
            "rc-navbar",
            "rc-footer",
            "brand-mark",
        }
        # Bootstrap 5.3 で一般的なクラスの接頭辞（一覧化しきれないので先頭一致）
        bootstrap_prefixes = (
            "btn",
            "navbar",
            "nav-",
            "container",
            "row",
            "col",
            "card",
            "table",
            "form",
            "alert",
            "badge",
            "list-group",
            "progress",
            "modal",
            "dropdown",
            "d-",
            "p-",
            "m-",
            "mb-",
            "mt-",
            "ms-",
            "me-",
            "px-",
            "py-",
            "pt-",
            "pb-",
            "g-",
            "gap-",
            "w-",
            "h-",
            "fw-",
            "fs-",
            "text",
            "bg-",
            "border",
            "rounded",
            "shadow",
            "position",
            "top-",
            "bottom",
            "start",
            "end",
            "flex",
            "justify",
            "align",
            "float",
            "visually",
            "sticky",
            "fixed",
            "overflow",
            "z-",
            "ratio",
            "vr",
            "placeholder",
            "collapse",
            "fade",
            "show",
            "active",
            "disabled",
            "is-",
            "invalid",
            "valid",
            "small",
            "lead",
            "display",
            "mark",
            "initialism",
            "blockquote",
            "figure",
            "img-",
            "thumbnail",
            "caption",
            "spinner",
            "offcanvas",
            "accordion",
            "breadcrumb",
            "pagination",
            "page-",
            "toast",
            "tooltip",
            "popover",
            "carousel",
            "icon-",
            "link-",
            "stretched",
            "truncated",
            "user-select",
            "pe-",
            "ps-",
            "object-",
            "clearfix",
            "vstack",
            "hstack",
            "h1",
            "h2",
            "h3",
            "h4",
            "h5",
            "h6",
            "h-",
            "bi",
            "bi-",
        )
        known_hx = {
            "hx-get",
            "hx-post",
            "hx-put",
            "hx-delete",
            "hx-patch",
            "hx-target",
            "hx-swap",
            "hx-select",
            "hx-trigger",
            "hx-confirm",
            "hx-indicator",
            "hx-push-url",
            "hx-vals",
            "hx-headers",
            "hx-include",
            "hx-boost",
            "hx-disabled-elt",
        }

        # app.root_path はアプリケーションパッケージ（app/）の絶対パス
        tpl_root = Path(app.root_path) / "templates"
        problems = []
        attr_re = re.compile(r'class="([^"]*)"|(hx-[a-z-]+)=')
        jinja_re = re.compile(r"{[{%#].*?[#}%]}", re.DOTALL)
        for path in sorted(tpl_root.rglob("*.html")):
            for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                for m in attr_re.finditer(line):
                    if m.group(2):
                        if m.group(2) not in known_hx:
                            problems.append((path, i, m.group(2)))
                        continue
                    # Jinja タグ（{% if %} など）を除去してから単語を検査
                    raw = jinja_re.sub(" ", m.group(1))
                    for cls in raw.split():
                        if cls in semantic:
                            continue
                        known = any(
                            cls == b.rstrip("-") or cls.startswith(b)
                            for b in bootstrap_prefixes
                        )
                        if not known:
                            problems.append((path, i, cls))
        for path, line_no, name in problems:
            app.logger.warning(f"{path}:{line_no}: 不明な名前 {name}")
        if problems:
            raise SystemExit(f"check-classes: {len(problems)} 件の不明な名前があります")
        app.logger.info("check-classes: 問題ありません")

    return app


# ユーザーローダーの設定
@login_manager.user_loader
def load_user(user_id):
    from app.models.user import User

    try:
        return db.session.get(User, int(user_id))
    except (ValueError, TypeError) as e:
        # ユーザーIDが不正な形式の場合
        current_app.logger.warning(f"Invalid user_id format: {user_id}, error: {e}")
        return None
    except Exception as e:
        # その他のデータベースエラーなど（重複除去）
        current_app.logger.error(f"Error loading user {user_id}: {e}")
        return None
