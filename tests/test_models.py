"""
モデルのテスト
"""

from app.models.task import TaskPriority, TaskStatus
from app.models.user import User
from tests.conftest import TestDataFactory


class TestUserModel:
    """ユーザーモデルのテスト"""

    def test_user_creation(self, app):
        """ユーザー作成のテスト"""
        with app.app_context():
            user = TestDataFactory.create_user()
            assert user.id is not None
            assert user.name == "testuser"
            assert user.email == "test@example.com"
            assert user.check_password("password123")
            assert not user.check_password("wrongpassword")

    def test_user_password_hashing(self, app):
        """パスワードハッシュ化のテスト"""
        with app.app_context():
            user = User(name="testuser", email="test@example.com")
            user.set_password("password123")

            # パスワードがハッシュ化されていることを確認
            assert user.password_hash != "password123"
            assert user.check_password("password123")

    def test_user_admin_property(self, app):
        """管理者プロパティのテスト"""
        with app.app_context():
            admin_user = TestDataFactory.create_admin_user()
            regular_user = TestDataFactory.create_user()

            assert admin_user.is_admin
            assert not regular_user.is_admin


class TestProjectModel:
    """プロジェクトモデルのテスト"""

    def test_project_creation(self, app):
        """プロジェクト作成のテスト"""
        with app.app_context():
            user = TestDataFactory.create_user()
            factory = TestDataFactory()
            project = factory.create_project(created_by=user.id)

            assert project.id is not None
            assert project.title == "Test Project"
            assert project.created_by == user.id

    def test_project_tasks_relationship(self, app):
        """プロジェクトとタスクの関係のテスト"""
        with app.app_context():
            user = TestDataFactory.create_user()
            factory = TestDataFactory()
            project = factory.create_project(created_by=user.id)
            task = TestDataFactory.create_task(
                project_id=project.id, created_by=user.id
            )

            assert task in project.tasks
            assert task.project == project


class TestTaskModel:
    """タスクモデルのテスト"""

    def test_task_creation(self, app):
        """タスク作成のテスト"""
        with app.app_context():
            user = TestDataFactory.create_user()
            factory = TestDataFactory()
            project = factory.create_project(created_by=user.id)
            task = TestDataFactory.create_task(
                project_id=project.id, user_id=user.id, created_by=user.id
            )

            assert task.id is not None
            assert task.title == "Test Task"
            assert task.project_id == project.id
            assert task.user_id == user.id

    def test_task_status_enum(self, app):
        """タスクステータス列挙型のテスト"""
        with app.app_context():
            user = TestDataFactory.create_user()
            factory = TestDataFactory()
            project = factory.create_project(created_by=user.id)
            task = TestDataFactory.create_task(
                project_id=project.id, created_by=user.id, status=TaskStatus.IN_PROGRESS
            )

            assert task.status == TaskStatus.IN_PROGRESS
            assert task.status.label == "進行中"

    def test_task_priority_enum(self, app):
        """タスク優先度列挙型のテスト"""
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
            overdue_task.due_at = datetime.now() - timedelta(days=1)

            # 期限内タスク
            task_on_time = TestDataFactory.create_task(
                project_id=project.id, created_by=user.id, title="On Time Task"
            )
            task_on_time.due_at = datetime.now() + timedelta(days=1)

            assert overdue_task.is_overdue
            assert not task_on_time.is_overdue
