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

from flask import Blueprint, render_template
from flask_login import current_user

# Blueprintの作成 - これがFlaskの基本的な仕組み
main_bp = Blueprint("main", __name__)


@main_bp.route("/")
@main_bp.route("/home")
@main_bp.route("/dashboard")
def home():
    """
    🎉 Hello World ページ

    プログラミング界の伝統である「Hello World」から始めます！
    でも、ただの文字列じゃなくて、実際に使える形で作ります。
    """
    # 現在の時刻を取得（動的なコンテンツの例）
    current_time = datetime.now().strftime("%Y年%m月%d日 %H:%M")

    # 今日の学習メッセージ
    welcome_messages = [
        "🎉 おめでとう！あなたの初めてのWebアプリです！",
        "💻 これがあなたが作った最初のWebページです",
        "🌟 プログラマーへの第一歩を踏み出しました",
        "🚀 今日から30日間の冒険が始まります！",
    ]

    # 初心者にとって分かりやすい説明
    explanation = {
        "what_you_made": "Web ブラウザで表示されるページ",
        "how_it_works": "Python のコードがHTMLに変換されて表示",
        "next_step": "明日は「自分だけのメモ帳」を作ります！",
    }

    # Day 1 の達成感を演出
    achievement = {
        "completed": "✅ Hello World ページの作成",
        "learned": "Flask の基本的な仕組み",
        "next": "📝 明日：メモ保存機能",
    }

    return render_template(
        "main/hello_world.html",
        current_time=current_time,
        welcome_messages=welcome_messages,
        explanation=explanation,
        achievement=achievement,
        current_user=current_user,  # ログイン状態によって表示を変える
    )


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
