"""共通型定義モジュール"""

from typing import Any, Dict, List, TypeVar, Union

from flask import Response as FlaskResponse
from werkzeug.wrappers.response import Response as WerkzeugResponse

# 共通のレスポンス型を定義
# Werkzeug と Flask の Response は継承関係にあるが型システム上は互換性が無いため Union で明示
ResponseType = Union[str, FlaskResponse, WerkzeugResponse, tuple[FlaskResponse, int]]

# ジェネリック型変数
T = TypeVar("T")
U = TypeVar("U")

# 汎用的な型エイリアス
JSONDict = Dict[str, Any]
JSONList = List[Any]
