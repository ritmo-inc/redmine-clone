"""直接ログイン処理モジュール

このモジュールは、初心者向けにシンプル化された直接ログイン処理を提供します。
"""

import traceback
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
from werkzeug.wrappers.response import Response

direct_login_bp = Blueprint("direct_login", __name__)


@direct_login_bp.route("/direct-login-simple", methods=["GET", "POST"])
@direct_login_bp.route("/direct-login", methods=["GET", "POST"])
def direct_login_simple() -> Union[str, Response]:
    """シンプルな直接ログイン処理"""
    current_app.logger.info(
        f"Simple direct login route accessed with method: {request.method}"
    )
    current_app.logger.info(f"Request form data: {request.form}")

    if "user_id" in session:
        current_app.logger.info(f"User already logged in: {session.get('user_name')}")
        return redirect(url_for("simple_main.simple_home"))

    if request.method == "POST":
        current_app.logger.info("Processing POST request for simple direct login")

        token = request.form.get("csrf_token")
        current_app.logger.info(f"Received CSRF token: {token}")

        if not token:
            current_app.logger.error("CSRF token missing in form submission")
            flash(
                "セキュリティトークンが不足しています。ページを再読み込みしてください。",
                "danger",
            )
            csrf_token = generate_csrf()
            return render_template(
                "direct_login.html", title="直接ログイン", csrf_token=csrf_token
            )

        email = request.form.get("email", "")
        password = request.form.get("password", "")
        remember = bool(request.form.get("remember"))

        current_app.logger.info(f"Login attempt with email: {email}")

        try:
            if email == "admin@example.com" and password == "admin123":
                current_app.logger.info("Admin login successful")
                session["user_id"] = 1
                session["user_name"] = "管理者"
                session["user_email"] = "admin@example.com"
                session.permanent = remember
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
            current_app.logger.error(f"Traceback: {traceback.format_exc()}")
            flash("ログイン処理中にエラーが発生しました。", "danger")

    csrf_token = generate_csrf()
    current_app.logger.info(f"Generated CSRF token for GET request: {csrf_token}")

    if request.path == "/direct-login-simple":
        current_app.logger.info("Rendering direct_login_simple.html template")
        return render_template(
            "direct_login_simple.html", title="シンプルログイン", csrf_token=csrf_token
        )
    else:
        current_app.logger.info("Rendering direct_login.html template")
        return render_template(
            "direct_login.html", title="直接ログイン", csrf_token=csrf_token
        )
