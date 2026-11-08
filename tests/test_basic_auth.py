"""
基本的な認証テスト
"""

import pytest


class TestBasicAuth:
    """基本的な認証機能のテスト"""

    @pytest.mark.day(8)
    def test_app_loads(self, client):
        """アプリケーションが正常に読み込まれる"""
        response = client.get("/")
        assert response.status_code in [200, 302]  # ダッシュボードまたはログインページ

    @pytest.mark.day(12)
    def test_login_page_loads(self, client):
        """ログインページが正常に表示される"""
        response = client.get("/login")
        assert response.status_code == 200

    @pytest.mark.day(13)
    def test_register_page_loads(self, client):
        """登録ページが正常に表示される"""
        response = client.get("/register")
        assert response.status_code == 200

    @pytest.mark.day(10)
    def test_basic_user_creation(self, app):
        """基本的なユーザー作成テスト"""
        from app.models.user import User

        with app.app_context():
            user = User()
            user.name = "testuser"
            user.email = "test@example.com"
            user.set_password("testpass")

            assert user.name == "testuser"
            assert user.email == "test@example.com"
            assert user.check_password("testpass")
            assert not user.check_password("wrongpass")


@pytest.mark.day(13)
def test_register_redirects_authenticated_user(client):
    # ログイン中に /register を開くと、/login と同じくトップへ送り返す。
    # Day13 では Project がまだ無いので scenario は使わず、User だけで試す
    from app import db
    from app.models.user import User

    user = User(name="loginuser", email="loginuser@example.com")
    user.set_password("testpass")
    db.session.add(user)
    db.session.commit()
    response = client.post(
        "/login", data={"email": "loginuser@example.com", "password": "testpass"}
    )
    assert response.status_code == 302
    response = client.get("/register")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")
