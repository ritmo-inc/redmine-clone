# -*- coding: utf-8 -*-

from flask import Blueprint, current_app, render_template

from app import db

# Blueprintの作成 - これがFlaskの基本的な仕組み
main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    # 後の Day に作るエンドポイントへ redirect せず、最初の Day から出せる案内ページを返す
    return render_template("main/index.html")


@main_bp.route("/health")
def health():
    # Render のヘルスチェック（render.yaml の healthCheckPath）。ログインせずに叩かれ、
    # 2xx 以外が続くと新しいデプロイに切り替わらない
    try:
        db.session.execute(db.text("SELECT 1"))
    except Exception as e:
        current_app.logger.error(f"ヘルスチェックで DB に接続できませんでした: {e}")
        return {"status": "error", "database": "unavailable"}, 503
    return {"status": "ok"}, 200
