"""
基本的な認証テスト
"""

from app.models.user import User


class TestBasicAuth:
    """基本的な認証機能のテスト"""

    def test_app_loads(self, client):
        """アプリケーションが正常に読み込まれる"""
        response = client.get('/')
        assert response.status_code in [200, 302]  # ダッシュボードまたはログインページ

    def test_login_page_loads(self, client):
        """ログインページが正常に表示される"""
        response = client.get('/login')
        assert response.status_code == 200

    def test_register_page_loads(self, client):
        """登録ページが正常に表示される"""
        response = client.get('/register')
        assert response.status_code == 200

    def test_basic_user_creation(self, app):
        """基本的なユーザー作成テスト"""
        with app.app_context():
            user = User()
            user.name = "testuser"
            user.email = "test@example.com"
            user.set_password("password123")
            
            assert user.name == "testuser"
            assert user.email == "test@example.com"
            assert user.check_password("password123")
            assert not user.check_password("wrongpass")
