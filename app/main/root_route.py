"""ルートルート

アプリケーションのルートURLを処理するためのルート定義。
"""

from flask import Blueprint, render_template, session

root = Blueprint("root", __name__)


@root.route("/")
def index() -> str:
    """ルートURLへのアクセスをホームページにリダイレクト"""
    if "user_id" in session:
        return render_template(
            "main/home.html", projects=[], tasks=[], project_reports=[], recent_tasks=[]
        )
    else:
        return render_template("user/login.html", title="Login")
