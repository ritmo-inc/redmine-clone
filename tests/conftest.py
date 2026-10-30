"""テスト設定を提供します。"""

import time
from pathlib import Path
from typing import TYPE_CHECKING, Generator, Optional

import pytest
from flask import Flask
from flask.testing import FlaskClient

from app import create_app, db

# モデルは関数の中で import する。マーカーで Day を絞っても、先頭の import は収集のときに走るので、
# 後の Day に書くモデル（project・task）を先頭で読むと、その前の Day のテストが ImportError になる
if TYPE_CHECKING:
    from app.models.project import Project
    from app.models.task import Task, TaskStatus
    from app.models.user import User

# テスト用の設定は create_app() に渡す。Flask-SQLAlchemy 3.1 は init_app の時点で engine を作るので、
# create_app() の後で app.config を書き換えても engine の向き先は変わらない。
TEST_CONFIG = {
    "TESTING": True,
    "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
    "WTF_CSRF_ENABLED": False,
    "SECRET_KEY": "test-secret-key",
}


@pytest.fixture(scope="function")
def app(tmp_path: Path) -> Generator[Flask, None, None]:
    """テスト用のFlaskアプリケーションを作成"""
    # instance_path を tmp_path にして、作業ツリーの instance/ に触れない
    app = create_app(TEST_CONFIG, instance_path=str(tmp_path / "instance"))

    with app.app_context():
        # create_all / drop_all が memory DB 以外に走らないよう、実際の engine の向き先を先に確かめる
        assert str(db.engine.url) == "sqlite:///:memory:"
        db.create_all()
        yield app
        db.session.remove()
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
        from app.models.user import User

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
        name: str = "Test Project",
        description: str = "Test project description",
        created_by: Optional[int] = None,
    ) -> Project:
        """テストプロジェクトを作成"""
        from app.models.project import Project
        from app.models.user import User

        project = Project()
        project.name = name  # titleではなくnameが正しいフィールド名
        project.description = description
        project.status = "active"
        project.created_by = created_by
        db.session.add(project)

        # 作成者をプロジェクトメンバーに追加
        if created_by:
            creator = db.session.get(User, created_by)
            if creator:
                project.members.append(creator)

        db.session.commit()
        return project

    @staticmethod
    def create_task(
        title: str = "Test Task",
        description: str = "Test task description",
        project_id: int = 1,
        created_by: int = 1,
        status: Optional[TaskStatus] = None,
        priority: Optional[int] = None,
    ) -> Task:
        """テストタスクを作成"""
        from app.models.task import Task, TaskStatus

        task = Task()
        task.title = title
        task.description = description
        task.project_id = project_id
        task.created_by = created_by
        task.status = status or TaskStatus.TODO
        if priority is not None:
            task.priority = priority
        db.session.add(task)
        db.session.commit()
        return task

    @staticmethod
    def commit():
        """変更をコミット（既存コードとの互換性のため）"""
        db.session.commit()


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


class Scenario:
    """機能テスト用の登場人物とデータの id

    - admin: 管理者（プロジェクトのメンバーではない）
    - member: プロジェクトのメンバー。task の作成者で担当者
    - outsider: どのプロジェクトにも入っていない一般ユーザー
    """

    def __init__(self) -> None:
        admin = TestDataFactory.create_user(
            name="admin", email="admin@example.com", is_admin=True
        )
        member = TestDataFactory.create_user(name="member", email="member@example.com")
        outsider = TestDataFactory.create_user(
            name="outsider", email="outsider@example.com"
        )
        project = TestDataFactory.create_project(
            name="Alpha Project", description="first project", created_by=member.id
        )
        task = TestDataFactory.create_task(
            title="Write report",
            description="draft the weekly report",
            project_id=project.id,
            created_by=member.id,
        )
        task.assignee_id = member.id
        db.session.commit()
        self.admin_id = admin.id
        self.member_id = member.id
        self.outsider_id = outsider.id
        self.project_id = project.id
        self.task_id = task.id
        self.emails = {
            "admin": admin.email,
            "member": member.email,
            "outsider": outsider.email,
        }

    def login(self, client: FlaskClient, who: str) -> None:
        """who（admin / member / outsider）でログインする。1つのテストで1人だけにする

        conftest の app fixture は app context を開いたまま yield するので、
        Flask-Login が g に入れたユーザーは同じテストの後のリクエストにも残る。
        """
        response = client.post(
            "/login", data={"email": self.emails[who], "password": "testpass"}
        )
        assert response.status_code == 302


@pytest.fixture(scope="function")
def scenario(app: Flask) -> Scenario:
    """admin・member・outsider と、member のプロジェクトとタスクを作る"""
    return Scenario()
