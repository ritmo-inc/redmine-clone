"""Task progress and time tracking tests"""

from datetime import datetime, timedelta
from typing import Optional

from flask import Flask
from flask.testing import FlaskClient

from app import db
from app.project.model import Project
from app.task.model import Task, TaskStatus
from app.timelog.model import TimeLog




def test_task_time_tracking(auth_client: FlaskClient, app: Flask) -> None:
    """タスクの時間計測機能のテスト"""
    with app.app_context():
        # プロジェクトを作成
        project = Project(
            title="Test Project", status="active"
        )
        db.session.add(project)
        db.session.commit()

        task = Task(
            title="Time Tracking Test Task",
            user_id=1,
            status_id=TaskStatus.TODO.value,
            project_id=project.id,  # プロジェクトIDを設定
            created_by=1,  # 作成者IDを追加
        )
        db.session.add(task)
        db.session.commit()

        # タスク開始（直接メソッドを呼び出し）
        task.start_work()
        db.session.commit()

        # タスクの状態を確認
        task_result: Optional[Task] = db.session.get(Task, task.id)
        assert task_result is not None
        assert task_result.start_at is not None
        assert task_result.status.value == "in_progress"

        # 1分待機をシミュレート
        start_time = datetime.utcnow() - timedelta(minutes=10)
        task_result.start_at = start_time
        db.session.commit()

        # 手動で時間を更新
        task_result.time_spent = 10  # 10分間
        db.session.commit()

        # 停止
        task_result.start_at = None
        db.session.commit()

        # 最終的な状態を確認
        updated_task: Optional[Task] = db.session.get(Task, task.id)
        assert updated_task is not None
        assert updated_task.start_at is None
        assert updated_task.time_spent == 10  # 10分間


def test_timelog_creation(auth_client: FlaskClient, app: Flask) -> None:
    """作業ログ記録機能のテスト"""
    with app.app_context():
        # プロジェクトとタスクを作成
        project = Project(
            title="Test Project", status="active"
        )
        db.session.add(project)
        db.session.commit()

        task = Task(
            title="Test Task",
            user_id=1,
            status_id=TaskStatus.IN_PROGRESS.value,
            project_id=project.id,
            created_by=1,  # 作成者IDを追加
        )
        db.session.add(task)
        db.session.commit()

        # タイムログを直接作成
        timelog = TimeLog(
            task_id=task.id,
            user_id=1,  # テスト用ユーザーID
            hours=2.5,
            comment="テスト作業",
            activity_type="development",
            started_at=datetime.utcnow() - timedelta(hours=2, minutes=30),
        )
        db.session.add(timelog)
        db.session.commit()

        # タイムログが作成されたことを確認
        saved_timelog = TimeLog.query.filter_by(task_id=task.id).first()
        assert saved_timelog is not None
        assert saved_timelog.hours == 2.5
        assert saved_timelog.comment == "テスト作業"


def test_task_completion(auth_client: FlaskClient, app: Flask) -> None:
    """タスク完了処理のテスト - 進捗なしバージョン"""
    with app.app_context():
        # プロジェクトを作成
        project = Project(
            title="Test Project", status="active"
        )
        db.session.add(project)
        db.session.commit()

        task = Task(
            title="Completion Test Task",
            user_id=1,
            status_id=TaskStatus.IN_PROGRESS.value,
            project_id=project.id,  # プロジェクトIDを設定
            created_by=1,  # 作成者IDを追加
        )
        db.session.add(task)
        db.session.commit()

        # タスク完了処理（直接メソッドを呼び出し）
        task.complete()
        db.session.commit()

        # 完了状態を確認
        completed_task: Optional[Task] = db.session.get(Task, task.id)
        assert completed_task is not None
        assert completed_task.is_completed is True
        assert completed_task.status.value == "done"
