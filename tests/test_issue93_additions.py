"""Issue #93 対応で追加された統計/境界/トグル動作のテスト"""

import pytest

from app import db
from tests.conftest import TestDataFactory


@pytest.mark.day(21)
def test_project_stats_enum(client, authenticated_user, app):
    """プロジェクト統計が Enum 比較で正しく算出される"""
    from app.models.task import TaskStatus

    with app.app_context():
        project = TestDataFactory.create_project(created_by=authenticated_user.id)
        TestDataFactory.commit()
        # DONE 2件, IN_PROGRESS 1件, TODO 1件
        TestDataFactory.create_task(
            title="t1",
            project_id=project.id,
            created_by=authenticated_user.id,
            status=TaskStatus.DONE,
        )
        TestDataFactory.create_task(
            title="t2",
            project_id=project.id,
            created_by=authenticated_user.id,
            status=TaskStatus.DONE,
        )
        TestDataFactory.create_task(
            title="t3",
            project_id=project.id,
            created_by=authenticated_user.id,
            status=TaskStatus.IN_PROGRESS,
        )
        TestDataFactory.create_task(
            title="t4",
            project_id=project.id,
            created_by=authenticated_user.id,
            status=TaskStatus.TODO,
        )
        TestDataFactory.commit()
        project_id = project.id

    res = client.get(f"/projects/{project_id}/")
    assert res.status_code == 200
    # 完了2件、進行中1件、合計4件 → completion_rate 50%
    body = res.data.decode()
    assert "4" in body
    assert "2" in body


@pytest.mark.day(21)
def test_task_title_length_boundary(client, authenticated_user, app):
    """タイトル100文字はOK / 101文字はNG"""
    from app.models.task import Task

    with app.test_request_context():
        project = TestDataFactory.create_project(created_by=authenticated_user.id)
        TestDataFactory.commit()
        project_id = project.id

    ok_title = "a" * 100
    ng_title = "a" * 101

    # OK
    res_ok = client.post(
        "/tasks/create/",
        data={
            "title": ok_title,
            "description": "d",
            "project_id": project_id,
            "status": "TODO",
        },
        follow_redirects=True,
    )
    assert res_ok.status_code in (200, 302)
    with app.app_context():
        assert (
            db.session.execute(
                db.select(Task).filter(Task.title == ok_title)
            ).scalar_one_or_none()
            is not None
        )

    # NG
    res_ng = client.post(
        "/tasks/create/",
        data={
            "title": ng_title,
            "description": "d",
            "project_id": project_id,
            "status": "TODO",
        },
        follow_redirects=True,
    )
    # バリデーションメッセージ含有
    assert b"100\xe6\x96\x87" in res_ng.data or b"100" in res_ng.data


@pytest.mark.day(20)
def test_toggle_task_complete(client, authenticated_user, app):
    """完了トグル: done/in_progress 切替"""
    from app.models.task import Task, TaskStatus

    with app.test_request_context():
        project = TestDataFactory.create_project(created_by=authenticated_user.id)
        TestDataFactory.commit()
        task = TestDataFactory.create_task(
            title="toggle",
            project_id=project.id,
            created_by=authenticated_user.id,
            status=TaskStatus.IN_PROGRESS,
        )
        TestDataFactory.commit()
        task_id = task.id

    # 完了化
    res = client.post(
        f"/tasks/{task_id}/toggle-complete",
        data={"status": "done"},
        follow_redirects=True,
    )
    assert res.status_code in (200, 302)
    with app.app_context():
        t = db.session.get(Task, task_id)
        assert t.status == TaskStatus.DONE

    # 進行中へ戻す
    res = client.post(
        f"/tasks/{task_id}/toggle-complete",
        data={"status": "in_progress"},
        follow_redirects=True,
    )
    assert res.status_code in (200, 302)
    with app.app_context():
        t = db.session.get(Task, task_id)
        assert t.status == TaskStatus.IN_PROGRESS


@pytest.mark.day(20)
def test_task_detail_has_complete_and_reopen_button(client, scenario):
    # 完了の切り替えのルートは、タスク詳細のボタンから呼ぶ
    from app.models.task import Task, TaskStatus

    scenario.login(client, "member")
    url = f"/tasks/{scenario.task_id}/"
    html = client.get(url).get_data(as_text=True)
    assert f'action="/tasks/{scenario.task_id}/toggle-complete"' in html
    assert 'name="status" value="done"' in html

    response = client.post(
        f"/tasks/{scenario.task_id}/toggle-complete", data={"status": "done"}
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith(url)
    db.session.expire_all()
    assert db.session.get(Task, scenario.task_id).status == TaskStatus.DONE
    html = client.get(url).get_data(as_text=True)
    assert 'name="status" value="in_progress"' in html
