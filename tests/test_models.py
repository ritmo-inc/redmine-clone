"""
モデルのテスト
"""

import pytest

from tests.conftest import TestDataFactory


class TestUserModel:
    """ユーザーモデルのテスト"""

    @pytest.mark.day(10)
    def test_user_creation(self, app):
        """ユーザー作成のテスト"""
        with app.app_context():
            user = TestDataFactory.create_user()
            assert user.id is not None
            assert user.name.startswith(
                "testuser"
            )  # 動的な名前なのでプレフィックスをチェック
            assert user.email.endswith(
                "@example.com"
            )  # 動的なメールなのでドメインをチェック
            assert user.check_password("testpass")
            assert not user.check_password("wrongpassword")

    @pytest.mark.day(10)
    def test_user_password_hashing(self, app):
        """パスワードハッシュ化のテスト"""
        with app.app_context():
            # TestDataFactoryを使用してユーザー作成
            user = TestDataFactory.create_user(
                name="testuser_hash", email="hash@example.com"
            )
            user.set_password("testpass")

            # パスワードがハッシュ化されていることを確認
            assert user.password_hash != "testpass"
            assert user.check_password("testpass")

    @pytest.mark.day(10)
    def test_user_admin_property(self, app):
        """管理者プロパティのテスト"""
        with app.app_context():
            admin_user = TestDataFactory.create_admin_user()
            regular_user = TestDataFactory.create_user()

            assert admin_user.is_admin
            assert not regular_user.is_admin


class TestProjectModel:
    """プロジェクトモデルのテスト"""

    @pytest.mark.day(15)
    def test_project_creation(self, app):
        """プロジェクト作成のテスト"""
        with app.app_context():
            user = TestDataFactory.create_user()
            factory = TestDataFactory()
            project = factory.create_project(created_by=user.id)

            assert project.id is not None
            assert project.name == "Test Project"
            assert project.created_by == user.id

    @pytest.mark.day(16)
    def test_project_tasks_relationship(self, app):
        """プロジェクトとタスクの関係のテスト"""
        with app.app_context():
            user = TestDataFactory.create_user()
            factory = TestDataFactory()
            project = factory.create_project(created_by=user.id)
            task = TestDataFactory.create_task(
                project_id=project.id, created_by=user.id
            )

            # リレーションシップの確認
            assert task.project_id == project.id
            assert task.project == project


class TestTaskModel:
    """タスクモデルのテスト"""

    @pytest.mark.day(16)
    def test_task_creation(self, app):
        """タスク作成のテスト"""
        with app.app_context():
            user = TestDataFactory.create_user()
            factory = TestDataFactory()
            project = factory.create_project(created_by=user.id)
            task = TestDataFactory.create_task(
                project_id=project.id, created_by=user.id
            )

            assert task.id is not None
            assert task.title == "Test Task"
            assert task.project_id == project.id
            assert task.creator.id == user.id
            assert not hasattr(task, "user_id")

    @pytest.mark.day(16)
    def test_task_status_enum(self, app):
        """タスクステータス列挙型のテスト"""
        from app.models.task import TaskStatus

        with app.app_context():
            user = TestDataFactory.create_user()
            factory = TestDataFactory()
            project = factory.create_project(created_by=user.id)
            task = TestDataFactory.create_task(
                project_id=project.id, created_by=user.id, status=TaskStatus.IN_PROGRESS
            )

            assert task.status == TaskStatus.IN_PROGRESS
            assert task.status.label == "進行中"

    @pytest.mark.day(16)
    def test_task_priority_enum(self, app):
        """タスク優先度列挙型のテスト"""
        from app.models.task import TaskPriority

        with app.app_context():
            user = TestDataFactory.create_user()
            factory = TestDataFactory()
            project = factory.create_project(created_by=user.id)
            task = TestDataFactory.create_task(
                project_id=project.id,
                created_by=user.id,
                priority=TaskPriority.HIGH.value,
            )

            assert task.priority == TaskPriority.HIGH.value
            assert TaskPriority(task.priority).label == "高"

    @pytest.mark.day(16)
    def test_task_is_overdue_property(self, app):
        """タスクの期限超過プロパティのテスト"""
        from datetime import datetime, timedelta

        with app.app_context():
            user = TestDataFactory.create_user()
            factory = TestDataFactory()
            project = factory.create_project(created_by=user.id)

            # 期限超過タスク
            overdue_task = TestDataFactory.create_task(
                project_id=project.id, created_by=user.id
            )
            overdue_task.due_date = datetime.now() - timedelta(days=1)

            # 期限内タスク
            task_on_time = TestDataFactory.create_task(
                project_id=project.id, created_by=user.id
            )
            task_on_time.due_date = datetime.now() + timedelta(days=1)

            assert overdue_task.is_overdue
            assert not task_on_time.is_overdue


@pytest.mark.day(16)
def test_user_and_task_tables_do_not_reference_each_other(app):
    # user.run_task_id と task.user_id を消したので、user と task の外部キーは
    # task → user の向きだけになる（輪が無いので use_alter が要らない）（S3）
    from app import db

    user_table = db.metadata.tables["user"]
    task_table = db.metadata.tables["task"]
    assert "run_task_id" not in user_table.c
    assert "user_id" not in task_table.c
    assert all(fk.column.table is not task_table for fk in user_table.foreign_keys)
    assert all(not fk.use_alter for fk in task_table.foreign_keys)
