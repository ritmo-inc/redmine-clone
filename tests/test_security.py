"""セキュリティ関連のテスト"""

import pytest


@pytest.mark.day(18)
def test_unauthorized_access(client):
    """未認証ユーザーのアクセス制限テスト"""
    response = client.get("/projects/1/")
    # 未認証ユーザーはログインページにリダイレクト
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


@pytest.mark.day(21)
def test_project_access_control(client, app):
    """プロジェクトアクセス制御テスト"""
    with app.app_context():
        from tests.conftest import TestDataFactory, TestUtils

        # ユーザーとプロジェクト作成
        user = TestDataFactory.create_user()
        project = TestDataFactory.create_project(created_by=user.id)

        # セッション外でアクセスするために値を保存
        user_email = user.email
        project_id = project.id

        # ログイン
        TestUtils.login_user(client, user_email, "testpass")

    # プロジェクトにアクセス可能
    response = client.get(f"/projects/{project_id}/")
    assert response.status_code == 200
