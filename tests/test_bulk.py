"""タスク一覧の一括完了のテスト"""

import pytest

from app import db
from tests.conftest import TestDataFactory


def _status(task_id):
    from app.models.task import Task

    db.session.expire_all()
    return db.session.get(Task, task_id).status


@pytest.mark.day(22)
def test_task_list_has_bulk_complete_form(client, scenario):
    scenario.login(client, "member")
    html = client.get("/tasks/").get_data(as_text=True)
    assert 'action="/tasks/bulk-complete"' in html
    assert f'name="task_ids" value="{scenario.task_id}"' in html


@pytest.mark.day(22)
def test_bulk_complete_marks_selected_tasks_done(client, scenario):
    from app.models.task import TaskStatus

    second = TestDataFactory.create_task(
        title="Second", project_id=scenario.project_id, created_by=scenario.member_id
    )
    second.assignee_id = scenario.member_id
    db.session.commit()

    scenario.login(client, "member")
    response = client.post(
        "/tasks/bulk-complete", data={"task_ids": [scenario.task_id, second.id]}
    )
    assert response.status_code == 302
    assert _status(scenario.task_id) == TaskStatus.DONE
    assert _status(second.id) == TaskStatus.DONE


@pytest.mark.day(22)
def test_bulk_complete_ignores_tasks_of_other_people(client, scenario):
    from app.models.task import TaskStatus

    scenario.login(client, "outsider")
    client.post("/tasks/bulk-complete", data={"task_ids": [scenario.task_id]})
    assert _status(scenario.task_id) == TaskStatus.TODO


@pytest.mark.day(22)
def test_bulk_complete_by_creator_of_unassigned_task(client, scenario):
    # 一括完了できるのは担当者か作成者（S3）。担当者のいないタスクも作成者なら完了にできる
    from app.models.task import TaskStatus

    unassigned = TestDataFactory.create_task(
        title="Unassigned",
        project_id=scenario.project_id,
        created_by=scenario.member_id,
    )
    scenario.login(client, "member")
    client.post("/tasks/bulk-complete", data={"task_ids": [unassigned.id]})
    assert _status(unassigned.id) == TaskStatus.DONE


@pytest.mark.day(22)
def test_bulk_complete_ignores_task_of_other_member_in_same_project(client, scenario):
    # 同じプロジェクトのメンバーでも、担当者でも作成者でもなければ完了にできない
    from app.models.project import Project
    from app.models.task import TaskStatus

    other = TestDataFactory.create_user(name="other", email="other@example.com")
    project = db.session.get(Project, scenario.project_id)
    project.members.append(other)
    db.session.commit()
    scenario.emails["other"] = other.email
    scenario.login(client, "other")
    client.post("/tasks/bulk-complete", data={"task_ids": [scenario.task_id]})
    assert _status(scenario.task_id) == TaskStatus.TODO


@pytest.mark.day(22)
def test_bulk_complete_ignores_task_after_creator_left_project(client, scenario):
    # 作成者でも、プロジェクトから外れた後は完了にできない（タスクの編集と同じく、メンバーかどうかを先に見る）
    from app.models.project import Project
    from app.models.task import TaskStatus

    other = TestDataFactory.create_user(name="other", email="other@example.com")
    project = db.session.get(Project, scenario.project_id)
    project.members.append(other)
    db.session.commit()
    task = TestDataFactory.create_task(
        title="By other", project_id=project.id, created_by=other.id
    )
    project.members.remove(other)
    db.session.commit()
    scenario.emails["other"] = other.email
    scenario.login(client, "other")
    client.post("/tasks/bulk-complete", data={"task_ids": [task.id]})
    assert _status(task.id) == TaskStatus.TODO


@pytest.mark.day(22)
def test_bulk_complete_without_selection(client, scenario):
    from app.models.task import TaskStatus

    scenario.login(client, "member")
    response = client.post("/tasks/bulk-complete", data={})
    assert response.status_code == 302
    assert _status(scenario.task_id) == TaskStatus.TODO


@pytest.mark.day(22)
def test_task_list_filters_by_status_and_keyword(client, scenario):
    from app.models.task import TaskStatus

    TestDataFactory.create_task(
        title="Finished one",
        project_id=scenario.project_id,
        created_by=scenario.member_id,
        status=TaskStatus.DONE,
    )
    scenario.login(client, "member")
    html = client.get("/tasks/?status=done").get_data(as_text=True)
    assert "Finished one" in html and "Write report" not in html
    html = client.get("/tasks/?keyword=report").get_data(as_text=True)
    assert "Write report" in html and "Finished one" not in html


@pytest.mark.day(22)
def test_my_tasks_shows_only_assigned(client, scenario):
    TestDataFactory.create_task(
        title="Nobody's", project_id=scenario.project_id, created_by=scenario.member_id
    )
    scenario.login(client, "member")
    response = client.get("/tasks/my_tasks/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Write report" in html and "Nobody's" not in html
