# errors.py
import logging
from typing import Any, Dict, Optional

from flask import jsonify, render_template, request
from werkzeug.exceptions import HTTPException

logger = logging.getLogger(__name__)


class ErrorHandler:
    def __init__(self, app=None):
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        @app.errorhandler(400)
        def bad_request_error(e):
            return self._handle_error(e)

        @app.errorhandler(401)
        def unauthorized_error(e):
            return self._handle_error(e)

        @app.errorhandler(403)
        def forbidden_error(e):
            return self._handle_error(e)

        @app.errorhandler(404)
        def not_found_error(e):
            return self._handle_error(e)

        @app.errorhandler(405)
        def method_not_allowed_error(e):
            return self._handle_error(e)

        @app.errorhandler(429)
        def too_many_requests_error(e):
            return self._handle_error(e)

        @app.errorhandler(500)
        def internal_server_error(e):
            return self._handle_error(e)

        @app.errorhandler(Exception)
        def unhandled_exception(e):
            logger.exception("Unhandled Exception: %s", str(e))
            return self._handle_error(e)

    def _handle_error(self, error: Exception) -> Any:
        """エラーハンドリングの共通処理"""
        error_info = self._get_error_info(error)

        if self._is_api_request():
            return (
                jsonify(
                    {
                        "error": error_info["name"],
                        "message": error_info["message"],
                        "status_code": error_info["status_code"],
                    }
                ),
                error_info["status_code"],
            )

        return (
            render_template(
                f"errors/{error_info['status_code']}.html", error=error_info
            ),
            error_info["status_code"],
        )

    def _get_error_info(self, error: Exception) -> Dict[str, Any]:
        """エラー情報の取得"""
        if isinstance(error, HTTPException):
            status_code = error.code
            name = error.name
            message = error.description
        else:
            status_code = 500
            name = "Internal Server Error"
            message = "サーバーで予期せぬエラーが発生しました。"

        return {"status_code": status_code, "name": name, "message": message}

    def _is_api_request(self) -> bool:
        """APIリクエストかどうかの判定"""
        return (
            request.path.startswith("/api/")
            or request.headers.get("Accept") == "application/json"
            or request.headers.get("Content-Type") == "application/json"
        )
