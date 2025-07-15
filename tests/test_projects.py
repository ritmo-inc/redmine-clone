"""
プロジェクト管理機能のテスト
"""

from app.models.project import Project
from tests.conftest import (
    AuthTestMixin,
    TestDataFactory,
    TestUtils,
    assert_contains_text,
    assert_redirect_to,
    performance_test,
)


class TestProjectCRUD(AuthTestMixin):
    """プロジェクトのCRUD操作テスト"""

    def test_create_project(self, client, test_user):
        """プロジェクト作成のテスト"""
        self.login_as_user(client, test_user)

        response = client.post(
            "/projects/create",
            data={
                "title": "New Test Project",
                "description": "This is a test project",
                "status": "active",
            },
            follow_redirects=True,
        )

        assert response.status_code == 200
        project = Project.query.filter_by(title="New Test Project").first()
        assert project is not None
        assert project.description == "This is a test project"
        assert project.created_by == test_user.id

    def test_view_project(self, client, test_user, test_project):
        """プロジェクト表示のテスト"""
        self.login_as_user(client, test_user)

        response = client.get(f"/projects/{test_project.id}")
        assert response.status_code == 200
        assert_contains_text(response, test_project.title)
        assert_contains_text(response, test_project.description)

    def test_edit_project(self, client, test_user, test_project):
        """プロジェクト編集のテスト"""
        self.login_as_user(client, test_user)

        response = client.post(
            f"/projects/{test_project.id}/edit",
            data={
                "title": "Updated Project Title",
                "description": "Updated description",
                "status": "active",
            },
            follow_redirects=True,
        )

        assert response.status_code == 200
        updated_project = Project.query.get(test_project.id)
        assert updated_project.title == "Updated Project Title"
        assert updated_project.description == "Updated description"

    def test_delete_project(self, client, test_user, test_project):
        """プロジェクト削除のテスト"""
        self.login_as_user(client, test_user)
        project_id = test_project.id

        response = client.post(f"/projects/{project_id}/delete", follow_redirects=True)

        assert response.status_code == 200
        deleted_project = Project.query.get(project_id)
        assert deleted_project is None

    def test_project_list(self, client, test_user, app):
        """プロジェクト一覧表示のテスト"""
        with app.app_context():
            # 複数のプロジェクトを作成
            project1 = TestDataFactory.create_project(
                title="Project 1", created_by=test_user.id
            )
            project2 = TestDataFactory.create_project(
                title="Project 2", created_by=test_user.id
            )

            self.login_as_user(client, test_user)
            response = client.get("/projects")

            assert response.status_code == 200
            assert_contains_text(response, project1.title)
            assert_contains_text(response, project2.title)


class TestProjectPermissions:
    """プロジェクト権限のテスト"""

    def test_anonymous_cannot_create_project(self, client):
        """匿名ユーザーはプロジェクトを作成できない"""
        response = client.post(
            "/projects/create",
            data={"title": "Unauthorized Project", "description": "This should fail"},
        )
        assert_redirect_to(response, "/login")

    def test_user_cannot_edit_others_project(self, client, app):
        """他のユーザーのプロジェクトは編集できない"""
        with app.app_context():
            # 2人のユーザーを作成
            user1 = TestDataFactory.create_user(name="user1", email="user1@example.com")
            user2 = TestDataFactory.create_user(name="user2", email="user2@example.com")

            # user1のプロジェクトを作成
            project = TestDataFactory.create_project(
                title="User1's Project", created_by=user1.id
            )

            # user2でログインしてuser1のプロジェクトを編集しようとする
            TestUtils.login_user(client, user2.email, "password123")
            response = client.post(
                f"/projects/{project.id}/edit",
                data={"title": "Hacked Project", "description": "This should fail"},
            )

            assert response.status_code == 403

    def test_admin_can_edit_any_project(self, client, test_user, test_project):
        """管理者は任意のプロジェクトを編集できる"""
        admin = TestDataFactory.create_admin_user()
        TestUtils.login_user(client, admin.email, "password123")

        response = client.post(
            f"/projects/{test_project.id}/edit",
            data={
                "title": "Admin Updated Project",
                "description": "Updated by admin",
                "status": "active",
            },
            follow_redirects=True,
        )

        assert response.status_code == 200
        updated_project = Project.query.get(test_project.id)
        assert updated_project.title == "Admin Updated Project"


class TestProjectValidation:
    """プロジェクトバリデーションのテスト"""

    def test_empty_title_rejected(self, client, test_user):
        """空のタイトルは拒否される"""
        TestUtils.login_user(client, test_user.email, "password123")

        response = client.post(
            "/projects/create",
            data={"title": "", "description": "Valid description"},  # 空のタイトル
        )

        assert response.status_code == 200
        assert_contains_text(response, "required")

    def test_long_title_rejected(self, client, test_user):
        """長すぎるタイトルは拒否される"""
        TestUtils.login_user(client, test_user.email, "password123")

        response = client.post(
            "/projects/create",
            data={
                "title": "A" * 256,  # 長すぎるタイトル
                "description": "Valid description",
            },
        )

        assert response.status_code == 200
        assert_contains_text(response, "too long")

    def test_duplicate_project_title_allowed(self, client, test_user, app):
        """同じタイトルのプロジェクトは許可される（仕様確認）"""
        with app.app_context():
            TestUtils.login_user(client, test_user.email, "password123")

            # 最初のプロジェクト
            response1 = client.post(
                "/projects/create",
                data={"title": "Duplicate Title", "description": "First project"},
                follow_redirects=True,
            )
            assert response1.status_code == 200

            # 同じタイトルの2番目のプロジェクト
            response2 = client.post(
                "/projects/create",
                data={"title": "Duplicate Title", "description": "Second project"},
                follow_redirects=True,
            )
            assert response2.status_code == 200

            # 両方とも作成されているか確認
            projects = Project.query.filter_by(title="Duplicate Title").all()
            assert len(projects) == 2


