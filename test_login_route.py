"""
Script to add a test login route to the Flask application.
"""

from typing import Union

from flask import flash, redirect, url_for
from flask_login import login_user
from werkzeug.wrappers.response import Response

from app import create_app
from app.user.model import User

config = {
    "SQLALCHEMY_DATABASE_URI": "sqlite:////home/ubuntu/.local/share/flask-app/site.db",
    "SECRET_KEY": "test-secret-key",
    "TESTING": True,
    "WTF_CSRF_ENABLED": False,
}

app = create_app(config)


@app.route("/test-login-direct")
def test_login_direct() -> Union[Response, str]:
    """直接ログインするテスト用ルート（認証をバイパス）"""
    with app.app_context():
        user = User.query.filter_by(email="user1@example.com").first()

        if user:
            login_user(user, remember=True)
            flash("テストユーザーとしてログインしました。", "success")
            return redirect(url_for("task.list"))
        else:
            return "No test user found. Please run the seed script first."


if __name__ == "__main__":
    app.run(debug=True, port=5001)
