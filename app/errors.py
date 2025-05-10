# errors.py
import logging
from typing import Optional, Tuple, Union

from flask import Flask, Response, render_template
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
        """基本的なエラーハンドラの設定"""

        @app.errorhandler(404)
        def not_found_error(e: HTTPException) -> ResponseType:
            return render_template("errors/404.html"), 404

        @app.errorhandler(500)
        def internal_server_error(e: HTTPException) -> ResponseType:
            logger.error(f"Internal Server Error: {str(e)}")
            return render_template("errors/500.html"), 500
