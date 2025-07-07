#!/usr/bin/env python3
"""
データベース初期化スクリプト
"""
import os
import sys

# プロジェクトルートをパスに追加
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app  # noqa: E402
from app.models import db  # noqa: E402


def init_database() -> None:
    """データベースを初期化する"""
    try:
        print("Starting database initialization...", flush=True)
        app = create_app()
        
        with app.app_context():
            print("Creating database...", flush=True)
            
            # 絶対パスでデータベースURIを設定
            db_file_path = os.path.join(app.instance_path, 'site.db')
            absolute_db_uri = f"sqlite:///{db_file_path}"
            app.config['SQLALCHEMY_DATABASE_URI'] = absolute_db_uri
            print(f"Database URI: {absolute_db_uri}", flush=True)
            
            # インスタンスディレクトリを確認・作成
            if not os.path.exists(app.instance_path):
                os.makedirs(app.instance_path, exist_ok=True)
                print(f"Created instance directory: {app.instance_path}", flush=True)
            else:
                print(f"Instance directory exists: {app.instance_path}", flush=True)
                
            # データベースファイルを手動で作成
            if not os.path.exists(db_file_path):
                # 空のデータベースファイルを作成
                open(db_file_path, 'a').close()
                print(f"Created empty database file: {db_file_path}", flush=True)
            
            # データベーステーブルを作成
            db.create_all()
            print("Database tables created successfully!", flush=True)
            
            # ファイルサイズを確認
            if os.path.exists(db_file_path):
                file_size = os.path.getsize(db_file_path)
                print(f"Database file size: {file_size} bytes", flush=True)
            else:
                print("Warning: Database file not found", flush=True)
                
    except Exception as e:
        print(f"Error during database initialization: {e}", flush=True)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    init_database()
    print("Database initialization completed!", flush=True)
