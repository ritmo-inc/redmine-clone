import os

os.environ["SECRET_KEY"] = os.environ.get("SECRET_KEY", "render-deployment-fixed-key")

from app import create_app  # noqa: E402

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
