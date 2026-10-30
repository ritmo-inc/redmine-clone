"""検索（詳細検索とナビバーのクイック検索）のテスト"""

import pytest

pytestmark = pytest.mark.day(11)  # 暫定（Phase 3.6 で確定）


def test_search_page_without_condition_shows_form(client, scenario):
    scenario.login(client, "member")
    response = client.get("/search/")
    assert response.status_code == 200
    # プロジェクトの選択肢は Project.name から作る（修正前は存在しない title 列で 500）
    assert "Alpha Project" in response.get_data(as_text=True)


def test_keyword_finds_task_and_project(client, scenario):
    scenario.login(client, "member")
    html = client.get("/search/?keyword=report").get_data(as_text=True)
    assert "Write report" in html
    html = client.get("/search/?keyword=Alpha").get_data(as_text=True)
    assert "Alpha Project" in html


def test_status_filter_excludes_other_status(client, scenario):
    scenario.login(client, "member")
    html = client.get("/search/?status=done").get_data(as_text=True)
    assert "Write report" not in html
    html = client.get("/search/?status=todo").get_data(as_text=True)
    assert "Write report" in html


def test_outsider_does_not_see_other_peoples_tasks(client, scenario):
    scenario.login(client, "outsider")
    html = client.get("/search/?keyword=report").get_data(as_text=True)
    assert "Write report" not in html


def test_quick_search(client, scenario):
    scenario.login(client, "member")
    response = client.get("/search/quick?q=report")
    assert response.status_code == 200
    assert "Write report" in response.get_data(as_text=True)


def test_quick_search_without_keyword_redirects_to_search_page(client, scenario):
    scenario.login(client, "member")
    response = client.get("/search/quick?q=")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/search/")
