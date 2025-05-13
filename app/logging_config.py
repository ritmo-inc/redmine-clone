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
    # ロギングレベルの設定
    app.logger.setLevel(logging.INFO)

    # フォーマッターの設定
    formatter = logging.Formatter(
        "%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]"
    )

    # コンソールハンドラーの設定
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.INFO)
    app.logger.addHandler(console_handler)

    # ファイルハンドラーの設定（本番環境用）
    if not app.debug and not app.testing:
        # ログディレクトリの作成
        log_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs"
        )
        os.makedirs(log_dir, exist_ok=True)

        # ファイルハンドラーの設定
        file_handler = RotatingFileHandler(
            os.path.join(log_dir, "redmine_clone.log"),
            maxBytes=10485760,  # 10MB
            backupCount=10,
        )
        file_handler.setFormatter(formatter)
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)

    # SQLAlchemyのロギング設定
    if app.debug:
        logging.getLogger("sqlalchemy.engine").setLevel(logging.INFO)

    app.logger.info("Redmine Clone startup")
