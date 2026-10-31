"""DB の向き先（DATABASE_URL の正規化と instance/site.db の既定）のテスト

設定の文字列だけでなく、Flask-SQLAlchemy が実際に作った engine と、
SQLAlchemy がその URL から dialect とドライバを読み込めることまで確かめる。
どのテストも DB には接続しない。
"""

import logging
from pathlib import Path
from typing import Callable, Generator, Optional, Tuple

import pytest
import sqlalchemy as sa
from flask import Flask
from sqlalchemy.engine import make_url

from app import POSTGRES_DRIVER, create_app, db, normalize_database_url

NORMALIZED = f"postgresql+{POSTGRES_DRIVER}://u:p@localhost:5432/db"

MakeApp = Callable[..., Tuple[Flask, Path]]


@pytest.fixture
def prod_like(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Generator[MakeApp, None, None]:
    """TESTING ではない設定で create_app() を呼ぶ。.env と手元の DATABASE_URL は読ませない"""
    monkeypatch.setattr("app.load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    instance = tmp_path / "instance"
    logger_handlers: list[logging.Handler] = []

    def make(
        database_url: Optional[str] = None, debug: bool = False
    ) -> Tuple[Flask, Path]:
        if database_url is not None:
            monkeypatch.setenv("DATABASE_URL", database_url)
        config = {"SECRET_KEY": "test-secret-key", "DEBUG": debug}
        app = create_app(config, instance_path=str(instance))
        logger_handlers.extend(app.logger.handlers)
        return app, instance

    yield make

    # ファイルへのハンドラが足されていれば外して閉じる
    logger = logging.getLogger("app")
    for handler in logger_handlers:
        if isinstance(handler, logging.FileHandler):
            logger.removeHandler(handler)
            handler.close()


# instance/ を作るのは create_app だけ（debug の有無で変わらない）
@pytest.mark.day(12)
@pytest.mark.parametrize("debug", [False, True])
def test_default_sqlite_creates_instance_and_db_file(
    prod_like: MakeApp, debug: bool
) -> None:
    """DATABASE_URL が無ければ instance/site.db を使い、instance/ が無い状態から DB ファイルを作れる"""
    app, instance = prod_like(None, debug=debug)
    assert not app.testing
    assert app.debug is debug
    with app.app_context():
        url = db.engine.url
        assert url.get_backend_name() == "sqlite"
        assert url.database == str(instance / "site.db")
        db.create_all()
    assert (instance / "site.db").is_file()


@pytest.mark.day(12)
@pytest.mark.parametrize(
    "database_url",
    [
        "postgres://u:p@localhost:5432/db",
        "postgresql://u:p@localhost:5432/db",
        NORMALIZED,
    ],
)
def test_postgres_url_is_normalized_and_engine_builds(
    prod_like: MakeApp, database_url: str
) -> None:
    app, _ = prod_like(database_url)
    uri = app.config["SQLALCHEMY_DATABASE_URI"]
    assert uri == NORMALIZED
    assert not uri.startswith("sqlite")
    # dialect とドライバ（DBAPI）を読み込めること。ドライバが依存に無ければここで落ちる
    assert make_url(uri).get_dialect().driver == POSTGRES_DRIVER
    engine = sa.create_engine(uri)
    engine.dispose()
    # Flask-SQLAlchemy が実際に作った engine も同じ URL を向いていること
    with app.app_context():
        assert db.engine.url.render_as_string(hide_password=False) == NORMALIZED


@pytest.mark.day(12)
@pytest.mark.parametrize(
    "database_url",
    [
        "postgresql+psycopg2://u:p@localhost:5432/db",
        "mysql://u:p@localhost/db",
        "not-a-url",
    ],
)
def test_unsupported_url_fails_loudly(prod_like: MakeApp, database_url: str) -> None:
    """入れていないドライバや別の DB の URL は、黙って SQLite に切り替えずに起動時に止める"""
    with pytest.raises(ValueError, match="DATABASE_URL"):
        prod_like(database_url)


@pytest.mark.day(12)
@pytest.mark.parametrize(
    "database_url",
    [
        "mysql://user:secret@localhost/db",
        # "://" が無い形。scheme を切り出せず、URL 全体が文面に入りうる
        "postgres:/user:secret@localhost/db",
        "user:secret@localhost/db",
        "postgres//user:secret@localhost/db",
        # "://" の前にパスワードがある形
        "user:secret@localhost://db",
    ],
)
def test_unsupported_url_error_hides_password(database_url: str) -> None:
    with pytest.raises(ValueError, match="DATABASE_URL") as excinfo:
        normalize_database_url(database_url, "/project")
    assert "secret" not in str(excinfo.value)


@pytest.mark.day(12)
def test_sqlite_absolute_path_is_kept(prod_like: MakeApp, tmp_path: Path) -> None:
    db_file = tmp_path / "other.db"
    app, _ = prod_like(f"sqlite:///{db_file}")
    with app.app_context():
        assert db.engine.url.database == str(db_file)


@pytest.mark.day(12)
def test_sqlite_relative_path_starts_from_project_root() -> None:
    """.env.example の sqlite:///instance/site.db は、プロジェクト直下からの相対パスとして読む"""
    assert (
        normalize_database_url("sqlite:///instance/site.db", "/project")
        == "sqlite:////project/instance/site.db"
    )


@pytest.mark.day(12)
def test_sqlite_memory_is_kept() -> None:
    assert normalize_database_url("sqlite:///:memory:", "/project") == (
        "sqlite:///:memory:"
    )
