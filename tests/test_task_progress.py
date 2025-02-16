"""Task progress and time tracking tests"""
import pytest
from datetime import datetime, timedelta
from app.task.model import Task, TaskStatus
from app.timelog.model import TimeLog

def test_task_progress_update(auth_client, app):
    """タスクの進捗更新機能のテスト"""
    with app.app_context():
        task = Task(
            title='Progress Test Task',
            user_id=1,
            status_id=TaskStatus.IN_PROGRESS.value
        )
        db.session.add(task)
        db.session.commit()

        response = auth_client.post(
            f'/task/{task.id}/progress',
            data={'progress': 50},
            follow_redirects=True
        )
        assert response.status_code == 200
        assert b'進捗が更新されました' in response.data

        updated_task = Task.query.get(task.id)
        assert updated_task.progress == 50

def test_task_time_tracking(auth_client, app):
    """タスクの時間計測機能のテスト"""
    with app.app_context():
        task = Task(
            title='Time Tracking Test Task',
            user_id=1,
            status_id=TaskStatus.NOT_STARTED.value
        )
        db.session.add(task)
        db.session.commit()

        # タスク開始
        response = auth_client.post(
            f'/task/{task.id}/start',
            follow_redirects=True
        )
        assert response.status_code == 200
        assert b'タスクの時間計測を開始しました' in response.data

        task = Task.query.get(task.id)
        assert task.start_at is not None
        assert task.status_id == TaskStatus.IN_PROGRESS.value

        # 1分待機をシミュレート
        task.start_at = datetime.utcnow() - timedelta(minutes=1)
        db.session.commit()

        # タスク停止
        response = auth_client.post(
            f'/task/{task.id}/stop',
            follow_redirects=True
        )
        assert response.status_code == 200
        assert b'タスクの時間計測を停止しました' in response.data

        task = Task.query.get(task.id)
        assert task.start_at is None
        assert task.time > 0

def test_timelog_creation(auth_client, app):
    """作業ログ記録機能のテスト"""
    with app.app_context():
        task = Task.query.first()
        log_data = {
            'task_id': task.id,
            'hours': 2.5,
            'comment': 'テスト作業',
            'activity_type': 'development'
        }

        response = auth_client.post(
            '/timelog/new',
            data=log_data,
            follow_redirects=True
        )
        assert response.status_code == 200
        assert b'作業ログが記録されました' in response.data

        timelog = TimeLog.query.filter_by(task_id=task.id).first()
        assert timelog is not None
        assert timelog.hours == 2.5
        assert timelog.comment == 'テスト作業'

def test_task_completion(auth_client, app):
    """タスク完了処理のテスト"""
    with app.app_context():
        task = Task(
            title='Completion Test Task',
            user_id=1,
            status_id=TaskStatus.IN_PROGRESS.value,
            progress=80
        )
        db.session.add(task)
        db.session.commit()

        response = auth_client.post(
            f'/task/{task.id}/complete',
            follow_redirects=True
        )
        assert response.status_code == 200
        assert b'タスクが完了としてマークされました' in response.data

        completed_task = Task.query.get(task.id)
        assert completed_task.status_id == TaskStatus.COMPLETED.value
        assert completed_task.progress == 100

def test_task_dependencies(auth_client, app):
    """タスクの依存関係機能のテスト"""
    with app.app_context():
        parent_task = Task(
            title='Parent Task',
            user_id=1,
            status_id=TaskStatus.IN_PROGRESS.value
        )
        db.session.add(parent_task)
        db.session.commit()

        child_task = Task(
            title='Child Task',
            user_id=1,
            status_id=TaskStatus.NOT_STARTED.value,
            parent_id=parent_task.id
        )
        db.session.add(child_task)
        db.session.commit()

        # 親タスクの完了前に子タスクを完了できないことを確認
        response = auth_client.post(
            f'/task/{child_task.id}/complete',
            follow_redirects=True
        )
        assert response.status_code == 200
        assert b'親タスクが完了していないため、このタスクを完了できません' in response.data

        # 親タスクを完了
        auth_client.post(
            f'/task/{parent_task.id}/complete',
            follow_redirects=True
        )

        # 子タスクを完了
        response = auth_client.post(
            f'/task/{child_task.id}/complete',
            follow_redirects=True
        )
        assert response.status_code == 200
        assert b'タスクが完了としてマークされました' in response.data
