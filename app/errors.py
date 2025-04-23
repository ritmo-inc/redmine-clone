# errors.py
import logging
import traceback
from typing import Any, Dict, Optional, Tuple, Union

from flask import Flask, Response, jsonify, render_template, request
from werkzeug.exceptions import HTTPException
from werkzeug.wrappers.response import Response as WerkzeugResponse

logger = logging.getLogger(__name__)

# レスポンス型のエイリアス
ResponseType = Union[Response, WerkzeugResponse, Tuple[str, int], Tuple[Response, int]]


class ErrorHandler:
    def __init__(self, app: Optional[Flask] = None):
        if app is not None:
            self.init_app(app)

    def init_app(self, app: Flask) -> None:
        @app.errorhandler(400)
        def bad_request_error(e: HTTPException) -> ResponseType:
            logger.warning(f"Bad Request: {str(e)}")
            return self._handle_error(e)

        @app.errorhandler(401)
        def unauthorized_error(e: HTTPException) -> ResponseType:
            logger.warning(f"Unauthorized: {str(e)}")
            return self._handle_error(e)

        @app.errorhandler(403)
        def forbidden_error(e: HTTPException) -> ResponseType:
            logger.warning(
                f"Forbidden: {request.remote_addr} tried to access {request.path}"
            )
            return self._handle_error(e)

        @app.errorhandler(404)
        def not_found_error(e: HTTPException) -> ResponseType:
            logger.info(f"Not Found: {request.path}")
            return self._handle_error(e)

        @app.errorhandler(405)
        def method_not_allowed_error(e: HTTPException) -> ResponseType:
            logger.warning(f"Method Not Allowed: {request.method} {request.path}")
            return self._handle_error(e)

        @app.errorhandler(429)
        def too_many_requests_error(e: HTTPException) -> ResponseType:
            logger.warning(f"Too Many Requests: {request.remote_addr}")
            return self._handle_error(e)

        @app.errorhandler(500)
        def internal_server_error(e: HTTPException) -> ResponseType:
            logger.error(f"Internal Server Error: {str(e)}\n{traceback.format_exc()}")
            return self._handle_error(e)

        @app.errorhandler(Exception)
        def unhandled_exception(e: Exception) -> ResponseType:
            logger.exception(f"Unhandled Exception: {str(e)}\n{traceback.format_exc()}")
            return self._handle_error(e)

    def _handle_error(self, error: Exception) -> ResponseType:
        """エラーハンドリングの共通処理"""
        error_info = self._get_error_info(error)

        # リクエスト情報のログ記録
        logger.debug(
            f"Error handling request: {request.method} {request.path} "
            f"{error_info['status_code']} - {error_info['name']}"
        )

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
