"""
Direct login script to bypass authentication for local testing.
Run this script with: python direct_login.py
Then access the application at: http://localhost:5000
"""

from datetime import datetime

from flask import Flask, session
from flask_login import LoginManager, UserMixin, login_user

app = Flask(__name__)
app.config["SECRET_KEY"] = "test-secret-key"
app.config["TESTING"] = True

login_manager = LoginManager(app)


class TempUser(UserMixin):
    def __init__(self) -> None:
        self._id = 1
        self._name = "Test User"
        self._email = "user1@example.com"
        self._is_admin = False
        self._is_active = True
        self._last_login = datetime.utcnow()

    @property
    def id(self) -> int:
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @property
    def email(self) -> str:
        return self._email

    @property
    def is_admin(self) -> bool:
        return self._is_admin

    @property
    def is_active(self) -> bool:
        return self._is_active

    @property
    def last_login(self) -> datetime:
        return self._last_login


@login_manager.user_loader  # type: ignore
def load_user(user_id: str) -> TempUser:
    return TempUser()


@app.route("/")
def index() -> str:
    user = TempUser()
    login_user(user, remember=True)

    session["user_id"] = user.id
    session["user_name"] = user.name
    session["user_email"] = user.email
    session["is_admin"] = user.is_admin

    return """
    <html>
    <head>
        <title>Test Login</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }
            .container { max-width: 800px; margin: 0 auto; }
            h1 { color: #333; }
            .btn {
                display: inline-block;
                background: #007bff;
                color: white;
                padding: 10px 15px;
                text-decoration: none;
                border-radius: 4px;
                margin-top: 20px;
            }
            .info {
                background: #f8f9fa;
                border-left: 4px solid #007bff;
                padding: 15px;
                margin: 20px 0;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Test Login Successful</h1>
            <div class="info">
                <p><strong>User:</strong> Test User (user1@example.com)</p>
                <p><strong>Admin:</strong> No</p>
                <p><strong>Session:</strong> Active</p>
            </div>
            <p>You are now logged in. Access the application using the link below:</p>
            <a href="http://localhost:5000/task" class="btn">Go to Task List</a>
        </div>
    </body>
    </html>
    """


if __name__ == "__main__":
    app.run(debug=True, port=8080)
