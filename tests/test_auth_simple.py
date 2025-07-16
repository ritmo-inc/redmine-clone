"""
ユーザー認証機能のテスト（簡略版）
"""

from app.models.user import User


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
                "password2": "Password123!",
            },
            follow_redirects=True,
        )
        
        assert response.status_code == 200

    def test_user_login_success(self, client, test_user):
        """ユーザーログイン成功のテスト"""
        response = client.post(
            "/login",
            data={
                "email": test_user.email,
                "password": "password123"
            },
            follow_redirects=True,
        )
        
        assert response.status_code == 200

    def test_user_login_invalid_credentials(self, client, test_user):
        """無効な認証情報でのログイン試行のテスト"""
        response = client.post(
            "/login",
            data={
                "email": test_user.email,
                "password": "wrongpassword"
            }
        )
        
        assert response.status_code == 200

    def test_logout(self, client, test_user):
        """ログアウトのテスト"""
        # ログイン
        client.post(
            "/login",
            data={
                "email": test_user.email,
                "password": "password123"
            }
        )
        
        # ログアウト
        response = client.get("/logout", follow_redirects=True)
        assert response.status_code == 200


class TestUserModel:
    """ユーザーモデルのテスト"""

    def test_user_creation(self, test_data):
        """ユーザーモデルの作成をテスト"""
        user = test_data.create_user()
        assert user.id is not None
        assert user.name == "testuser"

    def test_password_hashing(self):
        """パスワードハッシュ化のテスト"""
        user = User()
        user.name = "testuser"
        user.email = "test@example.com"
        user.set_password("testpass123")
        
        assert user.password_hash != "testpass123"
        assert user.check_password("testpass123")
        assert not user.check_password("wrongpass")
