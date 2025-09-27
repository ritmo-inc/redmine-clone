import logging

from app import db
from app.models.project import Project
from app.models.task import Task, TaskStatus
from app.models.user import User

logger = logging.getLogger(__name__)


def seed_test_data() -> None:
    """テスト用のシードデータを作成する"""
    # 既存データがある場合は作成しない（ユニーク制約違反を防ぐ）
    if User.query.count() > 0:
        logger.info("シードデータは既に存在します。")
        return

    logger.info("シードデータを作成しています...")

    # 管理者ユーザーの作成
    admin = User()
    admin.name = "admin"
    admin.email = "admin@example.com"
    admin.department = "システム管理部"
    admin.display_name = "管理者"
    admin.is_admin = True
    admin.is_active = True
    # 注意: 本番環境では必ず強力なパスワードを設定し、環境変数から取得してください
    admin.set_password("Admin123!")  # パスワードハッシュ化メソッドを使用
    db.session.add(admin)

    # 一般ユーザーの作成
    user1 = User()
    user1.name = "user1"
    user1.email = "user1@example.com"
    user1.department = "開発部"
    user1.display_name = "田中太郎"
    user1.is_admin = False
    user1.is_active = True
    # 注意: 実際のシステムでは各ユーザーが個別に強力なパスワードを設定します
    user1.set_password("User123!")
    db.session.add(user1)

    user2 = User()
    user2.name = "user2"
    user2.email = "user2@example.com"
    user2.department = "開発部"
    user2.display_name = "佐藤花子"
    user2.is_admin = False
    user2.is_active = True
    # 注意: 実際のシステムでは各ユーザーが個別に強力なパスワードを設定します
    user2.set_password("User123!")
    db.session.add(user2)

    # テスト認証用ユーザーの作成
    test_auth_user = User()
    test_auth_user.name = "authtest"
    test_auth_user.email = "testauth@example.com"
    test_auth_user.department = "テスト部"
    test_auth_user.display_name = "AuthTestUser"
    test_auth_user.is_admin = False
    test_auth_user.is_active = True
    test_auth_user.set_password("testpass123")
    db.session.add(test_auth_user)

    logger.info("ユーザーを作成しました。")

    # 一度コミットしてIDを取得
    db.session.commit()

    # プロジェクトの作成
    project1 = Project()
    project1.name = "テストプロジェクト1"
    project1.description = "これはテスト用のプロジェクト1です"
    project1.status = "active"
    project1.created_by = admin.id
    db.session.add(project1)

    project2 = Project()
    project2.name = "テストプロジェクト2"
    project2.description = "これはテスト用のプロジェクト2です"
    project2.status = "active"
    project2.created_by = user1.id
    db.session.add(project2)

    project3 = Project()
    project3.name = "完了プロジェクト3"
    project3.description = "これは完了済みのテストプロジェクトです"
    project3.status = "completed"
    project3.created_by = admin.id
    db.session.add(project3)

    # 一度コミットしてIDを取得
    db.session.commit()

    # プロジェクトメンバーの追加
    project1.members.append(admin)
    project1.members.append(user1)
    project2.members.append(user1)
    project2.members.append(user2)
    project3.members.append(admin)
    project3.members.append(user1)

    # タスクの作成
    task1 = Task()
    task1.title = "タスク1"
    task1.description = "テストタスク1の説明"
    task1.project_id = project1.id
    task1.status = TaskStatus.TODO
    task1.priority = 2
    task1.user_id = user1.id
    task1.created_by = admin.id
    db.session.add(task1)

    task2 = Task()
    task2.title = "タスク2"
    task2.description = "テストタスク2の説明"
    task2.project_id = project1.id
    task2.status = TaskStatus.IN_PROGRESS
    task2.priority = 3
    task2.user_id = admin.id
    task2.created_by = admin.id
    db.session.add(task2)

    task3 = Task()
    task3.title = "タスク3"
    task3.description = "テストタスク3の説明"
    task3.project_id = project2.id
    task3.status = TaskStatus.TODO
    task3.priority = 1
    task3.user_id = user2.id
    task3.created_by = user1.id
    db.session.add(task3)

    # 変更をコミット
    db.session.commit()

    logger.info("シードデータの作成が完了しました。")
