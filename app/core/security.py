"""
セキュリティ関連ユーティリティ
初心者向けに基本的なセキュリティ機能を実装

注意: このファイルの関数は教材用にシンプル化されています。
本番環境では以下の追加対策を検討してください：
- パスワード強度チェックの強化
- レート制限の実装
- ログ監視機能
- より厳密な入力検証
"""

import html
import re


def check_password_strength(password: str) -> dict:
    """
    パスワードの強度をチェックする（簡易版）

    Args:
        password: チェックするパスワード

    Returns:
        dict: チェック結果とメッセージ
    """
    if not password:
        return {"is_valid": False, "message": "パスワードを入力してください。"}

    # 最低8文字
    if len(password) < 8:
        return {
            "is_valid": False,
            "message": "パスワードは8文字以上で入力してください。",
        }

    return {"is_valid": True, "message": "有効なパスワードです。"}


def clean_html_simple(text: str) -> str:
    """
    HTMLタグを除去する簡易版

    Args:
        text: クリーニングするテキスト

    Returns:
        str: HTMLエスケープされたテキスト
    """
    if not text:
        return ""

    # HTMLエスケープ
    cleaned = html.escape(text)

    # 改行文字を保持
    cleaned = cleaned.replace("\n", "<br>")

    return cleaned


def validate_email(email: str) -> bool:
    """
    メールアドレスの簡易バリデーション

    Args:
        email: バリデーションするメールアドレス

    Returns:
        bool: 有効な場合True
    """
    if not email:
        return False

    # 基本的なメールアドレスパターン
    email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(email_pattern, email))


def sanitize_input(text: str) -> str:
    """
    ユーザー入力をサニタイズする

    Args:
        text: サニタイズするテキスト

    Returns:
        str: サニタイズされたテキスト
    """
    if not text:
        return ""

    # 前後の空白を除去
    text = text.strip()

    # 基本的なHTMLエスケープ
    sanitized = html.escape(text)

    return sanitized
