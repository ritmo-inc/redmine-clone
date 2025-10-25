#!/usr/bin/env python3
"""
初期データ投入スクリプト
"""
import logging
import os
import sys

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app, db
from app.models.user import User
from werkzeug.security import generate_password_hash

def seed_users():
    """初期ユーザーデータを投入"""
    app = create_app()

    with app.app_context():
        # 既存ユーザーチェック
        existing_users = User.query.count()
        if existing_users > 0:
            logger.info(f"Users already exist ({existing_users} users). Skipping seed.")
            return

        logger.info("Creating initial users...")

        # 管理者ユーザー
        admin = User(
            name="管理者",
            email="admin@example.com",
            password_hash=generate_password_hash("Admin123!"),
            is_admin=True,
            is_active=True
        )
        db.session.add(admin)
        logger.info(f"Created admin user: {admin.email}")

        # テストユーザー
        test_user = User(
            name="テストユーザー",
            email="test@example.com",
            password_hash=generate_password_hash("Test123!"),
            is_admin=False,
            is_active=True
        )
        db.session.add(test_user)
        logger.info(f"Created test user: {test_user.email}")

        # その他のサンプルユーザー
        users_data = [
            ("田中太郎", "tanaka@example.com", "Password123!"),
            ("佐藤花子", "sato@example.com", "Password123!"),
            ("鈴木一郎", "suzuki@example.com", "Password123!"),
            ("高橋美咲", "takahashi@example.com", "Password123!"),
            ("渡辺健太", "watanabe@example.com", "Password123!"),
            ("伊藤さくら", "ito@example.com", "Password123!"),
            ("山本陽介", "yamamoto@example.com", "Password123!"),
            ("中村優子", "nakamura@example.com", "Password123!"),
            ("小林大輔", "kobayashi@example.com", "Password123!"),
        ]

        for name, email, password in users_data:
            user = User(
                name=name,
                email=email,
                password_hash=generate_password_hash(password),
                is_admin=False,
                is_active=True
            )
            db.session.add(user)
            logger.info(f"Created user: {email}")

        try:
            db.session.commit()
            logger.info(f"Successfully created {User.query.count()} users!")
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error creating users: {e}")
            raise

if __name__ == "__main__":
    seed_users()
    logger.info("Seed data completed!")
