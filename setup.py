"""
セットアップスクリプト - データベースディレクトリとファイルの作成・権限設定
"""
import os
import sys
from pathlib import Path


def setup_database_directory():
    """データベースディレクトリとファイルの作成・権限設定"""
    root_dir = Path(__file__).parent.absolute()
    
    instance_dir = root_dir / "instance"
    
    if not instance_dir.exists():
        try:
            instance_dir.mkdir(parents=True, exist_ok=True)
            print(f"Created instance directory at {instance_dir}", file=sys.stderr)
        except Exception as e:
            print(f"Warning: Could not create instance directory: {e}", file=sys.stderr)
            return False
    
    db_file = instance_dir / "site.db"
    
    if not db_file.exists():
        try:
            db_file.touch()
            print(f"Created database file at {db_file}", file=sys.stderr)
        except Exception as e:
            print(f"Warning: Could not create database file: {e}", file=sys.stderr)
            return False
    
    print("Database directory and file setup completed successfully.", file=sys.stderr)
    return True


def setup_env_file():
    """環境ファイルのセットアップ"""
    root_dir = Path(__file__).parent.absolute()
    env_example = root_dir / ".env.example"
    env_file = root_dir / ".env"
    
    if not env_file.exists() and env_example.exists():
        try:
            with open(env_example, "r") as src:
                with open(env_file, "w") as dst:
                    dst.write(src.read())
            print(f"Created .env file from .env.example", file=sys.stderr)
        except Exception as e:
            print(f"Warning: Could not create .env file: {e}", file=sys.stderr)
            return False
    
    return True


if __name__ == "__main__":
    db_setup_success = setup_database_directory()
    
    env_setup_success = setup_env_file()
    
    if db_setup_success and env_setup_success:
        print("Setup completed successfully.", file=sys.stderr)
        sys.exit(0)
    else:
        print("Setup failed.", file=sys.stderr)
        sys.exit(1)
