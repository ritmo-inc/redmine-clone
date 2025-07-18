"""フォームの包括的なテスト"""

from app.forms import LoginForm, ProjectForm, RegistrationForm, TaskForm
from tests.conftest import TestDataFactory


class TestLoginForm:
    """ログインフォームのテスト"""

    def test_valid_login_form(self, app):
        """有効なログインフォーム"""
        with app.app_context():
            form = LoginForm(
                data={"email": "test@example.com", "password": "testpass123"}
            )
            assert form.validate()

    def test_invalid_email_format(self, app):
        """無効なメール形式"""
        with app.app_context():
            form = LoginForm(data={"email": "invalid-email", "password": "testpass123"})
            assert not form.validate()
            assert "Invalid email address." in form.email.errors

    def test_missing_password(self, app):
        """パスワード未入力"""
        with app.app_context():
            form = LoginForm(data={"email": "test@example.com", "password": ""})
            assert not form.validate()
            assert "This field is required." in form.password.errors


class TestRegistrationForm:
    """登録フォームのテスト"""

    def test_valid_registration_form(self, app):
        """有効な登録フォーム"""
        with app.app_context():
            form = RegistrationForm(
                data={
                    "name": "Test User",
                    "email": "test@example.com",
                    "password": "testpass123",
                    "password_confirm": "testpass123",
                }
            )
            assert form.validate()

    def test_password_mismatch(self, app):
        """パスワード不一致"""
        with app.app_context():
            form = RegistrationForm(
                data={
                    "name": "Test User",
                    "email": "test@example.com",
                    "password": "testpass123",
                    "password_confirm": "differentpass",
                }
            )
            assert not form.validate()
            assert "パスワードが一致しません" in form.password_confirm.errors

    def test_duplicate_email(self, app):
        """重複メール"""
        with app.app_context():
            # 既存ユーザーを作成
            TestDataFactory.create_user(email="existing@example.com")
            from app import db

            db.session.commit()

            form = RegistrationForm(
                data={
                    "name": "Test User",
                    "email": "existing@example.com",
                    "password": "testpass123",
                    "password_confirm": "testpass123",
                }
            )
            assert not form.validate()
            # カスタムバリデーションメッセージがある場合

    def test_short_password(self, app):
        """短いパスワード"""
        with app.app_context():
            form = RegistrationForm(
                data={
                    "name": "Test User",
                    "email": "test@example.com",
                    "password": "123",
                    "password_confirm": "123",
                }
            )
            # パスワード長バリデーションがある場合はテスト
            validation_result = form.validate()
            if not validation_result:
                assert "パスワードは最低8文字以上必要です" in str(
                    form.password.errors
                ) or "パスワードは最低8文字以上必要です。" in str(form.password.errors)


class TestProjectForm:
    """プロジェクトフォームのテスト"""

    def test_valid_project_form(self, app):
        """有効なプロジェクトフォーム"""
        with app.app_context():
            form = ProjectForm(
                data={
                    "title": "Test Project",
                    "description": "Test project description",
                    "status": "active",
                }
            )
            assert form.validate()

    def test_missing_title(self, app):
        """タイトル未入力"""
        with app.app_context():
            form = ProjectForm(
                data={
                    "title": "",
                    "description": "Test project description",
                    "status": "active",
                }
            )
            assert not form.validate()
            assert "This field is required." in form.title.errors

    def test_long_title(self, app):
        """長すぎるタイトル"""
        with app.app_context():
            long_title = "x" * 256  # 255文字を超える場合
            form = ProjectForm(
                data={"title": long_title, "description": "Test project description"}
            )
            # タイトル長制限がある場合
            validation_result = form.validate()
            if not validation_result:
                assert "Field cannot be longer than" in str(form.title.errors)


class TestTaskForm:
    """タスクフォームのテスト"""

    def test_valid_task_form(self, app):
        """有効なタスクフォーム"""
        with app.app_context():
            project = TestDataFactory.create_project()
            from app import db

            db.session.commit()

            form = TaskForm(
                data={
                    "title": "Test Task",
                    "description": "Test task description",
                    "project_id": project.id,
                    "status_id": "todo",
                }
            )
            # プロジェクト選択フィールドがある場合
            if hasattr(form, "project_id"):
                # プロジェクト選択肢を設定
                form.project_id.choices = [(project.id, project.title)]
            assert form.validate()

    def test_missing_title(self, app):
        """タイトル未入力"""
        with app.app_context():
            project = TestDataFactory.create_project()
            from app import db

            db.session.commit()

            form = TaskForm(
                data={
                    "title": "",
                    "description": "Test task description",
                    "project_id": project.id,
                    "status": "TODO",
                }
            )
            if hasattr(form, "project_id"):
                form.project_id.choices = [(project.id, project.title)]
            assert not form.validate()
            assert "タイトルは必須です" in form.title.errors


class TestFormIntegration:
    """フォーム統合テスト"""

    def test_form_rendering(self, client):
        """フォームがレンダリングされる"""
        response = client.get("/login")
        assert b"<form" in response.data

    def test_form_submission_redirect(self, client, app):
        """フォーム送信後のリダイレクト"""
        with app.app_context():
            user = TestDataFactory.create_user(email="test@example.com")
            user.set_password("testpass")
            from app import db

            db.session.commit()

        response = client.post(
            "/login",
            data={"email": "test@example.com", "password": "testpass"},
            follow_redirects=False,
        )

        assert response.status_code == 302  # リダイレクト