class TestProjectSearch:
    """プロジェクト検索のテスト"""

    def test_search_by_title(self, client, test_user, app):
        """タイトルでプロジェクトを検索"""
        with app.app_context():
            project1 = TestDataFactory.create_project(
                title="Django Project", created_by=test_user.id
            )
            project2 = TestDataFactory.create_project(
                title="Flask Project", created_by=test_user.id
            )

            TestUtils.login_user(client, test_user.email, "password123")
            response = client.get("/projects?search=Django")

            assert response.status_code == 200
            assert_contains_text(response, project1.title)
            # project2は含まれないはず（検索機能が実装されている場合）

    def test_search_by_status(self, client, test_user, app):
        """ステータスでプロジェクトをフィルタ"""
        with app.app_context():
            active_project = TestDataFactory.create_project(
                title="Active Project", created_by=test_user.id
            )
            active_project.status = "active"

            completed_project = TestDataFactory.create_project(
                title="Completed Project", created_by=test_user.id
            )
            completed_project.status = "completed"

            from app import db

            db.session.commit()

            TestUtils.login_user(client, test_user.email, "password123")
            response = client.get("/projects?status=active")

            assert response.status_code == 200
            assert_contains_text(response, active_project.title)


class TestProjectPerformance:
    """プロジェクトのパフォーマンステスト"""

    @performance_test(max_time=0.5)
    def test_project_list_performance(self, client, test_user, app):
        """プロジェクト一覧のパフォーマンステスト"""
        with app.app_context():
            # 多数のプロジェクトを作成
            for i in range(50):
                TestDataFactory.create_project(
                    title=f"Performance Test Project {i}", created_by=test_user.id
                )

            TestUtils.login_user(client, test_user.email, "password123")
            response = client.get("/projects")
            assert response.status_code == 200

    @performance_test(max_time=0.2)
    def test_single_project_view_performance(self, client, test_user, test_project):
        """単一プロジェクト表示のパフォーマンステスト"""
        TestUtils.login_user(client, test_user.email, "password123")
        response = client.get(f"/projects/{test_project.id}")
        assert response.status_code == 200


class TestProjectAPI:
    """プロジェクトAPI（JSON）のテスト"""

    def test_project_api_list(self, client, test_user, test_project):
        """プロジェクト一覧APIのテスト"""
        TestUtils.login_user(client, test_user.email, "password123")

        response = client.get("/api/projects", headers={"Accept": "application/json"})

        assert response.status_code == 200
        assert response.content_type == "application/json"

        data = response.get_json()
        assert "projects" in data
        assert len(data["projects"]) >= 1

    def test_project_api_detail(self, client, test_user, test_project):
        """プロジェクト詳細APIのテスト"""
        TestUtils.login_user(client, test_user.email, "password123")

        response = client.get(
            f"/api/projects/{test_project.id}", headers={"Accept": "application/json"}
        )

        assert response.status_code == 200
        assert response.content_type == "application/json"

        data = response.get_json()
        assert data["id"] == test_project.id
        assert data["title"] == test_project.title


class TestProjectArchive:
    """プロジェクトアーカイブ機能のテスト"""

    def test_archive_project(self, client, test_user, test_project):
        """プロジェクトアーカイブのテスト"""
        TestUtils.login_user(client, test_user.email, "password123")

        response = client.post(
            f"/projects/{test_project.id}/archive", follow_redirects=True
        )

        assert response.status_code == 200
        archived_project = Project.query.get(test_project.id)
        assert archived_project.status == "archived"

    def test_archived_projects_not_in_default_list(self, client, test_user, app):
        """アーカイブされたプロジェクトはデフォルト一覧に表示されない"""
        with app.app_context():
            project = TestDataFactory.create_project(
                title="To Archive", created_by=test_user.id
            )
            project.status = "archived"
            from app import db

            db.session.commit()

            TestUtils.login_user(client, test_user.email, "password123")
            response = client.get("/projects")

            assert response.status_code == 200
            # アーカイブされたプロジェクトは表示されないはず
            assert project.title.encode() not in response.data


class TestProjectStatistics:
    """プロジェクト統計のテスト"""

    def test_project_task_count(self, client, test_user, test_project, app):
        """プロジェクトのタスク数表示"""
        with app.app_context():
            # プロジェクトにタスクを追加
            for i in range(3):
                TestDataFactory.create_task(
                    title=f"Task {i}",
                    project_id=test_project.id,
                    created_by=test_user.id,
                )

            TestUtils.login_user(client, test_user.email, "password123")
            response = client.get(f"/projects/{test_project.id}")

            assert response.status_code == 200
            # タスク数が表示されているか確認（テンプレートに依存）
            assert b"3" in response.data  # タスク数の表示
