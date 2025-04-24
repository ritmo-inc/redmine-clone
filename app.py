import os

from app import create_app

os.environ.setdefault("SECRET_KEY", "render-deployment-default-key-please-change")

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
