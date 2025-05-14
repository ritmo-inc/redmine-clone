from datetime import datetime, timedelta
from random import choice, random, randint
from werkzeug.security import generate_password_hash

from app import db
from app.project.model import Project
from app.task.model import Task
from app.timelog.model import ActivityType, TimeLog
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
        status="active",
        created_by=admin.id,
    )
    db.session.add(project1)

    project2 = Project(
        title="テストプロジェクト2",
        description="これはテスト用のプロジェクト2です",
        status="active",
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

    # タスクをもう少し追加
    task4 = Task(
        title="ドキュメント作成",
        description="プロジェクト1のドキュメントを作成する",
        project_id=project1.id,
        status_id="in_progress",
        priority=2,
        user_id=user1.id,
        created_by=admin.id,
    )
    db.session.add(task4)

    task5 = Task(
        title="バグ修正",
        description="重大なバグの修正",
        project_id=project1.id,
        status_id="todo",
        priority=3,
        user_id=admin.id,
        created_by=admin.id,
    )
    db.session.add(task5)

    task6 = Task(
        title="機能実装",
        description="新機能の実装",
        project_id=project2.id,
        status_id="in_progress",
        priority=2,
        user_id=user2.id,
        created_by=user1.id,
    )
    db.session.add(task6)

    # 変更をコミット
    db.session.commit()

    # タイムログの作成（レポート用サンプルデータ）
    seed_time_logs(admin, user1, user2, [task1, task2, task3, task4, task5, task6])

    # 変更をコミット
    db.session.commit()


def seed_time_logs(admin: User, user1: User, user2: User, tasks: list[Task]) -> None:
    """タイムログのシードデータを作成する"""
    # 今日から過去3ヶ月分のタイムログを作成
    end_date = datetime.now()
    start_date = end_date - timedelta(days=90)

    # 作業時間の分布
    hours_options = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0]

    # 日付ごとにログを作成
    current_date = start_date
    while current_date < end_date:
        # 平日なら作業ログを多めに、週末は少なめに
        is_weekday = current_date.weekday() < 5
        max_logs = randint(2, 5) if is_weekday else randint(0, 2)

        for _ in range(max_logs):
            # ランダムなユーザーとタスクを選択
            user = choice([admin, user1, user2])
            task = choice(tasks)

            # ランダムな作業時間とアクティビティタイプを選択
            hours = choice(hours_options)
            activity_type = choice(list(ActivityType))

            # 当日の任意の時刻を設定
            hour = randint(9, 17)
            minute = choice([0, 15, 30, 45])
            log_time = current_date.replace(hour=hour, minute=minute)

            # タイムログを作成
            time_log = TimeLog(
                task_id=task.id,
                user_id=user.id,
                hours=hours,
                activity_type=activity_type,
                comment=f"{activity_type.label}作業を行いました。",
                started_at=log_time,
            )
            db.session.add(time_log)

        # 翌日へ
        current_date = current_date + timedelta(days=1)


if __name__ == "__main__":
    from app import create_app

    app = create_app()
    with app.app_context():
        seed_test_data()
        print("シードデータが正常に作成されました。")
