"""Simple direct login test without JavaScript interference"""

import os

from flask import Flask, flash, redirect, render_template, request, session, url_for

app = Flask(
    __name__,
    template_folder=os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "app/templates",
    ),
)
app.secret_key = "test-secret-key"


@app.route("/")
def index():
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        remember = bool(request.form.get("remember"))

        print(f"Login attempt: {email}, {password}, {remember}")

        if email == "admin@example.com" and password == "admin123":
            session["user_id"] = 1
            session["user_name"] = "Admin"
            session["user_email"] = email
            flash("ログインしました。", "success")
            return redirect(url_for("success"))
        else:
            flash("ログインに失敗しました。", "danger")

    return render_template("direct_login_test.html")


@app.route("/success")
def success():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return f"Login successful! User: {session.get('user_name')} ({session.get('user_email')})"


if __name__ == "__main__":
    app.run(debug=True, port=5001)
