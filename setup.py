"""
セットアップスクリプト - データベースディレクトリとファイルの作成・権限設定
"""

import logging
import sys
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def setup_database_directory() -> bool:
    """データベースディレクトリとファイルの作成・権限設定"""
    root_dir = Path(__file__).parent.absolute()

    instance_dir = root_dir / "instance"

    if not instance_dir.exists():
        try:
            instance_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"Created instance directory at {instance_dir}")
        except Exception as e:
            logger.info(f"Warning: Could not create instance directory: {e}")
            return False

    db_file = instance_dir / "site.db"

    if not db_file.exists():
        try:
            db_file.touch()
            logger.info(f"Created database file at {db_file}")
        except Exception as e:
            logger.info(f"Warning: Could not create database file: {e}")
            return False

    logger.info("Database directory and file setup completed successfully.")
    return True


def setup_env_file() -> bool:
    """環境ファイルのセットアップ"""
    root_dir = Path(__file__).parent.absolute()
    env_example = root_dir / ".env.example"
    env_file = root_dir / ".env"

    if not env_file.exists() and env_example.exists():
        try:
            with open(env_example, "r") as src:
                with open(env_file, "w") as dst:
                    dst.write(src.read())
            logger.info("Created .env file from .env.example")
        except Exception as e:
            logger.info(f"Warning: Could not create .env file: {e}")
            return False

    return True


if __name__ == "__main__":
    db_setup_success = setup_database_directory()

    env_setup_success = setup_env_file()

    if db_setup_success and env_setup_success:
        logger.info("Setup completed successfully.")
        sys.exit(0)
    else:
        logger.info("Setup failed.")
        sys.exit(1)
