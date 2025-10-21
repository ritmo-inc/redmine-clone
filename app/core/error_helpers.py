"""
エラーハンドリングヘルパー関数

統一的なエラー処理を提供
"""

from typing import Optional

from flask import current_app, flash, redirect, url_for
from sqlalchemy.exc import IntegrityError

from app import db


def handle_database_error(
    error: Exception,
    operation: str,
    redirect_endpoint: str = "main.index",
    custom_message: Optional[str] = None,
):
    """
    データベースエラーの統一処理（改善版）

    Args:
        error: 発生したエラー
        operation: 実行していた操作（例: "ユーザー作成"）
        redirect_endpoint: リダイレクト先のエンドポイント
        custom_message: カスタムエラーメッセージ
    """
    # データベースをロールバック
    db.session.rollback()

    # ログに記録（セキュリティ上、詳細なエラー情報は隠す）
    current_app.logger.error(f"{operation}エラー: {type(error).__name__}")
    current_app.logger.debug(f"詳細エラー: {str(error)}")

    # ユーザーフレンドリーなメッセージを表示
    if isinstance(error, IntegrityError):
        # 制約違反の種類を特定
        error_str = str(error).lower()
        if "unique" in error_str:
            if "email" in error_str:
                message = "このメールアドレスは既に登録されています。"
            elif "name" in error_str or "username" in error_str:
                message = "このユーザー名は既に使用されています。"
            else:
                message = "既に存在するデータです。"
        else:
            message = (
                custom_message
                or f"{operation}に失敗しました。データの整合性に問題があります。"
            )
    else:
        # operationに「〜に失敗しました」が含まれている場合はそのまま使用
        if custom_message:
            message = custom_message
        elif "失敗" in operation or "エラー" in operation:
            # operationが「。」で終わっている場合は追加しない
            if operation.endswith("。"):
                message = f"{operation}しばらく時間をおいてから再度お試しください。"
            else:
                message = f"{operation}。しばらく時間をおいてから再度お試しください。"
        else:
            message = f"{operation}に失敗しました。しばらく時間をおいてから再度お試しください。"

    flash(message, "error")
    return redirect(url_for(redirect_endpoint))


def validate_required_fields(fields: dict) -> Optional[str]:
    """
    必須フィールドのバリデーション

    Args:
        fields: フィールド名と値の辞書

    Returns:
        エラーメッセージ（問題なければNone）
    """
    for field_name, value in fields.items():
        if not value or (isinstance(value, str) and not value.strip()):
            return f"{field_name}を入力してください。"
    return None


def log_security_event(event: str, user_id: Optional[int] = None, details: str = ""):
    """
    セキュリティイベントのログ記録

    Args:
        event: イベント名
        user_id: ユーザーID
        details: 詳細情報
    """
    message = f"セキュリティイベント: {event}"
    if user_id:
        message += f" (ユーザーID: {user_id})"
    if details:
        message += f" - {details}"

    current_app.logger.warning(message)
