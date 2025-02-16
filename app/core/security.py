"""Security related utilities"""

import re
import bleach
from typing import Tuple


def sanitize_input(text: str) -> str:
    """
    HTMLタグを安全にサニタイズする

    Args:
        text (str): サニタイズする文字列

    Returns:
        str: サニタイズされた文字列
    """
    if not text:
        return ""

    allowed_tags = [
        'a', 'abbr', 'acronym', 'b', 'blockquote', 'code',
        'em', 'i', 'li', 'ol', 'p', 'pre', 'strong',
        'ul', 'br', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6'
    ]
    allowed_attrs = {
        'a': ['href', 'title'],
        'abbr': ['title'],
        'acronym': ['title']
    }

    return bleach.clean(
        text,
        tags=allowed_tags,
        attributes=allowed_attrs,
        strip=True
    )


def validate_password_strength(password: str) -> Tuple[bool, str]:
    """
    パスワードの強度を検証する

    Args:
        password (str): 検証するパスワード

    Returns:
        Tuple[bool, str]: (検証結果, エラーメッセージ)
    """
    if len(password) < 8:
        return False, "パスワードは8文字以上である必要があります。"

    if not re.search(r"[A-Z]", password):
        return False, "パスワードには大文字を含める必要があります。"

    if not re.search(r"[a-z]", password):
        return False, "パスワードには小文字を含める必要があります。"

    if not re.search(r"\d", password):
        return False, "パスワードには数字を含める必要があります。"

    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False, "パスワードには特殊文字を含める必要があります。"

    return True, ""
