"""セキュリティ関連のテスト"""

from app.models import User


def test_unauthorized_access(client):
    """未認証ユーザーのアクセス制限テスト"""
    response = client.get("/projects/1")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_project_access_control(client, auth, test_user, test_project):
    """プロジェクトアクセス制御テスト"""
    auth.login()

    # 自分のプロジェクトにはアクセス可能
    response = client.get(f"/projects/{test_project.id}")
    assert response.status_code == 200

    # 他人のプロジェクトにはアクセス不可
    other_user = User(name="other", email="other@test.com", password="password")
    response = client.get(f"/projects/{other_user.id}")
    assert response.status_code == 403
