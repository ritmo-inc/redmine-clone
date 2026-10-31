"""検索（詳細検索と、そこへ送るナビの検索欄）のテスト"""

import pytest


@pytest.mark.day(27)
def test_search_page_without_condition_shows_form(client, scenario):
    scenario.login(client, "member")
    response = client.get("/search/")
    assert response.status_code == 200
    # プロジェクトの選択肢は Project.name から作る（修正前は存在しない title 列で 500）
    assert "Alpha Project" in response.get_data(as_text=True)


@pytest.mark.day(27)
def test_keyword_finds_task_and_project(client, scenario):
    scenario.login(client, "member")
    html = client.get("/search/?keyword=report").get_data(as_text=True)
    assert "Write report" in html
    html = client.get("/search/?keyword=Alpha").get_data(as_text=True)
    assert "Alpha Project" in html


@pytest.mark.day(27)
def test_status_filter_excludes_other_status(client, scenario):
    scenario.login(client, "member")
    html = client.get("/search/?status=done").get_data(as_text=True)
    assert "Write report" not in html
    html = client.get("/search/?status=todo").get_data(as_text=True)
    assert "Write report" in html


@pytest.mark.day(27)
def test_outsider_does_not_see_other_peoples_tasks(client, scenario):
    scenario.login(client, "outsider")
    html = client.get("/search/?keyword=report").get_data(as_text=True)
    assert "Write report" not in html


@pytest.mark.day(29)
def test_nav_search_box_sends_keyword_to_search_page(client, scenario):
    # ナビの検索欄は詳細検索（search.index）に keyword を送る。結果も詳細検索の画面で出す（S9）
    scenario.login(client, "member")
    html = client.get("/tasks/").get_data(as_text=True)
    assert '<form class="d-flex" method="GET" action="/search/"' in html
    assert 'name="keyword"' in html
    response = client.get("/search/?keyword=report")
    assert response.status_code == 200
    assert "Write report" in response.get_data(as_text=True)


@pytest.mark.day(27)
def test_quick_search_page_is_removed(client, scenario):
    # クイック検索の結果画面（/search/quick）は詳細検索と同じ結果を出していたので無くした（S9）
    scenario.login(client, "member")
    assert client.get("/search/quick?q=report").status_code == 404
