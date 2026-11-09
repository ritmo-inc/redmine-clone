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


def _set_due_date(scenario, due):
    from app import db
    from app.models.task import Task

    db.session.get(Task, scenario.task_id).due_date = due
    db.session.commit()


@pytest.mark.day(27)
def test_date_from_alone_runs_search_and_filters_by_due_date(client, scenario):
    # FlaskForm は GET の値を読まない。日付を request.args から入れないと、日付だけでは検索が走らない
    from datetime import datetime

    _set_due_date(scenario, datetime(2026, 11, 10, 9, 0))
    scenario.login(client, "member")
    html = client.get("/search/?date_from=2026-11-01").get_data(as_text=True)
    assert "Write report" in html
    # 検索の後も入れた日付が欄に残る
    assert 'value="2026-11-01"' in html
    html = client.get("/search/?keyword=report&date_from=2026-11-15").get_data(
        as_text=True
    )
    assert "Write report" not in html
    # 日付として読めない値は条件なしとして扱い、500 にしない
    assert client.get("/search/?date_from=abc").status_code == 200


@pytest.mark.day(27)
def test_date_to_includes_the_whole_end_date(client, scenario):
    # due_date は日時。終了日 11/20 の 15:00 が期限のタスクも「11/20 まで」に入る
    from datetime import datetime

    _set_due_date(scenario, datetime(2026, 11, 20, 15, 0))
    scenario.login(client, "member")
    html = client.get("/search/?date_to=2026-11-20").get_data(as_text=True)
    assert "Write report" in html
    html = client.get("/search/?date_to=2026-11-19").get_data(as_text=True)
    assert "Write report" not in html


@pytest.mark.day(27)
def test_keyword_ignores_case_with_ilike(app, client, scenario):
    # SQLite の LIKE は ASCII の大文字小文字を区別しないので、結果だけでは PostgreSQL の差が見えない。
    # ilike が出す lower() が SQL に入っていることも確かめる（PostgreSQL では ILIKE がそのまま出る）
    from sqlalchemy import event

    from app import db

    statements = []

    def record(conn, cursor, statement, params, context, executemany):
        statements.append(statement)

    engine = db.engine
    event.listen(engine, "before_cursor_execute", record)
    try:
        scenario.login(client, "member")
        # 前後の空白は落としてから探す
        html = client.get("/search/?keyword=%20WRITE%20").get_data(as_text=True)
        assert "Write report" in html
        html = client.get("/search/?keyword=alpha").get_data(as_text=True)
        assert "Alpha Project" in html
    finally:
        event.remove(engine, "before_cursor_execute", record)
    searches = [s for s in statements if "LIKE " in s.upper()]
    assert searches
    assert all("lower(" in s or " ILIKE " in s.upper() for s in searches)


@pytest.mark.day(27)
def test_date_to_at_the_last_day_of_the_calendar_does_not_fail(client, scenario):
    # 修正前は 9999-12-31 に1日足して OverflowError になり 500 を返していた
    scenario.login(client, "member")
    assert client.get("/search/?date_to=9999-12-31").status_code == 200


@pytest.mark.day(27)
@pytest.mark.parametrize("query", ["status=xyz", "priority=abc", "date_from=abc"])
def test_value_outside_the_choices_shows_form_without_search(client, scenario, query):
    # URL を手で書き換えた値は検索に使わない（修正前は PostgreSQL と int() で 500）。
    # keyword=report だけなら Write report が見つかるので、validate() を外すとこのテストは落ちる
    scenario.login(client, "member")
    response = client.get(f"/search/?keyword=report&{query}")
    assert response.status_code == 200
    assert "Write report" not in response.get_data(as_text=True)
