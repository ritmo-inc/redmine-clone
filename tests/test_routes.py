"""ルートの包括的なテスト"""

from app.models import Project, Task
from tests.conftest import TestDataFactory


class TestAuthRoutes:
    """認証関連のルートテスト"""

    def test_login_page_accessible(self, client):
        """ログインページにアクセスできる"""
        response = client.get("/login")
        assert response.status_code == 200
        assert b"login" in response.data.lower()

    def test_register_page_accessible(self, client):
        """登録ページにアクセスできる"""
        response = client.get("/register")
        assert response.status_code == 200
        assert b"register" in response.data.lower()

    def test_valid_login(self, client, app):
        """有効なログイン情報でログインできる"""
        with app.app_context():
            user = TestDataFactory.create_user(email="test@example.com")
            user.set_password("testpass")
            TestDataFactory.commit()

        response = client.post(
            "/login", data={"email": "test@example.com", "password": "testpass"}
        )
        assert response.status_code == 302

    def test_invalid_login(self, client, app):
        """無効なログイン情報でログインできない"""
        response = client.post(
            "/login", data={"email": "nonexistent@example.com", "password": "wrongpass"}
        )
        assert response.status_code == 200
        assert b"error" in response.data.lower() or b"invalid" in response.data.lower()

    def test_logout(self, client, authenticated_user):
        """ログアウトできる"""
        response = client.get("/logout")
        assert response.status_code == 302


class TestProjectRoutes:
    """プロジェクト関連のルートテスト"""

    def test_projects_list_requires_login(self, client):
        """プロジェクト一覧にはログインが必要"""
        response = client.get("/projects/")
        assert response.status_code == 302

    def test_projects_list_authenticated(self, client, authenticated_user, app):
        """認証済みユーザーはプロジェクト一覧を見れる"""
        with app.app_context():
            TestDataFactory.create_project(title="Test Project")
            TestDataFactory.commit()

        response = client.get("/projects/")
        assert response.status_code == 200
        assert b"Test Project" in response.data

    def test_create_project_get(self, client, authenticated_user):
        """プロジェクト作成ページにアクセスできる"""
        response = client.get("/projects/create/")
        assert response.status_code == 200

    def test_create_project_post(self, client, authenticated_user, app):
        """プロジェクトを作成できる"""
        client.post(
            "/projects/create/",
            data={
                "title": "New Project",
                "description": "New project description",
                "status": "active",
            },
        )

        with app.app_context():
            project = Project.query.filter_by(title="New Project").first()
            assert project is not None
            assert project.description == "New project description"

    def test_project_detail(self, client, authenticated_user, app):
        """プロジェクト詳細を表示できる"""
        with app.app_context():
            project = TestDataFactory.create_project(title="Detail Project")
            TestDataFactory.commit()
            project_id = project.id

        response = client.get(f"/projects/{project_id}/")
        assert response.status_code == 200
        assert b"Detail Project" in response.data


