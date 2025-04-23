"""Security related utilities"""

import re

import bleach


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
        "a",
        "abbr",
        "acronym",
        "b",
        "blockquote",
        "code",
        "em",
        "i",
        "li",
        "ol",
        "p",
        "pre",
        "strong",
        "ul",
        "br",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
    ]
    allowed_attrs = {"a": ["href", "title"], "abbr": ["title"], "acronym": ["title"]}

    # 行長制限に対応して引数を分割
    clean_text = bleach.clean(
        text, tags=allowed_tags, attributes=allowed_attrs, strip=True
    )
    return str(clean_text)


def validate_password_strength(password: str) -> None:
    """
    パスワードの強度を検証する。要件を満たさない場合は例外を発生させる。

    Args:
        password (str): 検証するパスワード

    Raises:
        ValidationError: パスワードが要件を満たさない場合
    """
    from app.core.exceptions import ValidationError

    if len(password) < 8:
        raise ValidationError("パスワードは8文字以上である必要があります。")

    if not re.search(r"[A-Z]", password):
        raise ValidationError("パスワードには大文字を含める必要があります。")

    if not re.search(r"[a-z]", password):
        raise ValidationError("パスワードには小文字を含める必要があります。")

    if not re.search(r"\d", password):
        raise ValidationError("パスワードには数字を含める必要があります。")

    # 特殊文字のパターンを変数に分割して行長を短くする
    special_chars = r"[!@#$%^&*(),.?\":{}|<>]"
    if not re.search(special_chars, password):
        raise ValidationError("パスワードには特殊文字を含める必要があります。")
