"""ルートルート

アプリケーションのルートURLを処理するためのルート定義。
"""

from flask import Blueprint, render_template
from flask_login import current_user

root = Blueprint("root", __name__)


@root.route("/")
def index():
    """ルートURLへのアクセスをホームページにリダイレクト"""
    if current_user.is_authenticated:
        return render_template("main/home.html", 
                              projects=[], 
                              tasks=[], 
                              project_reports=[], 
                              recent_tasks=[])
    else:
        return render_template("user/login.html", title="Login")
