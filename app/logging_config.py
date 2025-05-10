import logging

from flask import Flask


def setup_logging(app: Flask) -> None:
    """アプリケーションのロギング設定

    Args:
        app: Flaskアプリケーションインスタンス
    """
    # ロギングレベルの設定
    app.logger.setLevel(logging.INFO)
