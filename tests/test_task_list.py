from datetime import datetime, timedelta
import pytest
from app.task.model import Task, TaskStatus, TaskPriority

def test_task_list_view(auth_client):
    """タスク一覧ページのテスト"""
    response = auth_client.get('/task')
    assert response.status_code == 200
    assert b'タスク一覧' in response.data

def test_task_list_filtering(auth_client, app):
    """タスク一覧のフィルタリング機能のテスト"""
    with app.app_context():
        # フィルター条件でのテスト
        response = auth_client.get('/task?status=1&project=1&keyword=test')
        assert response.status_code == 200

def test_task_list_sorting(auth_client):
    """タスク一覧のソート機能のテスト"""
    response = auth_client.get('/task?sort=due_at&direction=desc')
    assert response.status_code == 200

def test_task_creation(auth_client, app):
    """タスク作成機能のテスト"""
    task_data = {
        'title': 'Test Task',
        'content': 'Test Content',
        'status_id': TaskStatus.NOT_STARTED.value,
        'priority_id': TaskPriority.MEDIUM.value,
        'project_id': 1,
        'user_id': 1,
        'due_at': (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
    }

    response = auth_client.post('/task/new', data=task_data, follow_redirects=True)
    assert response.status_code == 200
    assert b'タスクが作成されました' in response.data

def test_task_bulk_deletion(auth_client, app):
    """タスクの一括削除機能のテスト"""
    with app.app_context():
        # テスト用のタスクを作成
        task1 = Task(title='Task 1', user_id=1)
        task2 = Task(title='Task 2', user_id=1)
        db.session.add_all([task1, task2])
        db.session.commit()

        task_ids = [task1.id, task2.id]
        response = auth_client.post('/task/delete',
                                  data={'task_ids': task_ids},
                                  follow_redirects=True)

        assert response.status_code == 200
        assert b'件のタスクが削除されました' in response.data

        # タスクが実際に削除されたか確認
        remaining_tasks = Task.query.filter(Task.id.in_(task_ids)).all()
        assert len(remaining_tasks) == 0

def test_task_start_stop(auth_client, app):
    """タスクの開始・停止機能のテスト"""
    with app.app_context():
        # テスト用のタスクを作成
        task = Task(title='Test Task', user_id=1)
        db.session.add(task)
        db.session.commit()

        # タスク開始のテスト
        response = auth_client.post(f'/task/{task.id}/start', follow_redirects=True)
        assert response.status_code == 200
        assert b'タスクの時間計測を開始しました' in response.data

        # データベースで確認
        task = Task.query.get(task.id)
        assert task.start_at is not None

        # タスク停止のテスト
        response = auth_client.post(f'/task/{task.id}/stop', follow_redirects=True)
        assert response.status_code == 200
        assert b'タスクの時間計測を停止しました' in response.data

        # データベースで確認
        task = Task.query.get(task.id)
        assert task.start_at is None
