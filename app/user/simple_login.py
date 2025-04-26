"""Simple login module with explicit CSRF handling"""

from typing import Union

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask_wtf.csrf import generate_csrf
from werkzeug.security import check_password_hash
from werkzeug.wrappers.response import Response

from app.user.login_bypass import admin_login_bypass
from app.user.model import User
from app.user.service import UserService

simple_login = Blueprint("simple_login", __name__)


@simple_login.route("/simple-login", methods=["GET", "POST"])
def login() -> Union[str, Response]:
    """Simple login route with explicit CSRF handling"""
    current_app.logger.info(
        f"Simple login route accessed with method: {request.method}"
    )
    current_app.logger.info(f"Request headers: {request.headers}")
    current_app.logger.info(f"Request form data: {request.form}")

    csrf_token = generate_csrf()
    current_app.logger.info(f"Generated CSRF token: {csrf_token}")

    if "user_id" in session:
        current_app.logger.info(f"User already logged in: {session.get('user_name')}")
        return redirect(url_for("simple_main.simple_home"))

    if request.method == "POST":
        current_app.logger.info("Processing POST request for simple login")

        token = request.form.get("csrf_token")
        current_app.logger.info(f"Received CSRF token: {token}")

        if not token:
            current_app.logger.error("CSRF token missing in form submission")
            flash(
                "セキュリティトークンが不足しています。ページを再読み込みしてください。",
                "danger",
            )
            return render_template("simple_login.html")

        email = request.form.get("email", "")
        password = request.form.get("password", "")
        remember = bool(request.form.get("remember"))

        current_app.logger.info(f"Login attempt with email: {email}")

        try:
            user = admin_login_bypass(email, password, remember)

            if user:
                current_app.logger.info(f"Admin bypass login successful for: {email}")
            else:
                current_app.logger.info(
                    f"Admin bypass failed, trying normal authentication for: {email}"
                )

                user = User.query.filter_by(email=email).first()

                if user and check_password_hash(user.password, password):
                    current_app.logger.info(
                        f"Direct password check successful for user: {user.id}"
                    )
                else:
                    user = UserService.authenticate(email, password)

            if user:
                current_app.logger.info(
                    f"Login successful for user: {user.id} ({user.email})"
                )
                session["user_id"] = user.id
                session["user_name"] = user.name
                session["user_email"] = user.email

                flash("ログインしました。", "success")
                return redirect(url_for("simple_main.simple_home"))

            current_app.logger.warning(f"Login failed for email: {email}")
            flash(
                "ログインに失敗しました。メールアドレスまたはパスワードが正しくありません。",
                "danger",
            )

        except Exception as e:
            current_app.logger.error(f"Login error: {str(e)}")
            current_app.logger.error(f"Error type: {type(e).__name__}")
            import traceback

            current_app.logger.error(f"Traceback: {traceback.format_exc()}")
            flash("ログイン処理中にエラーが発生しました。", "danger")

    current_app.logger.info("Rendering simple_login.html template")
    return render_template("simple_login.html")
