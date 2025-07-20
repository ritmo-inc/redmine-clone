"""テスト設定とユーティリティ関数を提供します。"""

import os
import sys
from typing import Generator, Optional

import pytest
from flask import Flask
from flask.testing import FlaskClient

# プロジェクトルートをパスに追加
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import time

import pytest
from flask import Flask
from flask.testing import FlaskClient

from app import create_app, db
from app.models.project import Project
from app.models.task import Task, TaskPriority, TaskStatus
from app.models.user import User
from config import Config


@pytest.fixture(scope="function")
def app() -> Generator[Flask, None, None]:
    """テスト用のFlaskアプリケーションを作成"""
    app = create_app()
    app.config.update(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "WTF_CSRF_ENABLED": False,
        }
    )

    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture(scope="function")
def client(app: Flask) -> FlaskClient:
    """テスト用のFlaskクライアントを作成"""
    return app.test_client()


@pytest.fixture(scope="function")
def authenticated_user(app: Flask, client: FlaskClient) -> User:
    """認証済みのテストユーザーを作成してログイン"""
    with app.app_context():
        user = TestDataFactory.create_user(
            name=f"authenticated_{int(time.time() * 1000000)}",
            email="authenticated@test.com",
        )
        # セッションから分離する前に必要な属性にアクセス
        _ = user.email, user.id, user.name
        db.session.expunge(user)  # セッションから分離

    # ログイン処理
    client.post("/login", data={"email": user.email, "password": "testpass"})
    return user


@pytest.fixture(scope="function")
def test_user(app: Flask) -> User:
    """テスト用のユーザーを作成"""
    with app.app_context():
        user = TestDataFactory.create_user()
        # セッションから分離する前に必要な属性にアクセス
        _ = user.email, user.id, user.name
        db.session.expunge(user)  # セッションから分離
        return user


@pytest.fixture(scope="function")
def admin_user(app: Flask) -> User:
    """管理者ユーザーを作成"""
    with app.app_context():
        user = TestDataFactory.create_admin_user()
        # セッションから分離する前に必要な属性にアクセス
        _ = user.email, user.id, user.name
        db.session.expunge(user)  # セッションから分離
        return user


@pytest.fixture(scope="function")
def test_data(app: Flask):
    """テストデータファクトリを提供"""
    with app.app_context():
        return TestDataFactory


class TestDataFactory:
    """テストデータ作成の統一ファクトリクラス

    このクラスは全てのテストで使用するテストデータ生成を統一管理します。
    重複するファクトリクラスの代わりに、この一つのクラスを使用してください。
    """

    @staticmethod
    def create_user(
        name: Optional[str] = None,
        email: str = "test@example.com",
        password: str = "testpass",  # テストで統一されているパスワード
        is_admin: bool = False,
    ) -> User:
        """テストユーザーを作成"""
        # 一意のユーザー名を生成
        if name is None:
            name = f"testuser_{int(time.time() * 1000000)}"
        user = User()
        user.name = name
        user.email = email
        user.is_admin = is_admin
        user.is_active = True
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user

    @staticmethod
    def create_admin_user() -> User:
        """管理者ユーザーを作成"""
        return TestDataFactory.create_user(
            name=f"admin_{int(time.time() * 1000000)}",
            email="admin@example.com",
            is_admin=True,
        )

    @staticmethod
    def create_project(
        title: str = "Test Project",
        description: str = "Test project description",
        created_by: Optional[int] = None,
    ) -> Project:
        """テストプロジェクトを作成"""
        from app.models.user import User

        project = Project()
        project.title = title
        project.description = description
        project.status = "active"
        project.created_by = created_by
        db.session.add(project)

        # 作成者をプロジェクトメンバーに追加（重複チェック付き）
        if created_by:
            creator = User.query.get(created_by)
            if creator and creator not in project.members:
                project.members.append(creator)

        db.session.commit()
        return project

    @staticmethod
    def create_task(
        title: str = "Test Task",
        description: str = "Test task description",
        project_id: int = 1,
        user_id: Optional[int] = None,
        created_by: int = 1,
        status: TaskStatus = TaskStatus.TODO,
        priority: Optional[int] = None,
    ) -> Task:
        """テストタスクを作成"""
        task = Task()
        task.title = title
        task.description = description
        task.project_id = project_id
        task.user_id = user_id
        task.created_by = created_by
        task.status = status
        if priority is not None:
            task.priority = priority
        db.session.add(task)
        db.session.commit()
        return task

    @staticmethod
    def commit():
        """変更をコミット（既存コードとの互換性のため）"""
        db.session.commit()


@pytest.fixture(autouse=True)
def clean_database(app):
    """各テスト後にデータベースをクリーンアップ"""
    yield
    with app.app_context():
        # テーブルの順序を考慮してデータのみ削除（テーブル自体は削除しない）
        try:
            db.session.query(Task).delete()
            db.session.query(Project).delete()
            db.session.query(User).delete()
            db.session.commit()
        except Exception:
            db.session.rollback()


# テストヘルパー関数（グローバル関数として統一）
class TestUtils:
    """テストユーティリティ関数の統一クラス"""

    @staticmethod
    def login_user(
        client: FlaskClient,
        email: str = "test@example.com",
        password: str = "testpass",  # デフォルトパスワードを統一
    ):
        """ユーザーをログインさせる"""
        response = client.post("/login", data={"email": email, "password": password})
        return response

    @staticmethod
    def logout_user(client: FlaskClient):
        """ユーザーをログアウトさせる"""
        return client.get("/logout")


def assert_contains_text(response, text: str):
    """レスポンスに指定されたテキストが含まれているかチェック"""
    assert text.encode() in response.data


def assert_redirect_to(response, url: str):
    """指定されたURLへのリダイレクトかチェック"""
    assert response.status_code in [302, 301]
    assert url in response.headers.get("Location", "")
