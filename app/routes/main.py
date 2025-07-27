# -*- coding: utf-8 -*-
"""
Day 1: 🚀 Hello World から始める冒険
初心者が最初に触れる魔法のような瞬間を提供します！

学習のポイント：
- Flaskの基本的なルート設定
- テンプレートレンダリング
- 自分で作ったWebページが表示される感動
"""

from datetime import datetime

from flask import Blueprint, render_template, redirect, url_for
from flask_login import current_user, login_required

# Blueprintの作成 - これがFlaskの基本的な仕組み
main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))
    else:
        return redirect(url_for("user.login"))


@main_bp.route("/about")
def about():
    """
    Day 1 補足情報ページ
    """
    return render_template("main/about.html")


@main_bp.route("/help")
def help():
    """
    Day 1 ヘルプページ（ログイン不要）
    """
    return render_template("main/help.html")
