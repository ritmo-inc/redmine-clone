"""Standalone direct login route for testing database connection"""

import os
import sqlite3

from flask import Flask, flash, redirect, render_template, request, session, url_for
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(
    __name__,
    template_folder=os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "app/templates",
    ),
    static_folder=os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "app/static",
    ),
)
app.config["SECRET_KEY"] = "dev-key-for-testing"
csrf = CSRFProtect(app)


@app.route("/")
def index():
    return redirect(url_for("direct_login"))


@app.route("/direct-login", methods=["GET", "POST"])
def direct_login():
    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        remember = bool(request.form.get("remember"))

        print(f"Login attempt: {email}, {password}, {remember}")

        if email == "admin@example.com" and password == "admin123":
            session["user_id"] = 1
            session["user_name"] = "Admin User"
            session["user_email"] = email
            flash("ログインしました。", "success")
            return redirect(url_for("success"))

        try:
            db_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)), "simple.db"
            )
            print(f"Database path: {db_path}")
            print(f"Database exists: {os.path.exists(db_path)}")

            if not os.path.exists(db_path):
                flash(f"データベースファイルが存在しません: {db_path}", "danger")
                return render_template("direct_login.html", title="直接ログイン")

            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()

            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='user'"
            )
            if not cursor.fetchone():
                flash("ユーザーテーブルがデータベースに存在しません", "danger")
                return render_template("direct_login.html", title="直接ログイン")

            cursor.execute(
                "SELECT id, name, email, password FROM user WHERE email = ?", (email,)
            )
            user = cursor.fetchone()
            conn.close()

            if user and check_password_hash(user[3], password):
                session["user_id"] = user[0]
                session["user_name"] = user[1]
                session["user_email"] = user[2]
                flash("ログインしました。", "success")
                return redirect(url_for("success"))

            flash(
                "ログインに失敗しました。メールアドレスまたはパスワードが正しくありません。",
                "danger",
            )
        except Exception as e:
            flash(f"データベースエラー: {str(e)}", "danger")

    return render_template("direct_login.html", title="直接ログイン")


@app.route("/success")
def success():
    if "user_id" not in session:
        return redirect(url_for("direct_login"))
    return f"""
    <h1>ログイン成功!</h1>
    <p>ユーザー: {session.get('user_name')} ({session.get('user_email')})</p>
    <p><a href="/logout">ログアウト</a></p>
    """


@app.route("/logout")
def logout():
    session.clear()
    flash("ログアウトしました。", "info")
    return redirect(url_for("direct_login"))


@app.route("/create-db")
def create_db():
    """Create a simple database with admin user"""
    try:
        db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "simple.db")

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
        CREATE TABLE IF NOT EXISTS user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            is_admin BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        )

        cursor.execute("SELECT id FROM user WHERE email = ?", ("admin@example.com",))
        admin = cursor.fetchone()

        if not admin:
            cursor.execute(
                "INSERT INTO user (name, email, password, is_admin) VALUES (?, ?, ?, ?)",
                (
                    "Admin User",
                    "admin@example.com",
                    generate_password_hash("admin123"),
                    1,
                ),
            )

            cursor.execute(
                "INSERT INTO user (name, email, password, is_admin) VALUES (?, ?, ?, ?)",
                (
                    "Test User",
                    "user1@example.com",
                    generate_password_hash("password"),
                    0,
                ),
            )

        conn.commit()
        conn.close()

        os.chmod(db_path, 0o777)  # rwxrwxrwx

        return f"""
        <h1>データベース作成完了</h1>
        <p>データベースパス: {db_path}</p>
        <p>データベース存在: {os.path.exists(db_path)}</p>
        <p>データベース権限: {oct(os.stat(db_path).st_mode)[-3:]}</p>
        <p><a href="/check-db">データベース確認</a></p>
        <p><a href="/direct-login">ログインページへ</a></p>
        """
    except Exception as e:
        return f"<h1>データベースエラー</h1><p>エラー: {str(e)}</p><p>エラータイプ: {type(e).__name__}</p>"


@app.route("/check-db")
def check_db():
    """Check database connection and users"""
    try:
        db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "simple.db")

        if not os.path.exists(db_path):
            return f"<h1>データベースエラー</h1><p>データベースファイルが存在しません: {db_path}</p>"

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()

        result = "<h1>データベース確認</h1>"
        result += f"<p>データベースパス: {db_path}</p>"
        result += f"<p>データベース存在: {os.path.exists(db_path)}</p>"
        result += f"<p>データベース権限: {oct(os.stat(db_path).st_mode)[-3:]}</p>"
        result += f"<p>テーブル: {', '.join([t[0] for t in tables])}</p>"

        if any(t[0] == "user" for t in tables):
            cursor.execute("SELECT id, name, email, is_admin FROM user")
            users = cursor.fetchall()

            result += f"<p>{len(users)}人のユーザーが見つかりました:</p><ul>"
            for user in users:
                result += f"<li>ID: {user[0]}, 名前: {user[1]}, メール: {user[2]}, 管理者: {user[3]}</li>"
            result += "</ul>"
        else:
            result += "<p>ユーザーテーブルが見つかりません</p>"

        conn.close()

        result += "<p><a href='/create-db'>データベース作成/リセット</a></p>"
        result += "<p><a href='/direct-login'>ログインページへ</a></p>"

        return result
    except Exception as e:
        return f"<h1>データベースエラー</h1><p>エラー: {str(e)}</p><p>エラータイプ: {type(e).__name__}</p>"


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5003, debug=True)
