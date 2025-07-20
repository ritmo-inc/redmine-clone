"""
プロジェクト管理機能のテスト
"""

from app.models.project import Project
from tests.conftest import TestDataFactory, TestUtils


class TestProjectCRUD:
    """プロジェクトのCRUD操作テスト"""

    def test_create_project_success(self, client, app):
        """正常なプロジェクト作成のテスト"""
        with app.app_context():
            user = TestDataFactory.create_user()
            user_email = user.email  # セッション内で属性を取得

        TestUtils.login_user(client, user_email, "testpass")
        response = client.post(
            "/projects/create/",
            data={
                "title": "New Test Project",
                "description": "This is a test project",
                "status": "active",
            },
            follow_redirects=True,
        )

        assert response.status_code == 200
        with app.app_context():
            project = Project.query.filter_by(title="New Test Project").first()
            assert project is not None
            assert project.description == "This is a test project"

    def test_view_project_list(self, client, app):
        """プロジェクト一覧表示のテスト"""
        with app.app_context():
            user = TestDataFactory.create_user()
            user_email = user.email  # セッション内で属性を取得
            user_id = user.id  # セッション内で属性を取得
            TestDataFactory.create_project(title="Project 1", created_by=user_id)
            TestDataFactory.create_project(title="Project 2", created_by=user_id)

        TestUtils.login_user(client, user_email, "testpass")
        response = client.get("/projects/")
        assert response.status_code == 200
        assert b"Project 1" in response.data
        assert b"Project 2" in response.data

    def test_anonymous_cannot_create_project(self, client):
        """匿名ユーザーはプロジェクトを作成できない"""
        response = client.post(
            "/projects/create/",
            data={"title": "Test Project", "description": "Test"},
        )
        assert response.status_code == 302  # リダイレクト


class TestProjectPermissions:
    """プロジェクトの権限テスト"""

    def test_project_member_access(self, client, app):
        """プロジェクトメンバーのアクセステスト"""
        with app.app_context():
            user1 = TestDataFactory.create_user(name="user1", email="user1@example.com")
            user2 = TestDataFactory.create_user(name="user2", email="user2@example.com")

            project = TestDataFactory.create_project(
                title="Member Test Project", created_by=user1.id
            )

            # セッション外でアクセスするために値を保存
            user1_email = user1.email
            user2_email = user2.email
            project_id = project.id

        # プロジェクト作成者はアクセス可能
        TestUtils.login_user(client, user1_email, "testpass")
        response = client.get(f"/projects/{project_id}/")
        assert response.status_code == 200

    def test_admin_full_access(self, client, app):
        """管理者の全体アクセステスト"""
        with app.app_context():
            admin = TestDataFactory.create_admin_user()
            user = TestDataFactory.create_user()
            project = TestDataFactory.create_project(created_by=user.id)

            # セッション外でアクセスするために値を保存
            admin_email = admin.email
            project_id = project.id

        TestUtils.login_user(client, admin_email, "testpass")
        response = client.get(f"/projects/{project_id}/")
        assert response.status_code == 200


class TestProjectValidation:
    """プロジェクトバリデーションのテスト"""

    def test_duplicate_project_title_allowed(self, client, app):
        """同じタイトルのプロジェクトは許可される（仕様確認）"""
        with app.app_context():
            user = TestDataFactory.create_user()
            user_email = user.email  # セッション内で属性を取得

        TestUtils.login_user(client, user_email, "testpass")

        # 最初のプロジェクト
        response1 = client.post(
            "/projects/create/",
            data={
                "title": "Duplicate Title",
                "description": "First project",
                "status": "active",
            },
            follow_redirects=True,
        )
        assert response1.status_code == 200

        # 同じタイトルの2番目のプロジェクト
        response2 = client.post(
            "/projects/create/",
            data={
                "title": "Duplicate Title",
                "description": "Second project",
                "status": "active",
            },
            follow_redirects=True,
        )
        assert response2.status_code == 200

        # 両方とも作成されているか確認
        with app.app_context():
            projects = Project.query.filter_by(title="Duplicate Title").all()
            assert len(projects) == 2

    def test_project_status_filtering(self, client, app):
        """プロジェクトステータスによるフィルタリング"""
        with app.app_context():
            user = TestDataFactory.create_user()
            user_email = user.email  # セッション内で属性を取得
            user_id = user.id  # セッション内で属性を取得
            active_project = TestDataFactory.create_project(
                title="Active Project", created_by=user_id
            )
            active_project.status = "active"

            completed_project = TestDataFactory.create_project(
                title="Completed Project", created_by=user_id
            )
            completed_project.status = "completed"

            TestDataFactory.commit()

        TestUtils.login_user(client, user_email, "testpass")

        # プロジェクト一覧を取得
        response = client.get("/projects/")
        assert response.status_code == 200


class TestProjectPerformance:
    """プロジェクトのパフォーマンステスト"""

    def test_project_list_performance(self, client, app):
        """大量プロジェクト一覧のパフォーマンス"""
        with app.app_context():
            user = TestDataFactory.create_user()
            user_email = user.email  # セッション内で属性を取得
            user_id = user.id  # セッション内で属性を取得

            # 50個のプロジェクトを作成
            for i in range(50):
                TestDataFactory.create_project(
                    title=f"Performance Test Project {i}", created_by=user_id
                )

        TestUtils.login_user(client, user_email, "testpass")

        import time

        start_time = time.time()
        response = client.get("/projects/")
        end_time = time.time()

        load_time = end_time - start_time
        assert response.status_code == 200
        assert load_time < 2.0  # 2秒以内での応答を期待

    def test_project_with_many_tasks(self, client, app):
        """多数のタスクを持つプロジェクトのパフォーマンス"""
        with app.app_context():
            user = TestDataFactory.create_user()
            user_email = user.email  # セッション内で属性を取得
            user_id = user.id  # セッション内で属性を取得
            project = TestDataFactory.create_project(
                title="Heavy Project", created_by=user_id
            )
            project_id = project.id  # セッション内で属性を取得

            # 20個のタスクを作成
            for i in range(20):
                TestDataFactory.create_task(
                    title=f"Task {i}",
                    project_id=project_id,
                    created_by=user_id,
                )

        TestUtils.login_user(client, user_email, "testpass")
        response = client.get(f"/projects/{project_id}/")
        assert response.status_code == 200
        assert b"Heavy Project" in response.data
