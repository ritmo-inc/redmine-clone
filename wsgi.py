import logging
import os

from dotenv import load_dotenv

load_dotenv()

os.environ["SECRET_KEY"] = os.environ.get("SECRET_KEY", "render-deployment-fixed-key")

# ロガー設定
logger = logging.getLogger(__name__)

instance_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "instance")
if not os.path.exists(instance_dir):
    try:
        os.makedirs(instance_dir, exist_ok=True)
        logger.info(f"Created instance directory at {instance_dir}")
    except Exception as e:
        logger.info(f"Warning: Could not create instance directory: {e}")

# Import the create_app function from the app package
from app import create_app  # noqa: E402

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(debug=True, port=port)
