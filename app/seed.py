import os
import sys
from datetime import datetime, timedelta

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app, db
from app.project.model import Project
from app.task.model import Task, TaskPriority, TaskStatus
from app.user.model import User

app = create_app()


def seed_database():
    # データベースをクリア
    db.drop_all()
    db.create_all()

    # 管理者ユーザーの作成
    admin = User(
        name="Admin User", email="admin@example.com", is_admin=True, is_active=True
    )
    admin.set_password("password")

    # 一般ユーザーの作成
    user1 = User(
        name="Test User 1", email="user1@example.com", is_admin=False, is_active=True
    )
    user1.set_password("password")

    user2 = User(
        name="Test User 2", email="user2@example.com", is_admin=False, is_active=True
    )
    user2.set_password("password")

    # ユーザーの保存
    db.session.add(admin)
    db.session.add(user1)
    db.session.add(user2)
    db.session.commit()

    # プロジェクトの作成
    projects_data = [
        {
            "title": "Webアプリケーション開発",
            "description": "新規顧客管理システムの開発",
            "status": "active",
            "start_date": datetime.now(),
            "end_date": datetime.now() + timedelta(days=30),
        },
        {
            "title": "モバイルアプリ開発",
            "description": "iOSアプリのアップデート",
            "status": "active",
            "start_date": datetime.now(),
            "end_date": datetime.now() + timedelta(days=60),
        },
        {
            "title": "インフラ整備",
            "description": "サーバー環境の最適化",
            "status": "active",
            "start_date": datetime.now(),
            "end_date": datetime.now() + timedelta(days=90),
        },
        {
            "title": "セキュリティ監査",
            "description": "システム全体のセキュリティチェック",
            "status": "active",
            "start_date": datetime.now(),
            "end_date": datetime.now() + timedelta(days=45),
        },
        {
            "title": "デザインリニューアル",
            "description": "ウェブサイトのUI/UX改善",
            "status": "completed",
            "start_date": datetime.now(),
            "end_date": datetime.now() + timedelta(days=15),
        },
    ]

    projects = []
    for project_data in projects_data:
        project = Project(**project_data)
        # プロジェクトメンバーの追加
        project.members.append(admin)
        if project.title in ["Webアプリケーション開発", "モバイルアプリ開発"]:
            project.members.append(user1)
        if project.title in ["インフラ整備", "セキュリティ監査"]:
            project.members.append(user2)
        projects.append(project)
        db.session.add(project)
    db.session.commit()

    # タスクの作成
    tasks_data = [
        {
            "title": "データベース設計",
            "content": "ER図の作成とテーブル定義",
            "status_id": TaskStatus.IN_PROGRESS.value,
            "priority_id": TaskPriority.HIGH.value,
            "project": projects[0],
            "user": admin,
            "due_at": datetime.now() + timedelta(days=7),
            "time": 120,
        },
        {
            "title": "APIエンドポイント実装",
            "content": "RESTful APIの実装",
            "status_id": TaskStatus.NOT_STARTED.value,
            "priority_id": TaskPriority.MEDIUM.value,
            "project": projects[0],
            "user": user1,
            "due_at": datetime.now() + timedelta(days=14),
            "time": 0,
        },
        {
            "title": "UIデザイン作成",
            "content": "モックアップデザインの作成",
            "status_id": TaskStatus.COMPLETED.value,
            "priority_id": TaskPriority.MEDIUM.value,
            "project": projects[4],
            "user": admin,
            "due_at": datetime.now() + timedelta(days=-1),
            "time": 180,
        },
        {
            "title": "セキュリティテスト",
            "content": "脆弱性診断の実施",
            "status_id": TaskStatus.WAITING.value,
            "priority_id": TaskPriority.HIGH.value,
            "project": projects[3],
            "user": user2,
            "due_at": datetime.now() + timedelta(days=5),
            "time": 60,
        },
        {
            "title": "サーバー構築",
            "content": "本番環境のサーバーセットアップ",
            "status_id": TaskStatus.NOT_STARTED.value,
            "priority_id": TaskPriority.LOW.value,
            "project": projects[2],
            "user": admin,
            "due_at": datetime.now() + timedelta(days=21),
            "time": 0,
        },
    ]

    for task_data in tasks_data:
        task = Task(**task_data)
        db.session.add(task)
    db.session.commit()


if __name__ == "__main__":
    with app.app_context():
        seed_database()
