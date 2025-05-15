from datetime import datetime, timedelta
from random import choice, randint

from werkzeug.security import generate_password_hash

from app import db
from app.project.model import Project, ProjectMember
from app.task.model import Task
from app.timelog.model import ActivityType, TimeLog
from app.user.model import User


def seed_test_data():
    """テスト用のデータを作成する"""
    # 既存のデータを削除
    TimeLog.query.delete()
    Task.query.delete()
    ProjectMember.query.delete()
    Project.query.delete()
    User.query.delete()

    # 管理者ユーザーを作成
    admin = User(
        name="admin",
        email="admin@example.com",
        password=generate_password_hash("password"),
        role_id=1,
    )
    db.session.add(admin)

    # 一般ユーザーを作成
    user1 = User(
        name="user1",
        email="user1@example.com",
        password=generate_password_hash("password"),
        role_id=2,
    )
    db.session.add(user1)

    user2 = User(
        name="user2",
        email="user2@example.com",
        password=generate_password_hash("password"),
        role_id=2,
    )
    db.session.add(user2)

    # プロジェクトを作成
    project1 = Project(
        title="プロジェクト1",
        description="これはプロジェクト1の説明です。",
        time=0,
        user_id=admin.id,
    )
    db.session.add(project1)

    project2 = Project(
        title="プロジェクト2",
        description="これはプロジェクト2の説明です。",
        time=0,
        user_id=user1.id,
    )
    db.session.add(project2)

    # プロジェクトメンバーを作成
    member1 = ProjectMember(
        project_id=project1.id,
        user_id=admin.id,
    )
    db.session.add(member1)

    member2 = ProjectMember(
        project_id=project1.id,
        user_id=user1.id,
    )
    db.session.add(member2)

    member3 = ProjectMember(
        project_id=project2.id,
        user_id=user1.id,
    )
    db.session.add(member3)

    member4 = ProjectMember(
        project_id=project2.id,
        user_id=user2.id,
    )
    db.session.add(member4)

    # タスクを作成
    task1 = Task(
        title="タスク1",
        description="プロジェクト1のタスク1",
        project_id=project1.id,
        status_id="todo",
        priority_id=1,
        user_id=admin.id,
    )
    db.session.add(task1)

    task2 = Task(
        title="タスク2",
        description="プロジェクト1のタスク2",
        project_id=project1.id,
        status_id="in_progress",
        priority_id=2,
        user_id=user1.id,
    )
    db.session.add(task2)

    task3 = Task(
        title="タスク3",
        description="プロジェクト2のタスク1",
        project_id=project2.id,
        status_id="done",
        priority_id=3,
        user_id=user2.id,
    )
    db.session.add(task3)

    task4 = Task(
        title="ドキュメント作成",
        description="プロジェクト1のドキュメントを作成する",
        project_id=project1.id,
        status_id="in_progress",
        priority_id=2,
        user_id=user1.id,
    )
    db.session.add(task4)

    task5 = Task(
        title="バグ修正",
        description="重大なバグの修正",
        project_id=project1.id,
        status_id="todo",
        priority_id=3,
        user_id=admin.id,
    )
    db.session.add(task5)

    task6 = Task(
        title="新機能実装",
        description="新機能の実装",
        project_id=project2.id,
        status_id="in_progress",
        priority_id=2,
        user_id=user2.id,
    )
    db.session.add(task6)

    # 現在の日時を取得
    now = datetime.now()
    
    # 今日の作業ログを作成
    for i in range(10):
        task_id = choice([task1.id, task2.id, task3.id, task4.id, task5.id, task6.id])
        user_id = choice([admin.id, user1.id, user2.id])
        hours = round(randint(1, 8) / 2, 1)  # 0.5〜4.0時間
        activity = choice(list(ActivityType))
        
        # 今日の作業ログ
        time_log = TimeLog(
            task_id=task_id,
            user_id=user_id,
            hours=hours,
            comment=f"作業内容 {i+1}",
            activity_type=activity,
            started_at=now - timedelta(hours=randint(0, 8)),
        )
        db.session.add(time_log)
        
        # 昨日の作業ログ
        time_log_yesterday = TimeLog(
            task_id=task_id,
            user_id=user_id,
            hours=hours,
            comment=f"昨日の作業 {i+1}",
            activity_type=activity,
            started_at=now - timedelta(days=1, hours=randint(0, 8)),
        )
        db.session.add(time_log_yesterday)
        
        # 先週の作業ログ
        time_log_last_week = TimeLog(
            task_id=task_id,
            user_id=user_id,
            hours=hours,
            comment=f"先週の作業 {i+1}",
            activity_type=activity,
            started_at=now - timedelta(days=7, hours=randint(0, 8)),
        )
        db.session.add(time_log_last_week)

    db.session.commit()
