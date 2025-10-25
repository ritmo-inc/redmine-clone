"""
エラーハンドリングとログ機能

アプリケーション全体のエラー処理、ログ管理、例外処理を提供します。
"""

import logging
import os
import re
import traceback
from datetime import datetime

from flask import current_app, jsonify, render_template, request
from werkzeug.exceptions import HTTPException


class ErrorHandler:
    """エラーハンドリング管理クラス"""

    def __init__(self, app=None):
        self.app = app
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        """アプリケーションにエラーハンドラーを登録"""
        app.errorhandler(400)(self.handle_bad_request)
        app.errorhandler(401)(self.handle_unauthorized)
        app.errorhandler(403)(self.handle_forbidden)
        app.errorhandler(404)(self.handle_not_found)
        app.errorhandler(429)(self.handle_too_many_requests)
        app.errorhandler(500)(self.handle_internal_error)
        app.errorhandler(Exception)(self.handle_exception)

    def handle_bad_request(self, error):
        """400 Bad Request エラーハンドラ"""
        self.log_error(error, "Bad Request")

        if request.is_json:
            return (
                jsonify({"error": "Bad Request", "message": "不正なリクエストです"}),
                400,
            )

        return (
            render_template(
                "errors/error.html",
                error_code="400",
                error_title="不正なリクエストです",
                error_message="送信されたリクエストに問題があります。",
            ),
            400,
        )

    def handle_unauthorized(self, error):
        """401 Unauthorized エラーハンドラ"""
        self.log_error(error, "Unauthorized")

        if request.is_json:
            return jsonify({"error": "Unauthorized", "message": "認証が必要です"}), 401

        return (
            render_template(
                "errors/error.html",
                error_code="401",
                error_title="認証が必要です",
                error_message="このページを表示するにはログインが必要です。",
            ),
            401,
        )

    def handle_forbidden(self, error):
        """403 Forbidden エラーハンドラ"""
        self.log_error(error, "Forbidden")

        if request.is_json:
            return (
                jsonify({"error": "Forbidden", "message": "アクセス権限がありません"}),
                403,
            )

        return (
            render_template(
                "errors/error.html",
                error_code="403",
                error_title="アクセスできません",
                error_message="このページを見る権限がありません。<br>ログインが必要か、管理者権限が必要な可能性があります。",
            ),
            403,
        )

    def handle_not_found(self, error):
        """404 Not Found エラーハンドラ"""
        self.log_error(error, "Not Found")

        if request.is_json:
            return (
                jsonify({"error": "Not Found", "message": "リソースが見つかりません"}),
                404,
            )

        return (
            render_template(
                "errors/error.html",
                error_code="404",
                error_title="ページが見つかりません",
                error_message="お探しのページは存在しないか、<br>別の場所に移動された可能性があります。",
            ),
            404,
        )

    def handle_too_many_requests(self, error):
        """429 Too Many Requests エラーハンドラ"""
        self.log_error(error, "Too Many Requests")

        if request.is_json:
            return (
                jsonify(
                    {
                        "error": "Too Many Requests",
                        "message": "リクエスト数が上限に達しました",
                    }
                ),
                429,
            )

        return (
            render_template(
                "errors/error.html",
                error_code="429",
                error_title="アクセス数が上限に達しました",
                error_message="しばらく時間をおいてから再度お試しください。",
            ),
            429,
        )

    def handle_internal_error(self, error):
        """500 Internal Server Error エラーハンドラ"""
        self.log_error(error, "Internal Server Error")

        if request.is_json:
            return (
                jsonify(
                    {
                        "error": "Internal Server Error",
                        "message": "サーバー内部エラーが発生しました",
                    }
                ),
                500,
            )

        return (
            render_template(
                "errors/error.html",
                error_code="500",
                error_title="サーバーエラーが発生しました",
                error_message="申し訳ございません。<br>一時的な問題が発生している可能性があります。",
            ),
            500,
        )

    def handle_exception(self, error):
        """未処理の例外エラーハンドラ"""
        # HTTPExceptionの場合は適切なハンドラに委譲
        if isinstance(error, HTTPException):
            return error

        self.log_error(error, "Unhandled Exception", include_traceback=True)

        if request.is_json:
            return (
                jsonify(
                    {
                        "error": "Internal Server Error",
                        "message": "予期しないエラーが発生しました",
                    }
                ),
                500,
            )

        return (
            render_template(
                "errors/error.html",
                error_code="500",
                error_title="サーバーエラーが発生しました",
                error_message="申し訳ございません。<br>一時的な問題が発生している可能性があります。",
            ),
            500,
        )

    def log_error(self, error, error_type, include_traceback=False):
        """エラーをログに記録"""
        error_info = {
            "timestamp": datetime.utcnow().isoformat(),
            "error_type": error_type,
            "error_message": str(error),
            "request_method": request.method if request else "Unknown",
            "request_url": request.url if request else "Unknown",
            "request_args": dict(request.args) if request else {},
            "user_agent": request.headers.get("User-Agent", "") if request else "",
            "remote_addr": request.remote_addr if request else "Unknown",
        }

        if include_traceback:
            error_info["traceback"] = traceback.format_exc()

        current_app.logger.error(f"ERROR: {error_info}")


