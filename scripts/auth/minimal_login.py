"""Minimal Flask application with direct SQLite connection for login testing"""

import os
import sqlite3

from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

app = Flask(
    __name__,
    template_folder=os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "app/templates",
    ),
)
app.secret_key = "test-secret-key"

base_dir = os.path.abspath(os.path.dirname(__file__))
instance_dir = os.path.join(base_dir, "instance")
db_path = os.path.join(instance_dir, "site.db")

print(f"Database path: {db_path}")
print(f"Database exists: {os.path.exists(db_path)}")

if os.path.exists(db_path):
    print(f"Database permissions: {oct(os.stat(db_path).st_mode)[-3:]}")


@app.route("/")
def index():
    if "user_id" in session:
        return f"Logged in as {session.get('user_name')} (ID: {session.get('user_id')})"
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")

        print(f"Login attempt: {email}, {bool(password)}")

        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()

            cursor.execute(
                "SELECT id, name, email, password FROM user WHERE email = ?", (email,)
            )
            user = cursor.fetchone()

            if user:
                user_id, name, user_email, hashed_password = user

                if check_password_hash(hashed_password, password):
                    session["user_id"] = user_id
                    session["user_name"] = name
                    session["user_email"] = user_email

                    cursor.execute(
                        "UPDATE user SET last_login = CURRENT_TIMESTAMP WHERE id = ?",
                        (user_id,),
                    )
                    conn.commit()

                    flash("ログインしました。", "success")
                    return redirect(url_for("index"))

            flash(
                "ログインに失敗しました。メールアドレスまたはパスワードが正しくありません。",
                "danger",
            )

        except Exception as e:
            print(f"Login error: {e}")
            print(f"Error type: {type(e).__name__}")
            flash(f"ログイン処理中にエラーが発生しました: {e}", "danger")
        finally:
            if "conn" in locals():
                conn.close()

    return render_template("minimal_login_template.html", title="Login")


if __name__ == "__main__":
    app.run(debug=True, port=5001)
