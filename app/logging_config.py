import json
import logging
import os
import sys
from logging.handlers import RotatingFileHandler
from typing import Any, Dict, Tuple

from flask import Flask, request


class JsonFormatter(logging.Formatter):
    """JSONフォーマットでログを出力するフォーマッタ"""

    def format(self, record: logging.LogRecord) -> str:
        log_record: Dict[str, Any] = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "module": record.module,
            "message": record.getMessage(),
        }
        if hasattr(record, "request_id"):
            log_record["request_id"] = getattr(record, "request_id", None)

        # 例外情報があれば追加
        if record.exc_info:
            log_record["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_record)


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

    # 本番環境かどうかを確認
    is_production = not app.debug and not app.testing

    # フォーマッタの選択
    if is_production:
        # 本番環境ではJSONフォーマット（Render向け）
        formatter: logging.Formatter = JsonFormatter()
    else:
        # 開発環境では通常のフォーマット
        formatter = logging.Formatter(
            "[%(asctime)s] %(levelname)s in %(module)s: %(message)s"
        )

    # コンソール出力ハンドラー（Render向け）
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.INFO)

    # ロギングレベルの設定
    app.logger.setLevel(logging.INFO)

    # ハンドラーの追加
    app.logger.addHandler(console_handler)
    
    if app.debug or app.testing:
        try:
            # メインのアプリケーションログハンドラー
            file_handler = RotatingFileHandler(
                "logs/redmine_clone.log", maxBytes=1024 * 1024, backupCount=10  # 1MB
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
        except Exception as e:
            app.logger.warning(f"ファイルログハンドラーの設定に失敗しました: {e}")

    # リクエストログの設定
    @app.before_request
    def log_request_info() -> None:
        # リクエストIDを生成（本来はより良いID生成メソッドを使用）
        request_id = request.headers.get("X-Request-ID", str(hash(request))[:8])

        # ログレコードにリクエストIDを追加
        log_record = {
            "method": request.method,
            "url": request.url,
            "remote_addr": request.remote_addr,
            "request_id": request_id,
        }

        app.logger.info(f"Request received: {json.dumps(log_record)}")

    # エラーハンドリングのログ
    @app.errorhandler(Exception)
    def log_exception(error: Exception) -> Tuple[str, int]:
        app.logger.exception(f"An error occurred: {str(error)}")
        return "Internal Server Error", 500