class LogManager:
    """ログ管理クラス"""

    @staticmethod
    def setup_logging(app):
        """ログ設定を初期化"""
        if not app.debug and not app.testing:
            # プロダクション環境でのログ設定
            log_dir = os.path.join(app.instance_path, "logs")
            os.makedirs(log_dir, exist_ok=True)

            # ファイルハンドラの設定
            file_handler = logging.FileHandler(
                os.path.join(log_dir, "app.log"), encoding="utf-8"
            )
            file_handler.setLevel(logging.INFO)

            # ログフォーマットの設定
            formatter = logging.Formatter(
                "%(asctime)s %(levelname)s [%(pathname)s:%(lineno)d] " "%(message)s"
            )
            file_handler.setFormatter(formatter)

            app.logger.addHandler(file_handler)
            app.logger.setLevel(logging.INFO)
            app.logger.info("Application startup")

    @staticmethod
    def log_user_activity(action, user_id=None, details=None):
        """ユーザーアクティビティをログに記録"""
        from flask_login import current_user

        if user_id is None and current_user.is_authenticated:
            user_id = current_user.id

        activity_log = {
            "timestamp": datetime.utcnow().isoformat(),
            "action": action,
            "user_id": user_id,
            "details": details,
            "ip_address": request.remote_addr if request else "Unknown",
            "user_agent": request.headers.get("User-Agent", "") if request else "",
        }

        current_app.logger.info(f"USER_ACTIVITY: {activity_log}")

    @staticmethod
    def log_system_event(event_type, message, level="INFO"):
        """システムイベントをログに記録"""
        system_log = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type,
            "message": message,
        }

        if level == "ERROR":
            current_app.logger.error(f"SYSTEM_EVENT: {system_log}")
        elif level == "WARNING":
            current_app.logger.warning(f"SYSTEM_EVENT: {system_log}")
        else:
            current_app.logger.info(f"SYSTEM_EVENT: {system_log}")


def safe_execute(func, default_value=None, log_error=True):
    """安全な関数実行（例外を捕捉）"""
    try:
        return func()
    except Exception as e:
        if log_error:
            current_app.logger.error(f"Safe execute error in {func.__name__}: {e}")
        return default_value


def validate_and_sanitize(data, validation_rules=None):
    """データの検証とサニタイズ"""
    if not data:
        return None

    # 基本的なサニタイズ
    if isinstance(data, str):
        data = data.strip()

        # XSS対策
        dangerous_chars = ["<", ">", '"', "'", "&"]
        for char in dangerous_chars:
            data = data.replace(char, f"&#{ord(char)};")

    # バリデーション規則の適用
    if validation_rules:
        for rule, value in validation_rules.items():
            if rule == "max_length" and len(str(data)) > value:
                raise ValueError(f"データが長すぎます（最大{value}文字）")
            elif rule == "min_length" and len(str(data)) < value:
                raise ValueError(f"データが短すぎます（最小{value}文字）")
            elif rule == "pattern" and not re.match(value, str(data)):
                raise ValueError("データの形式が正しくありません")

    return data


class DatabaseErrorHandler:
    """データベースエラーハンドリング"""

    @staticmethod
    def handle_integrity_error(error):
        """整合性エラーの処理"""
        error_message = str(error)

        if "UNIQUE constraint failed" in error_message:
            return "この値は既に使用されています"
        elif "NOT NULL constraint failed" in error_message:
            return "必須項目が入力されていません"
        elif "FOREIGN KEY constraint failed" in error_message:
            return "関連するデータが存在しません"
        else:
            return "データベースエラーが発生しました"

    @staticmethod
    def handle_operational_error(error):
        """操作エラーの処理"""
        error_message = str(error)

        if "database is locked" in error_message:
            return (
                "データベースがロックされています。しばらく待ってから再試行してください"
            )
        elif "no such table" in error_message:
            return "データベーステーブルが見つかりません"
        else:
            return "データベース操作エラーが発生しました"
