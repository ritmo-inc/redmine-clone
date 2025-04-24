import os

from app import create_app

if os.environ.get("FLASK_ENV") == "development" and not os.environ.get("SECRET_KEY"):
    os.environ["SECRET_KEY"] = "dev-key"

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
