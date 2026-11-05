"""このアプリのフォームの親クラス。

不具合16: NUL（\\x00）などの制御文字を入れると画面が落ちる。PostgreSQL は
文字列の値に \\x00 を受け付けず、保存や検索の問い合わせがエラー（500）になる。
SQLite では通ってしまうので、入口であるフォームの検証で断る。login の next
パラメータが制御文字を isprintable() で断るのと同じ考え（app/routes/user.py）。
"""

import unicodedata
from typing import Any

from flask_wtf import FlaskForm

# タブ・改行・復帰は、説明やコメントの複数行の欄で普通に使う入力なので通す
_OK_CONTROLS = frozenset("\t\n\r")


def _has_control_char(value: str) -> bool:
    """制御文字（Unicode の Cc）を含むか。日本語や全角空白は制御文字ではないので通る"""
    return any(
        unicodedata.category(ch) == "Cc" and ch not in _OK_CONTROLS for ch in value
    )


class AppForm(FlaskForm):
    """このアプリのフォームの親。欄ごとの検査が通ったあと、文字の欄の制御文字を断る"""

    def validate(self, extra_validators: Any = None) -> bool:
        if not super().validate(extra_validators):
            return False
        for field in self:
            if isinstance(field.data, str) and _has_control_char(field.data):
                field.errors.append("使えない文字が入っています。")
                return False
        return True
