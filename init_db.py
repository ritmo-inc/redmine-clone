#!/usr/bin/env python3
"""
データベース初期化スクリプト
"""
import logging
import os
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app  # noqa: E402
from app.models import db  # noqa: E402


def init_database() -> None:
    """データベースを初期化する"""
    try:
        logger.info("Starting database initialization...")
        app = create_app()

        with app.app_context():
            logger.info("Creating database...")

            # 絶対パスでデータベースURIを設定
            db_file_path = os.path.join(app.instance_path, "site.db")
            absolute_db_uri = f"sqlite:///{db_file_path}"
            app.config["SQLALCHEMY_DATABASE_URI"] = absolute_db_uri
            logger.info(f"Database URI: {absolute_db_uri}")

            # インスタンスディレクトリを確認・作成
            if not os.path.exists(app.instance_path):
                os.makedirs(app.instance_path, exist_ok=True)
                logger.info(f"Created instance directory: {app.instance_path}")
            else:
                logger.info(f"Instance directory exists: {app.instance_path}")

            # データベースファイルを手動で作成
            if not os.path.exists(db_file_path):
                # 空のデータベースファイルを作成
                open(db_file_path, "a").close()
                logger.info(f"Created empty database file: {db_file_path}")

            # データベーステーブルを作成
            db.create_all()
            logger.info("Database tables created successfully!")

            # ファイルサイズを確認
            if os.path.exists(db_file_path):
                file_size = os.path.getsize(db_file_path)
                logger.info(f"Database file size: {file_size} bytes")
            else:
                logger.info("Warning: Database file not found")

    except Exception as e:
        logger.info(f"Error during database initialization: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    init_database()
    logger.info("Database initialization completed!")
