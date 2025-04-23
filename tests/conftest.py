# filepath: /Users/kosuke.isogai/redmine-clone/tests/conftest.py
import os
import tempfile
from typing import Generator

import pytest
from flask import Flask
from flask.testing import FlaskClient, FlaskCliRunner

from app import create_app, db
from app.seed import seed_test_data


@pytest.fixture
def app() -> Generator[Flask, None, None]:
    """Create and configure a new app instance for each test."""
    # Create a temporary file to isolate the database for each test
    db_fd, db_path = tempfile.mkstemp()

    # 明示的にCSRF保護を無効化するため、アプリケーション設定を調整
    test_config = {
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{db_path}",
        "WTF_CSRF_ENABLED": False,
        "WTF_CSRF_CHECK_DEFAULT": False,
        "WTF_CSRF_METHODS": [],
        "LOGIN_DISABLED": False,  # ログイン機能を有効にする
    }

    app = create_app(test_config)

    # Create the database and load test data
    with app.app_context():
        # 各テストの前にデータベースを完全にリセット
        db.session.remove()
        db.drop_all()
        db.create_all()

        # テストデータをロード（一度だけ）
        try:
            seed_test_data()
        except Exception as e:
            print(f"テストデータ作成中にエラーが発生しました: {e}")

    yield app

    # Close and remove the temporary database
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def client(app: Flask) -> FlaskClient:
    """A test client for the app."""
    app.config["WTF_CSRF_ENABLED"] = False
    app.config["WTF_CSRF_CHECK_DEFAULT"] = False
    return app.test_client()


@pytest.fixture
def runner(app: Flask) -> FlaskCliRunner:
    """A test runner for the app's Click commands."""
    return app.test_cli_runner()


@pytest.fixture
def auth_client(client: FlaskClient) -> FlaskClient:
    """A test client with authenticated user."""
    with client.session_transaction() as session:
        session["_csrf_token"] = "dummy_csrf_token"

    # ログインを正しく実行
    response = client.post(
        "/login",
        data={"email": "user1@example.com", "password": "password"},
        follow_redirects=True,
    )
    assert response.status_code == 200  # リダイレクト後のステータスコードをチェック

    return client


@pytest.fixture
def admin_client(client: FlaskClient) -> FlaskClient:
    """A test client with authenticated admin user."""
    with client.session_transaction() as session:
        session["_csrf_token"] = "dummy_csrf_token"

    # 管理者としてログインを正しく実行
    response = client.post(
        "/login",
        data={"email": "admin@example.com", "password": "password"},
        follow_redirects=True,
    )
    assert response.status_code == 200  # リダイレクト後のステータスコードをチェック

    return client
