import logging
import os
import sys
from logging.handlers import RotatingFileHandler

from flask import Flask


def setup_logging(app: Flask) -> None:
    """アプリケーションのロギング設定

    Args:
        app: Flaskアプリケーションインスタンス
    """
    try:
        if not os.path.exists("logs"):
            os.makedirs("logs", exist_ok=True)
    except Exception as e:
        app.logger.warning(f"ログディレクトリの作成に失敗しました: {e}")

    # シンプルなフォーマッタ設定
    formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)s in %(module)s: %(message)s"
    )

    # コンソール出力ハンドラー
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.INFO)

    # ロギングレベルの設定
    app.logger.setLevel(logging.INFO)

    # ハンドラーの追加
    app.logger.addHandler(console_handler)

    if app.debug or app.testing:
        try:
            # アプリケーションログファイルハンドラー
            file_handler = RotatingFileHandler(
                "logs/redmine_clone.log", maxBytes=1024 * 1024, backupCount=3
            )
            file_handler.setFormatter(formatter)
            file_handler.setLevel(logging.INFO)
            app.logger.addHandler(file_handler)
        except Exception as e:
            app.logger.warning(f"ファイルログハンドラーの設定に失敗しました: {e}")
