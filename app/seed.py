import os
import sys
from datetime import datetime, timedelta

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from werkzeug.security import generate_password_hash

from app import create_app, db
from app.project.model import Project
from app.task.model import Task
from app.user.model import User

app = create_app()

with app.app_context():
    db.create_all()
    if not User.query.filter_by(name="admin").first():
        admin = User(
            name="admin",
            email="admin@example.com",
            password=generate_password_hash("password"),
            is_admin=True,
        )
        db.session.add(admin)
        db.session.commit()
        print("Admin user created.")
    else:
        print("Admin user already exists.")

    if not User.query.filter_by(name="user").first():
        user = User(
            name="user",
            email="user@example.com",
            password=generate_password_hash("password"),
            is_admin=False,
        )
        db.session.add(user)
        db.session.commit()
        print("Regular user created.")
    else:
        print("Regular user already exists.")

    projects_data = [
        {
            "title": "Webアプリケーション開発",
            "description": "新規顧客管理システムの開発",
        },
        {
            "title": "モバイルアプリ開発",
            "description": "iOSアプリのアップデート",
        },
        {
            "title": "インフラ整備",
            "description": "サーバー環境の最適化",
        },
        {
            "title": "セキュリティ監査",
            "description": "システム全体のセキュリティチェック",
        },
        {
            "title": "デザインリニューアル",
            "description": "ウェブサイトのUI/UX改善",
        },
    ]

    for project_data in projects_data:
        if not Project.query.filter_by(title=project_data["title"]).first():
            project = Project(**project_data)
            db.session.add(project)
    db.session.commit()
    print("Projects created.")

    admin = User.query.filter_by(name="admin").first()
    user = User.query.filter_by(name="user").first()
    projects = Project.query.all()

    tasks_data = [
        {
            "title": "データベース設計",
            "content": "ER図の作成とテーブル定義",
            "status_id": Task.STATUS_IN_PROGRESS,
            "priority_id": Task.PRIORITY_HIGH,
            "project_id": projects[0].id,
            "user_id": admin.id,
            "due_at": datetime.utcnow() + timedelta(days=7),
            "time": 120,
            "start_date": datetime.utcnow(),
            "end_date": datetime.utcnow() + timedelta(days=5),
        },
        {
            "title": "APIエンドポイント実装",
            "content": "RESTful APIの実装",
            "status_id": Task.STATUS_NOT_STARTED,
            "priority_id": Task.PRIORITY_MEDIUM,
            "project_id": projects[0].id,
            "user_id": user.id,
            "due_at": datetime.utcnow() + timedelta(days=14),
            "time": 0,
            "start_date": datetime.utcnow(),
            "end_date": datetime.utcnow() + timedelta(days=10),
        },
        {
            "title": "UIデザイン作成",
            "content": "モックアップデザインの作成",
            "status_id": Task.STATUS_COMPLETED,
            "priority_id": Task.PRIORITY_MEDIUM,
            "project_id": projects[4].id,
            "user_id": admin.id,
            "due_at": datetime.utcnow() + timedelta(days=-1),
            "time": 180,
            "start_date": datetime.utcnow(),
            "end_date": datetime.utcnow() + timedelta(days=7),
        },
        {
            "title": "セキュリティテスト",
            "content": "脆弱性診断の実施",
            "status_id": Task.STATUS_WAITING,
            "priority_id": Task.PRIORITY_HIGH,
            "project_id": projects[3].id,
            "user_id": user.id,
            "due_at": datetime.utcnow() + timedelta(days=5),
            "time": 60,
            "start_date": datetime.utcnow(),
            "end_date": datetime.utcnow() + timedelta(days=5),
        },
        {
            "title": "サーバー構築",
            "content": "本番環境のサーバーセットアップ",
            "status_id": Task.STATUS_NOT_STARTED,
            "priority_id": Task.PRIORITY_LOW,
            "project_id": projects[2].id,
            "user_id": admin.id,
            "due_at": datetime.utcnow() + timedelta(days=21),
            "time": 0,
            "start_date": datetime.utcnow(),
            "end_date": datetime.utcnow() + timedelta(days=10),
        },
    ]

    for task_data in tasks_data:
        if not Task.query.filter_by(title=task_data["title"]).first():
            task = Task(**task_data)
            db.session.add(task)
    db.session.commit()
    print("Tasks created.")
