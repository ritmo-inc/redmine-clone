"""シンプル化されたメインルート

初心者向けに簡略化されたメインルートの実装。
"""

from typing import Union

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    session,
    url_for,
)
from werkzeug.wrappers.response import Response

simple_main = Blueprint("simple_main", __name__)


@simple_main.route("/simple-home")
def simple_home() -> Union[str, Response]:
    """シンプル化されたホームページを表示"""
    if "user_id" not in session:
        current_app.logger.info("No user_id in session, redirecting to login")
        return redirect(url_for("direct_login.direct_login_simple"))

    try:
        user_id = session.get("user_id")
        user_name = session.get("user_name", "ユーザー")
        current_app.logger.info(f"User {user_name} (ID: {user_id}) loaded successfully")

        current_app.logger.info(
            "Rendering simple_home.html template without database queries"
        )
        return render_template(
            "main/simple_home.html",
            user_name=user_name,
        )
    except Exception as e:
        current_app.logger.error(f"Error in simple home route: {str(e)}")
        import traceback

        current_app.logger.error(f"Traceback: {traceback.format_exc()}")
        session.clear()
        flash("エラーが発生しました。再度ログインしてください。", "danger")
        return redirect(url_for("direct_login.direct_login_simple"))


@simple_main.route("/logout")
def logout() -> Response:
    """ログアウト処理"""
    session.clear()
    flash("ログアウトしました。", "success")
    return redirect(url_for("direct_login.direct_login_simple"))
