import os

if not os.environ.get("SECRET_KEY"):
    os.environ["SECRET_KEY"] = "render-deployment-fixed-key"

from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
