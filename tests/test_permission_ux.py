"""権限なしの UX（F-6）: 画面を開く拒否は 403 のページ、処理の拒否はお知らせ＋redirect"""

import pytest

from app import db


def _assert_403(client, url):
    response = client.get(url)
    assert response.status_code == 403
    assert "アクセスできません" in response.get_data(as_text=True)


@pytest.mark.day(17)
def test_outsider_opening_project_detail_gets_403(client, scenario):
    scenario.login(client, "outsider")
    _assert_403(client, f"/projects/{scenario.project_id}/")


@pytest.mark.day(18)
def test_outsider_opening_project_edit_gets_403(client, scenario):
    scenario.login(client, "outsider")
    _assert_403(client, f"/projects/{scenario.project_id}/edit/")


@pytest.mark.day(20)
def test_outsider_opening_task_edit_gets_403(client, scenario):
    scenario.login(client, "outsider")
    _assert_403(client, f"/tasks/{scenario.task_id}/edit/")


@pytest.mark.day(22)
def test_outsider_opening_project_members_gets_403(client, scenario):
    scenario.login(client, "outsider")
    _assert_403(client, f"/projects/{scenario.project_id}/members/")


@pytest.mark.day(26)
def test_outsider_opening_time_tracking_gets_403(client, scenario):
    scenario.login(client, "outsider")
    _assert_403(client, f"/tasks/{scenario.task_id}/time-tracking")


@pytest.mark.day(24)
def test_editing_someone_elses_comment_gets_403(client, scenario):
    from app.models.comment import Comment

    comment = Comment(
        content="by member", task_id=scenario.task_id, user_id=scenario.member_id
    )
    db.session.add(comment)
    db.session.commit()
    scenario.login(client, "outsider")
    response = client.get(f"/comments/{comment.id}/edit")
    assert response.status_code == 403


@pytest.mark.day(18)
def test_outsider_deleting_a_project_is_refused_with_a_message(client, scenario):
    scenario.login(client, "outsider")
    response = client.post(f"/projects/{scenario.project_id}/delete/")
    assert response.status_code == 302
    with client.session_transaction() as session:
        messages = [message for _, message in session.get("_flashes", [])]
    assert "このプロジェクトを削除する権限がありません。" in messages
