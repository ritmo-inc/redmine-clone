"""Standalone login application for testing"""

import os

from flask import (
    Flask,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

app = Flask(
    __name__,
    template_folder=os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "app",
        "templates",
    ),
    static_folder=os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "app",
        "static",
    ),
)
app.config["SECRET_KEY"] = "standalone-test-key"
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.config["DEBUG"] = True


@app.route("/")
def index():
    if "user_id" in session:
        return (
            f"You are logged in as {session.get('user_name', 'Unknown')}. "
            f"<a href='/home'>Go to Home</a> | <a href='/logout'>Logout</a>"
        )
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
@app.route("/simple-login", methods=["GET", "POST"])
def login():
    print(f"Session before login: {session}")
    print(f"Request method: {request.method}")

    if "user_id" in session:
        print(f"User already logged in: {session.get('user_name')}")
        return redirect(url_for("home"))

    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        remember = bool(request.form.get("remember"))

        print(
            f"Login attempt: email={email}, password={'*' * len(password)}, "
            f"remember={remember}"
        )

        if email == "admin@example.com" and password == "admin123":
            session["user_id"] = 1
            session["user_name"] = "Admin"
            session["user_email"] = email

            print(f"Login successful. Session: {session}")
            return redirect(url_for("home"))
        else:
            print(f"Login failed for {email}")
            return render_template(
                "simple_login_standalone.html", error="Invalid credentials"
            )

    return render_template("simple_login_standalone.html")


@app.route("/home")
def home():
    print(f"Home route. Session: {session}")
    if "user_id" not in session:
        print("No user_id in session, redirecting to login")
        return redirect(url_for("login"))

    return f"""
    <h1>Welcome to the home page, {session.get('user_name', 'Unknown')}!</h1>
    <p>You are logged in with email: {session.get('user_email', 'Unknown')}</p>
    <p><a href="/logout">Logout</a></p>
    """


@app.route("/logout")
def logout():
    print(f"Logout route. Session before: {session}")
    session.clear()
    print(f"Session after logout: {session}")
    return redirect(url_for("login"))


@app.route("/debug")
def debug_session():
    return jsonify(
        {
            "session": dict(session),
            "user_id": session.get("user_id"),
            "user_name": session.get("user_name"),
            "user_email": session.get("user_email"),
        }
    )


if __name__ == "__main__":
    app.run(debug=True, port=5010, host="0.0.0.0")
