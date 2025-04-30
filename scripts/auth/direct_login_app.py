"""Minimal standalone login app to test database connection and authentication"""

import os
import sys
from datetime import datetime

import click
from flask import Flask, flash, redirect, render_template, request, session, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

app = Flask(
    __name__,
    template_folder=os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "app",
        "templates",
    ),
)
app.config["SECRET_KEY"] = "dev-key-for-testing"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///simple.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "connect_args": {"check_same_thread": False},
}

db = SQLAlchemy(app)
csrf = CSRFProtect(app)


class User(db.Model):
    __tablename__ = "user"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    department = db.Column(db.String(100))
    is_admin = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)


@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("home"))
    return redirect(url_for("login"))


@app.route("/home")
def home():
    if "user_id" not in session:
        flash("ログインしてください。", "warning")
        return redirect(url_for("login"))

    user = User.query.get(session["user_id"])
    if not user:
        session.clear()
        flash("ユーザーが見つかりません。再度ログインしてください。", "danger")
        return redirect(url_for("login"))

    return f"<h1>ようこそ、{user.name}さん！</h1><p>ログインに成功しました。</p><a href='/logout'>ログアウト</a>"


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("home"))

    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")

        app.logger.info(f"Login attempt for email: {email}")

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            session["user_id"] = user.id
            session["user_name"] = user.name
            session["user_email"] = user.email

            app.logger.info(f"Login successful for user: {user.id}")
            flash("ログインしました。", "success")
            return redirect(url_for("home"))

        app.logger.warning(f"Login failed for email: {email}")
        flash(
            "ログインに失敗しました。メールアドレスまたはパスワードが正しくありません。",
            "danger",
        )

    return render_template("direct_login.html", title="ログイン")


@app.route("/logout")
def logout():
    session.clear()
    flash("ログアウトしました。", "info")
    return redirect(url_for("login"))


@app.route("/init-db")
def init_db():
    """Initialize the database with test data"""
    db.create_all()

    admin = User.query.filter_by(email="admin@example.com").first()

    if not admin:
        admin = User(
            name="Admin User",
            email="admin@example.com",
            password=generate_password_hash("admin123"),
            is_admin=True,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )
        db.session.add(admin)

        user = User(
            name="Test User",
            email="user1@example.com",
            password=generate_password_hash("password"),
            is_admin=False,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )
        db.session.add(user)

        db.session.commit()
        return "Database initialized with admin and test users"

    return "Admin user already exists"


@app.route("/check-db")
def check_db():
    """Check database connection and users"""
    try:
        users = User.query.all()
        result = "<h1>Database Check</h1>"
        result += f"<p>Found {len(users)} users:</p><ul>"

        for user in users:
            result += f"<li>ID: {user.id}, Name: {user.name}, Email: {user.email}, Admin: {user.is_admin}</li>"

        result += "</ul>"
        return result
    except Exception as e:
        return f"<h1>Database Error</h1><p>Error: {str(e)}</p><p>Error type: {type(e).__name__}</p>"


@click.command()
@click.option("--host", default="127.0.0.1", help="The host to bind to.")
@click.option("--port", default=5001, help="The port to bind to.")
def run(host, port):
    """Run the application"""
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "simple.db")
    if not os.path.exists(db_path):
        with open(db_path, "w"):
            pass
        os.chmod(db_path, 0o777)  # rwxrwxrwx
    else:
        os.chmod(db_path, 0o777)  # rwxrwxrwx

    print(f"Database path: {db_path}")
    print(f"Database exists: {os.path.exists(db_path)}")
    print(f"Database permissions: {oct(os.stat(db_path).st_mode)[-3:]}")

    app.run(host=host, port=port, debug=True)


if __name__ == "__main__":
    run()
