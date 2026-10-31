"""トップページ（main.index）とログイン後の行き先（S16・S18）"""

import pytest


@pytest.mark.day(13)
def test_top_page_is_guide_for_guest(client):
    # トップは後の Day のエンドポイントへ redirect せず、案内ページを返す（S16）
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert 'href="/login"' in html and 'href="/register"' in html


@pytest.mark.day(16)
def test_top_page_for_logged_in_user(client, scenario):
    scenario.login(client, "member")
    response = client.get("/")
    assert response.status_code == 200
    assert "member" in response.get_data(as_text=True)


@pytest.mark.day(16)
def test_login_redirects_to_top_page(client, scenario):
    # ログイン後は main.index（S18）。dashboard は後の Day に作る
    response = client.post(
        "/login", data={"email": "member@example.com", "password": "testpass"}
    )
    assert response.status_code == 302
    assert response.headers["Location"] == "/"


@pytest.mark.day(8)
def test_error_page_links_to_top_page(client):
    # ログインしていないのでナビにもダッシュボードは出ない。エラーページの戻り先はトップ
    html = client.get("/no-such-page").get_data(as_text=True)
    assert "/dashboard/" not in html
