from typing import Any, Dict, Optional


class BaseAppException(Exception):

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class ValidationError(BaseAppException):

    def __init__(self, message: str, errors: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.errors = errors or {}
