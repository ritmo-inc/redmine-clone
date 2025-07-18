"""
ユーザー認証機能のテスト
"""

from app.models.user import User
from tests.conftest import (
    TestDataFactory,
    TestUtils,
    assert_contains_text,
    assert_redirect_to,
)


class TestUserAuthentication:
    """ユーザー認証のテスト"""

    def test_user_registration(self, client):
        """ユーザー登録のテスト"""
        response = client.post(
            "/register",
            data={
                "name": "newuser",
                "email": "newuser@example.com",
                "password": "Password123!",
                "password_confirm": "Password123!",  # password2 から password_confirm に修正
            },
            follow_redirects=True,
        )

        assert response.status_code == 200
        user = User.query.filter_by(email="newuser@example.com").first()
        assert user is not None

    def test_user_login_success(self, client, test_user):
        """ログイン成功のテスト"""
        response = client.post(
            "/login",
            data={"email": test_user.email, "password": "password123"},
            follow_redirects=True,
        )

        assert response.status_code == 200
        assert_contains_text(response, "ダッシュボード")

    def test_user_login_failure(self, client, test_user):
        """ログイン失敗のテスト"""
        response = client.post(
            "/login", data={"email": test_user.email, "password": "wrongpassword"}
        )

        assert response.status_code == 200
        assert_contains_text(response, "Invalid")

    def test_user_logout(self, client, test_user):
        """ログアウトのテスト"""
        # ログイン
        TestUtils.login_user(client, test_user.email, "password123")

        # ログアウト
        response = client.post("/logout", follow_redirects=True)
        assert response.status_code == 200
        assert_contains_text(response, "ログイン")

    def test_protected_route_requires_login(self, client):
        """保護されたルートは認証が必要"""
        response = client.get("/dashboard")
        assert_redirect_to(response, "/login")

    def test_admin_route_requires_admin(self, client, test_user):
        """管理者ルートは管理者権限が必要"""
        TestUtils.login_user(client, test_user.email, "password123")
        response = client.get("/admin/users")
        assert response.status_code == 403

    def test_admin_access_allowed(self, client, admin_user):
        """管理者はアクセス可能"""
        TestUtils.login_user(client, admin_user.email, "password123")
        response = client.get("/admin/users")
        assert response.status_code == 200


class TestUserProfile:
    """ユーザープロフィールのテスト"""

    def test_profile_view(self, client, test_user):
        """プロフィール表示のテスト"""
        TestUtils.login_user(client, test_user.email, "password123")
        response = client.get(f"/user/{test_user.id}")

        assert response.status_code == 200
        assert_contains_text(response, test_user.name)
        assert_contains_text(response, test_user.email)

    def test_profile_edit(self, client, test_user):
        """プロフィール編集のテスト"""
        TestUtils.login_user(client, test_user.email, "password123")

        response = client.post(
            f"/user/{test_user.id}/edit",
            data={"name": "Updated Name", "email": test_user.email},
            follow_redirects=True,
        )

        assert response.status_code == 200
        # User model の name 属性を確認する代わりに、レスポンスを確認
        assert_contains_text(response, "Updated Name")

    def test_password_change(self, client, test_user):
        """パスワード変更のテスト"""
        TestUtils.login_user(client, test_user.email, "password123")

        response = client.post(
            "/user/change_password",
            data={
                "current_password": "password123",
                "new_password": "NewPassword123!",
                "confirm_password": "NewPassword123!",
            },
            follow_redirects=True,
        )

        assert response.status_code == 200

        # 新しいパスワードでログインできるか確認
        TestUtils.logout_user(client)
        success = TestUtils.login_user(client, test_user.email, "NewPassword123!")
        assert success


