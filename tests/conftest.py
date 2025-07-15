"""
テスト戦略とテストユーティリティ

このモジュールは、アプリケーション全体のテスト戦略と
テスト用のユーティリティ関数を提供します。
"""

from typing import Any, Dict, Generator

import pytest
from flask import Flask
from flask.testing import FlaskClient

from app import create_app, db
from app.models.project import Project
from app.models.task import Task, TaskStatus
from app.models.user import User


class TestConfig:
    """テスト用設定"""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    SECRET_KEY = "test-secret-key"
    SERVER_NAME = "localhost.localdomain"


class TestDataFactory:
    """テストデータ作成用ファクトリー"""

    @staticmethod
    def create_user(
        name: str = "testuser",
        email: str = "test@example.com",
        password: str = "password123",
        is_admin: bool = False,
    ) -> User:
        """テストユーザーを作成"""
        user = User(name=name, email=email, is_admin=is_admin, is_active=True)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user

    @staticmethod
    def create_admin_user() -> User:
        """管理者ユーザーを作成"""
        return TestDataFactory.create_user(
            name="admin", email="admin@example.com", is_admin=True
        )

    @staticmethod
    def create_project(
        title: str = "Test Project",
        description: str = "Test project description",
        created_by: int = None,
    ) -> Project:
        """テストプロジェクトを作成"""
        project = Project(
            title=title, description=description, status="active", created_by=created_by
        )
        db.session.add(project)
        db.session.commit()
        return project

    @staticmethod
    def create_task(
        title: str = "Test Task",
        description: str = "Test task description",
        project_id: int = None,
        user_id: int = None,
        created_by: int = None,
        status: TaskStatus = TaskStatus.TODO,
    ) -> Task:
        """テストタスクを作成"""
        task = Task(
            title=title,
            description=description,
            project_id=project_id,
            user_id=user_id,
            created_by=created_by,
            status=status,
        )
        db.session.add(task)
        db.session.commit()
        return task


class TestUtils:
    """テストユーティリティ"""

    @staticmethod
    def login_user(client: FlaskClient, email: str, password: str) -> bool:
        """ユーザーをログイン"""
        response = client.post(
            "/login", data={"email": email, "password": password}, follow_redirects=True
        )
        return response.status_code == 200

    @staticmethod
    def logout_user(client: FlaskClient) -> bool:
        """ユーザーをログアウト"""
        response = client.post("/logout", follow_redirects=True)
        return response.status_code == 200

    @staticmethod
    def assert_flash_message(response, message_type: str, message: str = None):
        """フラッシュメッセージの確認"""
        if message:
            assert message.encode() in response.data
        # メッセージタイプのチェックはテンプレートに依存するため簡略化


@pytest.fixture
def app() -> Generator[Flask, None, None]:
    """Flaskアプリケーションのテストフィクスチャ"""
    app = create_app(TestConfig.__dict__)

    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture
def client(app: Flask) -> FlaskClient:
    """テストクライアントのフィクスチャ"""
    return app.test_client()


@pytest.fixture
def runner(app: Flask):
    """CLIランナーのフィクスチャ"""
    return app.test_cli_runner()


@pytest.fixture
def test_user(app: Flask) -> User:
    """テストユーザーのフィクスチャ"""
    with app.app_context():
        return TestDataFactory.create_user()


@pytest.fixture
def admin_user(app: Flask) -> User:
    """管理者ユーザーのフィクスチャ"""
    with app.app_context():
        return TestDataFactory.create_admin_user()


@pytest.fixture
def test_project(app: Flask, test_user: User) -> Project:
    """テストプロジェクトのフィクスチャ"""
    with app.app_context():
        return TestDataFactory.create_project(created_by=test_user.id)


@pytest.fixture
def test_task(app: Flask, test_project: Project, test_user: User) -> Task:
    """テストタスクのフィクスチャ"""
    with app.app_context():
        return TestDataFactory.create_task(
            project_id=test_project.id, user_id=test_user.id, created_by=test_user.id
        )


class DatabaseTestMixin:
    """データベーステスト用のミックスイン"""

    def setup_method(self):
        """各テストメソッド実行前の処理"""
        db.create_all()

    def teardown_method(self):
        """各テストメソッド実行後の処理"""
        db.session.remove()
        db.drop_all()


class AuthTestMixin:
    """認証テスト用のミックスイン"""

    def login_as_user(self, client: FlaskClient, user: User):
        """指定ユーザーでログイン"""
        return TestUtils.login_user(client, user.email, "password123")

    def login_as_admin(self, client: FlaskClient):
        """管理者でログイン"""
        admin = TestDataFactory.create_admin_user()
        return TestUtils.login_user(client, admin.email, "password123")


# テスト用のアサーション関数
def assert_redirect_to(response, expected_url: str):
    """リダイレクト先の確認"""
    assert response.status_code in [301, 302]
    assert expected_url in response.headers.get("Location", "")


def assert_contains_text(response, text: str):
    """レスポンスに指定テキストが含まれることを確認"""
    assert text.encode() in response.data


def assert_json_response(response, expected_data: Dict[str, Any] = None):
    """JSONレスポンスの確認"""
    assert response.content_type == "application/json"
    if expected_data:
        json_data = response.get_json()
        for key, value in expected_data.items():
            assert json_data.get(key) == value


# パフォーマンステスト用のデコレータ
def performance_test(max_time: float = 1.0):
    """パフォーマンステストデコレータ"""

    def decorator(func):
        def wrapper(*args, **kwargs):
            import time

            start_time = time.time()
            result = func(*args, **kwargs)
            end_time = time.time()

            execution_time = end_time - start_time
            assert (
                execution_time < max_time
            ), f"Test took {execution_time:.2f}s, expected < {max_time}s"
            return result

        return wrapper

    return decorator


# セキュリティテスト用のヘルパー
class SecurityTestHelper:
    """セキュリティテスト用ヘルパー"""

    @staticmethod
    def test_csrf_protection(client: FlaskClient, url: str, data: Dict[str, Any]):
        """CSRF保護のテスト"""
        # CSRFトークンなしでのPOST
        response = client.post(url, data=data)
        assert response.status_code in [400, 403]  # CSRF保護により拒否される

    @staticmethod
    def test_authentication_required(client: FlaskClient, url: str):
        """認証が必要なページのテスト"""
        response = client.get(url)
        assert response.status_code in [
            302,
            401,
        ]  # ログインページへのリダイレクトまたは401

    @staticmethod
    def test_admin_required(client: FlaskClient, url: str, regular_user: User):
        """管理者権限が必要なページのテスト"""
        TestUtils.login_user(client, regular_user.email, "password123")
        response = client.get(url)
        assert response.status_code == 403  # アクセス拒否


# 統合テスト用のベースクラス
class IntegrationTestBase:
    """統合テスト用ベースクラス"""

    def setup_class(self):
        """クラス初期化時の処理"""
        self.app = create_app(TestConfig.__dict__)
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

    def teardown_class(self):
        """クラス終了時の処理"""
        db.drop_all()
        self.app_context.pop()

    def setup_method(self):
        """各テストメソッド前の処理"""
        # 各テスト前にデータをクリーンアップ
        for table in reversed(db.metadata.sorted_tables):
            db.session.execute(table.delete())
        db.session.commit()


# カスタムアサーション
def assert_valid_html(response):
    """HTMLレスポンスの基本的な妥当性確認"""
    assert response.content_type.startswith("text/html")
    assert b"<html" in response.data
    assert b"</html>" in response.data


def assert_form_errors(response, field_name: str):
    """フォームエラーの確認"""
    assert b"error" in response.data or b"invalid" in response.data
