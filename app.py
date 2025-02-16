import os

from app import create_app
from app.cache import CacheMiddleware
from app.errors import ErrorHandler
from app.security import SecurityMiddleware

app = create_app()
cache = CacheMiddleware(app)
security = SecurityMiddleware(app)
error_handler = ErrorHandler(app)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
