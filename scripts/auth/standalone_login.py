"""Standalone login app for testing"""

from flask import (
    Flask,
    redirect,
    render_template_string,
    request,
    session,
    url_for,
)

app = Flask(__name__)
app.config["SECRET_KEY"] = "test-key"
app.config["TEMPLATES_AUTO_RELOAD"] = True

LOGIN_TEMPLATE = """
<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Simple Login</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0-alpha1/dist/css/bootstrap.min.css"
          rel="stylesheet">
</head>
<body>
    <div class="container mt-5">
        <div class="card mx-auto" style="max-width: 500px;">
            <div class="card-header text-center">
                <h3>Simple Login</h3>
            </div>
            <div class="card-body">
                <div class="alert alert-info">
                    管理者ログイン: admin@example.com / admin123
                </div>
                
                <form method="POST" action="/login" class="needs-validation">
                    <input type="hidden" name="csrf_token" 
                           value="{{ csrf_token() if csrf_token }}">
                    
                    <div class="mb-3">
                        <label for="email" class="form-label">メールアドレス</label>
                        <input type="email" class="form-control" id="email" 
                               name="email" value="admin@example.com" required>
                    </div>
                    
                    <div class="mb-3">
                        <label for="password" class="form-label">パスワード</label>
                        <input type="password" class="form-control" id="password" 
                               name="password" value="admin123" required>
                    </div>
                    
                    <div class="mb-3 form-check">
                        <input type="checkbox" class="form-check-input" id="remember" 
                               name="remember">
                        <label class="form-check-label" for="remember">ログインを記憶する</label>
                    </div>
                    
                    <button type="submit" class="btn btn-primary w-100">ログイン</button>
                </form>
                
                {% if messages %}
                    {% for category, message in messages %}
                        <div class="alert alert-{{ category }} mt-3">
                            {{ message }}
                        </div>
                    {% endfor %}
                {% endif %}
            </div>
        </div>
    </div>
</body>
</html>
"""

HOME_TEMPLATE = """
<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Home</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0-alpha1/dist/css/bootstrap.min.css"
          rel="stylesheet">
</head>
<body>
    <div class="container mt-5">
        <div class="card">
            <div class="card-header">
                <h3>Welcome {{ user_name }}</h3>
            </div>
            <div class="card-body">
                <p>You are logged in as {{ user_email }}</p>
                <a href="/logout" class="btn btn-danger">Logout</a>
            </div>
        </div>
    </div>
</body>
</html>
"""


@app.route("/")
def index():
    if "user_id" in session:
        return render_template_string(
            HOME_TEMPLATE,
            user_name=session.get("user_name", "User"),
            user_email=session.get("user_email", ""),
        )
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    messages = []

    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")

        if email == "admin@example.com" and password == "admin123":
            session["user_id"] = 1
            session["user_name"] = "Admin"
            session["user_email"] = "admin@example.com"
            messages.append(("success", "Login successful!"))
            return redirect(url_for("index"))
        else:
            messages.append(("danger", "Login failed!"))

    return render_template_string(LOGIN_TEMPLATE, messages=messages, csrf_token=None)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True, port=5002)