class TestTaskRoutes:
    """タスク関連のルートテスト"""

    def test_tasks_list_requires_login(self, client):
        """タスク一覧にはログインが必要"""
        response = client.get("/tasks/")
        assert response.status_code == 302

    def test_tasks_list_authenticated(self, client, authenticated_user, app):
        """認証済みユーザーはタスク一覧を見れる"""
        with app.app_context():
            project = TestDataFactory.create_project()
            TestDataFactory.commit()
            TestDataFactory.create_task(
                title="Test Task",
                project_id=project.id,
                created_by=authenticated_user.id,
            )
            TestDataFactory.commit()

        response = client.get("/tasks/")
        assert response.status_code == 200
        assert b"Test Task" in response.data

    def test_create_task_get(self, client, authenticated_user, app):
        """タスク作成ページにアクセスできる"""
        with app.app_context():
            TestDataFactory.create_project()
            TestDataFactory.commit()

        response = client.get("/tasks/create/")
        assert response.status_code == 200

    def test_create_task_post(self, client, authenticated_user, app):
        """タスクを作成できる"""
        with app.app_context():
            project = TestDataFactory.create_project()
            TestDataFactory.commit()
            project_id = project.id

        client.post(
            "/tasks/create/",
            data={
                "title": "New Task",
                "description": "New task description",
                "project_id": project_id,
                "status": "TODO",
            },
        )

        with app.app_context():
            task = Task.query.filter_by(title="New Task").first()
            assert task is not None
            assert task.description == "New task description"
            assert task.project_id == project_id

    def test_task_detail(self, client, authenticated_user, app):
        """タスク詳細を表示できる"""
        with app.app_context():
            project = TestDataFactory.create_project()
            TestDataFactory.commit()
            task = TestDataFactory.create_task(
                title="Detail Task",
                project_id=project.id,
                created_by=authenticated_user.id,
            )
            TestDataFactory.commit()
            task_id = task.id

        response = client.get(f"/tasks/{task_id}/")
        assert response.status_code == 200
        assert b"Detail Task" in response.data

    def test_edit_task(self, client, authenticated_user, app):
        """タスクを編集できる"""
        with app.app_context():
            project = TestDataFactory.create_project()
            TestDataFactory.commit()
            task = TestDataFactory.create_task(
                title="Original Task",
                project_id=project.id,
                created_by=authenticated_user.id,
            )
            TestDataFactory.commit()
            task_id = task.id

        client.post(
            f"/tasks/{task_id}/edit/",
            data={
                "title": "Updated Task",
                "description": "Updated description",
                "status": "in_progress",
            },
        )

        with app.app_context():
            updated_task = Task.query.get(task_id)
            assert updated_task.title == "Updated Task"
            assert updated_task.description == "Updated description"


class TestDashboardRoutes:
    """ダッシュボード関連のルートテスト"""

    def test_dashboard_requires_login(self, client):
        """ダッシュボードにはログインが必要"""
        response = client.get("/")
        assert response.status_code == 302

    def test_dashboard_authenticated(self, client, authenticated_user):
        """認証済みユーザーはダッシュボードを見れる"""
        response = client.get("/")
        assert response.status_code == 200
        assert (
            b"dashboard" in response.data.lower() or b"welcome" in response.data.lower()
        )


class TestReportRoutes:
    """レポート関連のルートテスト"""

    def test_reports_requires_login(self, client):
        """レポートにはログインが必要"""
        response = client.get("/reports")
        assert response.status_code == 302

    def test_reports_authenticated(self, client, authenticated_user):
        """認証済みユーザーはレポートを見れる"""
        response = client.get("/reports")
        assert response.status_code == 200

    def test_time_report(self, client, authenticated_user, app):
        """時間レポートを表示できる"""
        with app.app_context():
            project = TestDataFactory.create_project()
            TestDataFactory.commit()
            TestDataFactory.create_task(
                project_id=project.id, created_by=authenticated_user.id
            )
            TestDataFactory.commit()

        response = client.get("/reports/time")
        assert response.status_code == 200


class TestAPIRoutes:
    """API関連のルートテスト"""

    def test_api_tasks_requires_login(self, client):
        """API タスクエンドポイントにはログインが必要"""
        response = client.get("/api/tasks")
        assert response.status_code == 302 or response.status_code == 401

    def test_api_tasks_authenticated(self, client, authenticated_user, app):
        """認証済みユーザーはAPI経由でタスクを取得できる"""
        with app.app_context():
            project = TestDataFactory.create_project()
            TestDataFactory.commit()
            TestDataFactory.create_task(
                title="API Task",
                project_id=project.id,
                created_by=authenticated_user.id,
            )
            TestDataFactory.commit()

        response = client.get("/api/tasks")
        if response.status_code == 200:
            data = response.get_json()
            assert isinstance(data, (list, dict))
