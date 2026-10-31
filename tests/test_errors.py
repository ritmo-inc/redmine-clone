"""403・404・500 のエラーページ（S5 で ErrorHandler を3つのハンドラにした）"""

import pytest


@pytest.mark.day(8)
def test_unknown_url_shows_404_page(client):
    response = client.get("/no-such-page")
    assert response.status_code == 404
    assert "ページが見つかりません" in response.get_data(as_text=True)


@pytest.mark.day(25)
def test_editing_other_user_shows_403_page(client, scenario):
    scenario.login(client, "member")
    response = client.get(f"/users/{scenario.outsider_id}/edit")
    assert response.status_code == 403
    assert "アクセスできません" in response.get_data(as_text=True)


@pytest.mark.day(8)
def test_unhandled_exception_shows_500_page(app, client):
    # TESTING では例外がそのまま上がるので、本番と同じく 500 のページを返す設定にする
    app.config["PROPAGATE_EXCEPTIONS"] = False

    def boom():
        raise RuntimeError("boom")

    app.add_url_rule("/boom", "boom", boom)
    response = client.get("/boom")
    assert response.status_code == 500
    assert "問題が発生しました" in response.get_data(as_text=True)
