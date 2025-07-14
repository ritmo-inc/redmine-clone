import os
import sys

from dotenv import load_dotenv

# .env ファイルを読み込む
load_dotenv()

os.environ["SECRET_KEY"] = os.environ.get("SECRET_KEY", "render-deployment-fixed-key")

instance_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "instance")
if not os.path.exists(instance_dir):
    try:
        os.makedirs(instance_dir, exist_ok=True)
        print(f"Created instance directory at {instance_dir}", file=sys.stderr)
    except Exception as e:
        print(f"Warning: Could not create instance directory: {e}", file=sys.stderr)

# Import the create_app function from the app package
from app import create_app  # noqa: E402

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(debug=True, port=port)
