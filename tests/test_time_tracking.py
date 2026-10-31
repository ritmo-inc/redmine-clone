"""作業時間（タイマー・クイック記録・時間入力）のテスト。time_spent は分で持つ"""

from datetime import datetime, timedelta

import pytest

from app import db
from tests.conftest import TestDataFactory


def _task(task_id):
    from app.models.task import Task

    db.session.expire_all()
    return db.session.get(Task, task_id)


@pytest.mark.day(26)
def test_owner_sees_timer_on_task_detail(client, scenario):
    # 修正前は、自分のタスクの詳細が未定義の task.start_task で 500 になっていた
    scenario.login(client, "member")
    response = client.get(f"/tasks/{scenario.task_id}/")
    assert response.status_code == 200
    assert f"/tasks/{scenario.task_id}/start" in response.get_data(as_text=True)


@pytest.mark.day(26)
def test_start_and_stop_timer_adds_elapsed_minutes(client, scenario):
    from app.models.task import TaskStatus

    scenario.login(client, "member")
    client.post(f"/tasks/{scenario.task_id}/start")
    task = _task(scenario.task_id)
    assert task.start_at is not None
    assert task.status == TaskStatus.IN_PROGRESS

    # 開始を25分前にずらしてから止める
    task.start_at = datetime.utcnow() - timedelta(minutes=25)
    db.session.commit()
    client.post(f"/tasks/{scenario.task_id}/stop")
    task = _task(scenario.task_id)
    assert task.start_at is None
    assert task.time_spent == 25
    assert "0:25" in client.get(f"/tasks/{scenario.task_id}/").get_data(as_text=True)


@pytest.mark.day(26)
def test_starting_timer_stops_my_other_running_timer(client, scenario):
    other = TestDataFactory.create_task(
        title="Other", project_id=scenario.project_id, created_by=scenario.member_id
    )
    other.assignee_id = scenario.member_id
    other.start_at = datetime.utcnow() - timedelta(minutes=10)
    db.session.commit()

    scenario.login(client, "member")
    client.post(f"/tasks/{scenario.task_id}/start")
    other = _task(other.id)
    assert other.start_at is None
    assert other.time_spent == 10  # 止めた分は記録される
    assert _task(scenario.task_id).start_at is not None


@pytest.mark.day(26)
def test_outsider_cannot_start_timer(client, scenario):
    scenario.login(client, "outsider")
    client.post(f"/tasks/{scenario.task_id}/start")
    assert _task(scenario.task_id).start_at is None


@pytest.mark.day(26)
def test_quick_time_adds_minutes(client, scenario):
    scenario.login(client, "member")
    response = client.post(
        f"/tasks/{scenario.task_id}/quick-time", data={"minutes": 30}
    )
    assert response.status_code == 302
    client.post(f"/tasks/{scenario.task_id}/quick-time", data={"minutes": 60})
    assert _task(scenario.task_id).time_spent == 90


@pytest.mark.day(26)
@pytest.mark.parametrize("minutes", ["0", "-5", "1441", "abc"])
def test_quick_time_rejects_invalid_minutes(client, scenario, minutes):
    scenario.login(client, "member")
    client.post(f"/tasks/{scenario.task_id}/quick-time", data={"minutes": minutes})
    assert _task(scenario.task_id).time_spent == 0


@pytest.mark.day(26)
def test_time_tracking_form_converts_hours_to_minutes(client, scenario):
    scenario.login(client, "member")
    assert client.get(f"/tasks/{scenario.task_id}/time-tracking").status_code == 200
    client.post(f"/tasks/{scenario.task_id}/time-tracking", data={"hours": "1.5"})
    assert _task(scenario.task_id).time_spent == 90
    client.post(f"/tasks/{scenario.task_id}/time-tracking", data={"quick_time": "0.5"})
    assert _task(scenario.task_id).time_spent == 120
