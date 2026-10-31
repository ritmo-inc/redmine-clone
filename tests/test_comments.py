"""コメント機能（投稿・編集・削除・表示のエスケープ）のテスト"""

import pytest

from app import db

# Day の番号は暫定（Phase 3.6 の日割りで確定する。material/_meta/app-triage.md）


def _comments(task_id):
    from app.models.comment import Comment

    return (
        db.session.execute(db.select(Comment).filter_by(task_id=task_id))
        .scalars()
        .all()
    )


@pytest.mark.day(24)
def test_member_can_post_comment(client, scenario):
    scenario.login(client, "member")
    response = client.post(
        "/comments/add", data={"task_id": scenario.task_id, "content": "進めています"}
    )
    assert response.status_code == 302
    assert f"/tasks/{scenario.task_id}/" in response.headers["Location"]
    assert [c.content for c in _comments(scenario.task_id)] == ["進めています"]


@pytest.mark.day(24)
def test_admin_who_is_not_member_can_post_comment(client, scenario):
    # タスク詳細を見られる人（管理者）はコメントもできる
    scenario.login(client, "admin")
    client.post(
        "/comments/add", data={"task_id": scenario.task_id, "content": "確認しました"}
    )
    assert [c.content for c in _comments(scenario.task_id)] == ["確認しました"]


@pytest.mark.day(24)
def test_outsider_cannot_post_comment(client, scenario):
    scenario.login(client, "outsider")
    client.post("/comments/add", data={"task_id": scenario.task_id, "content": "x"})
    assert _comments(scenario.task_id) == []


@pytest.mark.day(24)
def test_empty_comment_returns_to_task_without_saving(client, scenario):
    scenario.login(client, "member")
    response = client.post(
        "/comments/add", data={"task_id": scenario.task_id, "content": ""}
    )
    assert response.status_code == 302
    assert f"/tasks/{scenario.task_id}/" in response.headers["Location"]
    assert _comments(scenario.task_id) == []


@pytest.mark.day(24)
def test_comment_without_task_id_goes_to_task_list(client, scenario):
    scenario.login(client, "member")
    response = client.post("/comments/add", data={"content": "x"})
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/tasks/")


@pytest.mark.day(24)
def test_comment_html_is_escaped_and_newlines_become_br(client, scenario):
    scenario.login(client, "member")
    client.post(
        "/comments/add",
        data={"task_id": scenario.task_id, "content": "<script>x</script>\n2行目"},
    )
    # 保存するのは入力そのもの（エスケープは表示のときに1回だけ）
    assert _comments(scenario.task_id)[0].content == "<script>x</script>\n2行目"
    html = client.get(f"/tasks/{scenario.task_id}/").get_data(as_text=True)
    assert "&lt;script&gt;x&lt;/script&gt;<br>2行目" in html
    assert "<script>x</script>" not in html


@pytest.mark.day(24)
def test_author_can_edit_and_delete_comment(client, scenario):
    scenario.login(client, "member")
    client.post("/comments/add", data={"task_id": scenario.task_id, "content": "a"})
    comment_id = _comments(scenario.task_id)[0].id

    assert client.get(f"/comments/{comment_id}/edit").status_code == 200
    client.post(f"/comments/{comment_id}/edit", data={"content": "b"})
    assert _comments(scenario.task_id)[0].content == "b"

    client.post(f"/comments/{comment_id}/delete")
    assert _comments(scenario.task_id) == []


@pytest.mark.day(24)
def test_other_user_cannot_edit_or_delete_comment(client, scenario):
    from app.models.comment import Comment

    comment = Comment()
    comment.task_id = scenario.task_id
    comment.user_id = scenario.member_id
    comment.content = "original"
    db.session.add(comment)
    db.session.commit()

    scenario.login(client, "outsider")
    client.post(f"/comments/{comment.id}/edit", data={"content": "changed"})
    client.post(f"/comments/{comment.id}/delete")
    assert [c.content for c in _comments(scenario.task_id)] == ["original"]
