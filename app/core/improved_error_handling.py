"""
エラーハンドリング関連のユーティリティ
"""

import logging
from typing import Optional

from flask import flash
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

logger = logging.getLogger(__name__)


class ErrorHandler:
    """
    アプリケーション全体のエラーハンドリングを管理するクラス
    """

    @staticmethod
    def handle_database_error(error: Exception, context: str = "") -> None:
        """
        データベース関連のエラーを適切に処理する
        
        Args:
            error: 発生したエラー
            context: エラーが発生したコンテキスト
        """
        if isinstance(error, IntegrityError):
            logger.error(f"データベース整合性エラー in {context}: {error}")
            if "UNIQUE constraint failed" in str(error):
                flash("同じ名前のデータが既に存在します。", "error")
            elif "FOREIGN KEY constraint failed" in str(error):
                flash("関連するデータが見つかりません。", "error")
            else:
                flash("データの整合性に問題があります。", "error")
        elif isinstance(error, SQLAlchemyError):
            logger.error(f"データベースアクセスエラー in {context}: {error}")
            flash("データベースアクセスエラーが発生しました。", "error")
        else:
            logger.error(f"予期しないエラー in {context}: {error}")
            flash("システムエラーが発生しました。管理者にお問い合わせください。", "error")

    @staticmethod
    def handle_validation_error(error: Exception, context: str = "") -> None:
        """
        バリデーションエラーを処理する
        
        Args:
            error: 発生したエラー
            context: エラーが発生したコンテキスト
        """
        logger.warning(f"バリデーションエラー in {context}: {error}")
        flash(f"入力内容に問題があります: {str(error)}", "error")

    @staticmethod
    def handle_permission_error(message: str = "この操作を実行する権限がありません。") -> None:
        """
        権限エラーを処理する
        
        Args:
            message: 表示するエラーメッセージ
        """
        logger.warning(f"権限エラー: {message}")
        flash(message, "error")

    @staticmethod
    def handle_not_found_error(resource_name: str = "リソース") -> None:
        """
        リソースが見つからないエラーを処理する
        
        Args:
            resource_name: 見つからなかったリソースの名前
        """
        logger.warning(f"リソースが見つかりません: {resource_name}")
        flash(f"{resource_name}が見つかりませんでした。", "error")


def safe_database_operation(
    operation_func, context: str = "", rollback_on_error: bool = True
):
    """
    データベース操作を安全に実行するデコレータ
    
    Args:
        operation_func: 実行する関数
        context: エラー発生時のコンテキスト
        rollback_on_error: エラー時にロールバックするかどうか
    
    Returns:
        操作の成功/失敗とエラー情報
    """
    from app import db
    
    try:
        result = operation_func()
        db.session.commit()
        return True, result
    except Exception as e:
        if rollback_on_error:
            db.session.rollback()
        ErrorHandler.handle_database_error(e, context)
        return False, None


def validate_required_fields(
    form_data: dict, required_fields: list
) -> tuple[bool, list[str]]:
    """
    必須フィールドのバリデーションを行う
    
    Args:
        form_data: フォームデータ
        required_fields: 必須フィールドのリスト
    
    Returns:
        (バリデーション成功, エラーメッセージリスト)
    """
    errors = []
    
    for field in required_fields:
        value = form_data.get(field, "").strip()
        if not value:
            errors.append(f"{field}は必須です")
    
    return len(errors) == 0, errors


def validate_string_length(
    text: str, field_name: str, max_length: int, min_length: int = 0
) -> Optional[str]:
    """
    文字列の長さをバリデーションする
    
    Args:
        text: チェックする文字列
        field_name: フィールド名
        max_length: 最大文字数
        min_length: 最小文字数
    
    Returns:
        エラーメッセージ（問題なければNone）
    """
    if text is None:
        text = ""
    
    length = len(text.strip())
    
    if length < min_length:
        return f"{field_name}は{min_length}文字以上で入力してください"
    
    if length > max_length:
        return f"{field_name}は{max_length}文字以内で入力してください"
    
    return None
