"""セキュリティ関連のテスト"""

import pytest

from app import db
from tests.conftest import TestDataFactory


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


@pytest.mark.day(23)
def test_member_name_is_not_put_into_confirm_script(client, scenario):
    # onsubmit の中は HTML の属性として &#39; が ' に戻ってから JavaScript として動く。
    # 名前を confirm の文字列に埋め込むと、名前に ' を含めるだけでスクリプトを書けてしまう
    import re

    from app.models.project import Project

    evil = TestDataFactory.create_user(name="x');alert(1);//", email="evil@example.com")
    project = db.session.get(Project, scenario.project_id)
    project.members.append(evil)
    db.session.commit()
    scenario.login(client, "member")
    html = client.get(f"/projects/{scenario.project_id}/members/").get_data(
        as_text=True
    )
    handlers = re.findall(r'onsubmit="([^"]*)"', html)
    assert handlers
    assert all("alert" not in h and "x&#39;" not in h for h in handlers)
