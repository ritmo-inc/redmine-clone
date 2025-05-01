from werkzeug.security import generate_password_hash

from app import db
from app.project.model import Project, ProjectStatus
from app.task.model import Task
from app.user.model import User


def seed_test_data() -> None:
    """テスト用のシードデータを作成する"""
    # 既存データがある場合は作成しない（ユニーク制約違反を防ぐ）
    if User.query.count() > 0:
        return

    # 管理者ユーザーの作成
    admin = User(
        name="admin",
        email="admin@example.com",
        password=generate_password_hash("password"),
        is_admin=True,
        is_active=True,
    )
    db.session.add(admin)

    # 一般ユーザーの作成
    user1 = User(
        name="user1",
        email="user1@example.com",
        password=generate_password_hash("password"),
        is_admin=False,
        is_active=True,
    )
    db.session.add(user1)

    user2 = User(
        name="user2",
        email="user2@example.com",
        password=generate_password_hash("password"),
        is_admin=False,
        is_active=True,
    )
    db.session.add(user2)

    # 一度コミットしてIDを取得
    db.session.commit()

    # プロジェクトの作成
    project1 = Project(
        title="テストプロジェクト1",
        description="これはテスト用のプロジェクト1です",
        status=ProjectStatus.ACTIVE.value,
        created_by=admin.id,
    )
    db.session.add(project1)

    project2 = Project(
        title="テストプロジェクト2",
        description="これはテスト用のプロジェクト2です",
        status=ProjectStatus.ACTIVE.value,
        created_by=user1.id,
    )
    db.session.add(project2)

    # 一度コミットしてIDを取得
    db.session.commit()

    # プロジェクトメンバーの追加
    project1.members.append(admin)
    project1.members.append(user1)
    project2.members.append(user1)
    project2.members.append(user2)

    # タスクの作成
    task1 = Task(
        title="タスク1",
        description="テストタスク1の説明",
        project_id=project1.id,
        status_id="todo",  # open
        priority=2,  # medium
        user_id=user1.id,
        created_by=admin.id,
    )
    db.session.add(task1)

    task2 = Task(
        title="タスク2",
        description="テストタスク2の説明",
        project_id=project1.id,
        status_id="in_progress",
        priority=3,  # high
        user_id=admin.id,
        created_by=admin.id,
    )
    db.session.add(task2)

    task3 = Task(
        title="タスク3",
        description="テストタスク3の説明",
        project_id=project2.id,
        status_id="todo",  # open
        priority=1,  # low
        user_id=user2.id,
        created_by=user1.id,
    )
    db.session.add(task3)

    # 変更をコミット
    db.session.commit()
