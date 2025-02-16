"""Database seeding script"""

import os
import sys
from datetime import datetime, timedelta

import click
from flask.cli import with_appcontext
from werkzeug.security import generate_password_hash

from app import create_app, db
from app.project.model import Project
from app.task.model import Task, TaskPriority, TaskStatus
from app.timelog.model import ActivityType, TimeLog
from app.user.model import User


def seed_test_data():
    """テスト環境用のシードデータを作成"""
    create_users()
    create_projects()
    create_tasks()
    create_timelogs()


@click.command("seed-db")
@with_appcontext
def seed_command():
    """データベースにシードデータを投入するコマンド"""
    try:
        seed_test_data()
        click.echo("データベースのシードが完了しました。")
    except Exception as e:
        click.echo(f"エラーが発生しました: {e}", err=True)
        sys.exit(1)


def create_users():
    """ユーザーデータの作成"""
    users_data = [
        {
            "name": "管理者",
            "email": "admin@example.com",
            "password": "password",
            "department": "管理部",
            "is_admin": True,
        },
        {
            "name": "山田 太郎",
            "email": "user1@example.com",
            "password": "password",
            "department": "開発部",
        },
        {
            "name": "鈴木 花子",
            "email": "user2@example.com",
            "password": "password",
            "department": "デザイン部",
        },
    ]

    for data in users_data:
        password = data.pop("password")
        user = User(**data, password_hash=generate_password_hash(password))
        db.session.add(user)

    db.session.commit()
    click.echo("ユーザーデータを作成しました。")


def create_projects():
    """プロジェクトデータの作成"""
    admin = User.query.filter_by(email="admin@example.com").first()
    user1 = User.query.filter_by(email="user1@example.com").first()
    user2 = User.query.filter_by(email="user2@example.com").first()

    projects_data = [
        {
            "title": "顧客管理システムリニューアル",
            "description": "既存の顧客管理システムを最新技術でリニューアル。\n- Python/Flask によるバックエンド刷新\n- レスポンシブデザインの適用\n- セキュリティ強化",
            "status": "active",
            "start_date": datetime.now(),
            "end_date": datetime.now() + timedelta(days=90),
            "members": [admin, user1],
        },
        {
            "title": "社内ポータルサイト開発",
            "description": "従業員向け情報共有ポータルの新規開発。\n- 部署別の情報管理\n- 社内文書管理機能\n- 勤怠管理連携",
            "status": "active",
            "start_date": datetime.now() + timedelta(days=7),
            "end_date": datetime.now() + timedelta(days=60),
            "members": [admin, user2],
        },
        {
            "title": "モバイルアプリUI改善",
            "description": "既存アプリのユーザビリティ向上プロジェクト。\n- UIの刷新\n- アクセシビリティ対応\n- パフォーマンス改善",
            "status": "active",
            "start_date": datetime.now() - timedelta(days=30),
            "end_date": datetime.now() + timedelta(days=15),
            "members": [user2],
        },
    ]

    for data in projects_data:
        members = data.pop("members")
        project = Project(**data)
        project.members.extend(members)
        db.session.add(project)

    db.session.commit()
    click.echo("プロジェクトデータを作成しました。")


def create_tasks():
    """タスクデータの作成"""
    admin = User.query.filter_by(email="admin@example.com").first()
    user1 = User.query.filter_by(email="user1@example.com").first()
    user2 = User.query.filter_by(email="user2@example.com").first()

    project1 = Project.query.filter_by(title="顧客管理システムリニューアル").first()
    project2 = Project.query.filter_by(title="社内ポータルサイト開発").first()
    project3 = Project.query.filter_by(title="モバイルアプリUI改善").first()

    tasks_data = [
        {
            "title": "要件定義ドキュメント作成",
            "content": "現行システムの課題分析と新システムの要件定義をまとめる",
            "status_id": TaskStatus.COMPLETED.value,
            "priority_id": TaskPriority.HIGH.value,
            "project": project1,
            "user": admin,
            "due_at": datetime.now() + timedelta(days=7),
            "progress": 100,
            "time": 480,
        },
        {
            "title": "データベース設計",
            "content": "新システムのER図作成とテーブル定義書の作成",
            "status_id": TaskStatus.IN_PROGRESS.value,
            "priority_id": TaskPriority.HIGH.value,
            "project": project1,
            "user": user1,
            "due_at": datetime.now() + timedelta(days=14),
            "progress": 60,
            "time": 180,
        },
        {
            "title": "ワイヤーフレーム作成",
            "content": "各画面のワイヤーフレームをFigmaで作成",
            "status_id": TaskStatus.IN_PROGRESS.value,
            "priority_id": TaskPriority.MEDIUM.value,
            "project": project2,
            "user": user2,
            "due_at": datetime.now() + timedelta(days=5),
            "progress": 40,
            "time": 240,
        },
        {
            "title": "アクセシビリティ監査",
            "content": "WCAG 2.1ガイドラインに基づく現状分析",
            "status_id": TaskStatus.NOT_STARTED.value,
            "priority_id": TaskPriority.HIGH.value,
            "project": project3,
            "user": user2,
            "due_at": datetime.now() + timedelta(days=7),
            "progress": 0,
            "time": 0,
        },
    ]

    for data in tasks_data:
        task = Task(**data)
        db.session.add(task)

    db.session.commit()
    click.echo("タスクデータを作成しました。")


def create_timelogs():
    """タイムログデータの作成"""
    tasks = Task.query.all()
    for task in tasks:
        if task.time > 0:
            timelog = TimeLog(
                task_id=task.id,
                user_id=task.user_id,
                hours=task.time / 60,  # 分から時間に変換
                activity_type=ActivityType.DEVELOPMENT,
                comment=f"{task.title}の作業",
                started_at=datetime.now() - timedelta(days=1),
            )
            db.session.add(timelog)

    db.session.commit()
    click.echo("タイムログデータを作成しました。")


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        # データベースの初期化
        db.drop_all()
        db.create_all()

        # シードデータの投入
        seed_test_data()
