import os
import sys

from dotenv import load_dotenv

# .envファイルを読み込む
load_dotenv()

os.environ["SECRET_KEY"] = os.environ.get("SECRET_KEY", "render-deployment-fixed-key")

instance_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "instance")
if not os.path.exists(instance_dir):
    try:
        os.makedirs(instance_dir, exist_ok=True)
        print(f"Created instance directory at {instance_dir}", file=sys.stderr)
    except Exception as e:
        print(f"Warning: Could not create instance directory: {e}", file=sys.stderr)

# データベースファイルのパスを設定
db_path = os.path.join(instance_dir, "site.db")
if not os.path.exists(db_path):
    try:
        with open(db_path, "w") as f:
            pass
        os.chmod(db_path, 0o666)
        print(f"Created database file at {db_path}", file=sys.stderr)
    except Exception as e:
        print(f"Warning: Could not create database file: {e}", file=sys.stderr)

from app import create_app  # noqa: E402

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
