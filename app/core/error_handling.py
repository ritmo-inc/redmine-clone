"""
統一エラーハンドリングモジュール - 初心者向けシンプル版

このモジュールは、アプリケーション全体で一貫したエラー処理を提供します。
初心者にも分かりやすいエラーメッセージと適切な処理を提供
"""

from typing import Any, Dict, Optional, Tuple

from flask import current_app, flash
from sqlalchemy.exc import IntegrityError, SQLAlchemyError


class UserFriendlyError(Exception):
    """ユーザーフレンドリーなエラークラス"""

    def __init__(
        self, message: str, code: int = 400, details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.code = code
        self.details = details or {}
        super().__init__(self.message)


class ErrorHandler:
    """統一エラーハンドラークラス"""

    @staticmethod
    def handle_form_errors(form: Any) -> None:
        """フォームエラーをフラッシュメッセージとして表示"""
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"{field}: {error}", "danger")

    @staticmethod
    def handle_database_error(error: Exception) -> Tuple[bool, str]:
        """データベースエラーを処理"""
        if isinstance(error, IntegrityError):
            if "UNIQUE constraint failed" in str(error):
                return False, "この情報は既に登録されています。"
            elif "FOREIGN KEY constraint failed" in str(error):
                return False, "関連するデータが見つかりません。"
            else:
                return False, "データの整合性エラーが発生しました。"

        elif isinstance(error, SQLAlchemyError):
            return False, "データベースエラーが発生しました。"

        else:
            current_app.logger.error(f"予期しないエラー: {error}")
            return False, "予期しないエラーが発生しました。"

    @staticmethod
    def handle_validation_error(error_message: str) -> None:
        """バリデーションエラーを処理"""
        flash(error_message, "danger")

    @staticmethod
    def handle_success_message(message: str) -> None:
        """成功メッセージを表示"""
        flash(message, "success")

    @staticmethod
    def handle_info_message(message: str) -> None:
        """情報メッセージを表示"""
        flash(message, "info")

    @staticmethod
    def handle_warning_message(message: str) -> None:
        """警告メッセージを表示"""
        flash(message, "warning")


class SafeDBOperation:
    """安全なデータベース操作用クラス"""

    def __init__(self, db_session: Any, success_message: Optional[str] = None):
        self.db_session = db_session
        self.success_message = success_message
        self.success = False
        self.error_message: Optional[str] = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            try:
                self.db_session.commit()
                self.success = True
                if self.success_message:
                    ErrorHandler.handle_success_message(self.success_message)
            except Exception as e:
                self.db_session.rollback()
                result = ErrorHandler.handle_database_error(e)
                self.success = result[0]
                self.error_message = result[1]
                if self.error_message:
                    ErrorHandler.handle_validation_error(self.error_message)
        else:
            self.db_session.rollback()
            result = ErrorHandler.handle_database_error(exc_val)
            self.success = result[0]
            self.error_message = result[1]
            if self.error_message:
                ErrorHandler.handle_validation_error(self.error_message)

        return True  # 例外を抑制


def safe_get_or_404(model: Any, id: int, error_message: Optional[str] = None) -> Any:
    """安全なget_or_404操作"""
    try:
        obj = model.query.get(id)
        if obj is None:
            if error_message:
                flash(error_message, "danger")
            from flask import abort

            abort(404)
        return obj
    except Exception as e:
        current_app.logger.error(f"データ取得エラー: {e}")
        flash("データの取得に失敗しました。", "danger")
        from flask import abort

        abort(500)


def log_user_action(action: str, details: Optional[Dict[str, Any]] = None) -> None:
    """ユーザーアクションをログに記録"""
    from flask_login import current_user

    user_info = "匿名ユーザー"
    if current_user.is_authenticated:
        user_info = f"ユーザーID: {current_user.id} ({current_user.name})"

    log_message = f"アクション: {action} | ユーザー: {user_info}"
    if details:
        log_message += f" | 詳細: {details}"

    current_app.logger.info(log_message)


def validate_request_data(
    data: Dict[str, Any], required_fields: list
) -> Tuple[bool, Optional[str]]:
    """リクエストデータの基本バリデーション"""
    for field in required_fields:
        if field not in data or not data[field]:
            return False, f"必須項目「{field}」が入力されていません。"

    return True, None
