# -*- coding: utf-8 -*-
"""
Day 1: 🚀 Hello World から始める冒険
ウェルカムページへようこそ！Flask の魔法のような瞬間をお楽しみください。
学習者が最初に触れる魔法のような瞬間を提供します！

学習のポイント：
- Flaskの基本的なルート設定
- テンプレートレンダリング
- 自分で作ったWebページが表示される感動
"""

from flask import Blueprint, current_app, redirect, url_for
from flask_login import current_user

from app import db

# Blueprintの作成 - これがFlaskの基本的な仕組み
main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))
    else:
        return redirect(url_for("user.login"))


@main_bp.route("/health")
def health():
    """
    Render のヘルスチェック（render.yaml の healthCheckPath）が叩く URL

    DB に SELECT 1 を投げ、通れば 200、通らなければ 503 を返す。Render は 2xx・3xx を
    正常、4xx・5xx を異常と扱い、新しいデプロイは正常を返すまで切り替えない。
    ログイン不要（Render はログインせずに叩く）。
    """
    try:
        db.session.execute(db.text("SELECT 1"))
    except Exception as e:
        current_app.logger.error(f"ヘルスチェックで DB に接続できませんでした: {e}")
        return {"status": "error", "database": "unavailable"}, 503
    return {"status": "ok"}, 200
