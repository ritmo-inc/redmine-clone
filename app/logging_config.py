import logging
import os
from logging.handlers import RotatingFileHandler

from flask import request


def setup_logging(app):
    """アプリケーションのロギング設定

    Args:
        app: Flaskアプリケーションインスタンス
    """
    if not os.path.exists("logs"):
        os.mkdir("logs")

    # メインのアプリケーションログハンドラー
    file_handler = RotatingFileHandler(
        "logs/redmine_clone.log", maxBytes=1024 * 1024, backupCount=10  # 1MB
    )

    formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)s in %(module)s: %(message)s"
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.INFO)

    # エラーログ用の別ハンドラー
    error_file_handler = RotatingFileHandler(
        "logs/error.log", maxBytes=1024 * 1024, backupCount=10
    )
    error_file_handler.setFormatter(formatter)
    error_file_handler.setLevel(logging.ERROR)

    app.logger.addHandler(file_handler)
    app.logger.addHandler(error_file_handler)
    app.logger.setLevel(logging.INFO)

    # リクエストログの設定
    @app.before_request
    def log_request_info():
        app.logger.info(
            f"Request: {request.method} {request.url} from {request.remote_addr}"
        )

    # エラーハンドリングのログ
    @app.errorhandler(Exception)
    def log_exception(error):
        app.logger.exception("An error occurred: %s", str(error))
        return "Internal Server Error", 500