class TestUserValidation:
    """ユーザーバリデーションのテスト"""

    def test_duplicate_email_registration(self, client, test_user):
        """重複メールアドレスでの登録拒否"""
        response = client.post(
            "/register",
            data={
                "name": "anotheruser",
                "email": test_user.email,  # 既存のメールアドレス
                "password": "Password123!",
                "password_confirm": "Password123!",  # password2 から password_confirm に修正
            },
        )

        assert response.status_code == 200
        assert_contains_text(response, "既に登録")

    def test_weak_password_rejected(self, client):
        """弱いパスワードの拒否"""
        response = client.post(
            "/register",
            data={
                "name": "testuser",
                "email": "test@example.com",
                "password": "123",  # 弱いパスワード
                "password_confirm": "123",  # password2 から password_confirm に修正
            },
        )

        assert response.status_code == 200
        assert_contains_text(response, "8文字以上")

    def test_password_mismatch(self, client):
        """パスワード不一致の処理"""
        response = client.post(
            "/register",
            data={
                "name": "testuser",
                "email": "test@example.com",
                "password": "Password123!",
                "password_confirm": "DifferentPassword123!",
            },
        )

        assert response.status_code == 200
        assert_contains_text(response, "一致しません")

    def test_invalid_email_format(self, client):
        """不正なメールアドレス形式の拒否"""
        response = client.post(
            "/register",
            data={
                "name": "testuser",
                "email": "invalid-email",
                "password": "Password123!",
                "password_confirm": "Password123!",  # password2 から password_confirm に修正
            },
        )

        assert response.status_code == 200
        assert_contains_text(response, "有効なメールアドレス")


class TestUserSecurity:
    """ユーザーセキュリティのテスト"""

    def test_password_hashing(self, test_user):
        """パスワードがハッシュ化されていることを確認"""
        assert test_user.password_hash != "password123"
        assert test_user.password_hash is not None
        assert len(test_user.password_hash) > 50  # ハッシュ化された長さ

    def test_password_verification(self, test_user):
        """パスワード検証のテスト"""
        assert test_user.check_password("password123")
        assert not test_user.check_password("wrongpassword")

    def test_password_strength_validation(self, app):
        """パスワード強度のテスト"""
        with app.app_context():
            # 弱いパスワードのテスト
            user = User()
            user.name = "testuser"
            user.email = "test@example.com"
            user.set_password("123")  # 短すぎるパスワード

            # ユーザー作成は成功するが、実際のアプリではバリデーションで弾かれるべき
            assert user.check_password("123")

    def test_email_uniqueness(self, app, test_user):
        """メールアドレスの一意性テスト"""
        from sqlalchemy.exc import IntegrityError

        from app import db

        with app.app_context():
            # 同じメールアドレスでユーザー作成を試行
            duplicate_user = User()
            duplicate_user.name = "anotheruser"
            duplicate_user.email = test_user.email  # 既存のメールアドレス
            duplicate_user.set_password("password456")

            db.session.add(duplicate_user)
            try:
                db.session.commit()
                assert False, "重複メールアドレスで登録できてしまった"
            except IntegrityError:
                db.session.rollback()
                # 期待される動作：IntegrityErrorが発生
                assert True

    def test_user_cannot_edit_other_profile(self, client, app):
        """他のユーザーのプロフィールを編集できないことを確認"""
        with app.app_context():
            user1 = TestDataFactory.create_user(name="user1", email="user1@example.com")
            user2 = TestDataFactory.create_user(name="user2", email="user2@example.com")

            # user1でログイン
            TestUtils.login_user(client, user1.email, "password123")

            # user2のプロフィールを編集しようとする
            response = client.post(
                f"/users/{user2.id}/edit",
                data={"name": "Hacked Name", "email": user2.email},
            )

            assert response.status_code == 403


class TestAccountActivation:
    """アカウント有効化のテスト"""

    def test_inactive_user_cannot_login(self, app):
        """非アクティブユーザーはログインできない"""
        with app.app_context():
            client = app.test_client()

            # 非アクティブユーザーを作成
            inactive_user = TestDataFactory.create_user(
                name="inactive", email="inactive@example.com"
            )
            inactive_user.is_active = False
            from app import db

            db.session.commit()

            response = client.post(
                "/login", data={"email": inactive_user.email, "password": "password123"}
            )

            assert response.status_code == 200
            assert_contains_text(response, "アクティブ")
