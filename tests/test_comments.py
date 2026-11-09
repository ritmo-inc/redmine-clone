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


def _add_comment(scenario, content):
    from app.models.comment import Comment

    comment = Comment(
        content=content, task_id=scenario.task_id, user_id=scenario.member_id
    )
    db.session.add(comment)
    db.session.commit()


@pytest.mark.day(23)
def test_delete_task_with_comments_deletes_comments(client, scenario):
    # comments.task_id は空にできないので、タスクを消すならコメントも一緒に消す
    from app.models.task import Task

    _add_comment(scenario, "first")
    _add_comment(scenario, "second")
    scenario.login(client, "member")
    response = client.post(f"/tasks/{scenario.task_id}/delete/")
    assert response.headers["Location"] == f"/projects/{scenario.project_id}/"
    db.session.expire_all()
    assert db.session.get(Task, scenario.task_id) is None
    assert _comments(scenario.task_id) == []


@pytest.mark.day(23)
def test_delete_project_with_commented_task_deletes_comments(client, scenario):
    from app.models import Project

    _add_comment(scenario, "first")
    scenario.login(client, "member")
    response = client.post(f"/projects/{scenario.project_id}/delete/")
    assert response.headers["Location"] == "/projects/"
    db.session.expire_all()
    assert db.session.get(Project, scenario.project_id) is None
    assert _comments(scenario.task_id) == []


@pytest.mark.day(24)
def test_task_creator_sees_delete_button_on_others_comment(client, scenario):
    # can_delete は「作者・タスク作成者・管理者」。タスク作成者には他人のコメントの
    # 削除ボタンが出る（編集は作者と管理者だけ）
    from app.models.comment import Comment
    from app.models.user import User

    admin = db.session.get(User, scenario.admin_id)
    comment = Comment()
    comment.task_id = scenario.task_id
    comment.user_id = admin.id
    comment.content = "admin が書いたコメント"
    db.session.add(comment)
    db.session.commit()

    scenario.login(client, "member")
    html = client.get(f"/tasks/{scenario.task_id}/").get_data(as_text=True)
    assert f"/comments/{comment.id}/delete" in html
    assert f"/comments/{comment.id}/edit" not in html
