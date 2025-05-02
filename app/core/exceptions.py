"""カスタム例外クラスの定義"""

from typing import Any, Dict, Optional


class BaseAppException(Exception):
    """アプリケーションの基本例外クラス"""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class ValidationError(BaseAppException):
    """バリデーションエラーを表す例外クラス"""

    def __init__(self, message: str, errors: Optional[Dict[str, Any]] = None):
        """
        初期化
        Args:
            message (str): エラーメッセージ
            errors (dict, optional): フィールドごとのエラー情報
        """
        super().__init__(message)
        self.errors = errors or {}
