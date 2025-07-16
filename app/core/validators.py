# -*- coding: utf-8 -*-
"""
シンプルなバリデーション機能 - 初心者向け
基本的な入力チェック機能のみを提供
"""

import re


def check_email(email):
    """
    メールアドレスが正しい形式かチェック
    例: user@example.com
    """
    if not email:
        return False
    
    # @マークが含まれているか、基本的なパターンをチェック
    email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return re.match(email_pattern, email) is not None


def check_password_strength(password):
    """
    パスワードが十分に強いかチェック
    最低8文字以上で、英数字を含む
    """
    if not password or len(password) < 8:
        return False
    
    # 英字と数字が含まれているかチェック
    has_letter = bool(re.search(r"[a-zA-Z]", password))
    has_number = bool(re.search(r"\d", password))
    
    return has_letter and has_number


def check_text_length(text, min_length=1, max_length=255):
    """
    テキストの長さをチェック
    空白文字を除いた長さで判定
    """
    if not text:
        return len("") >= min_length
    
    clean_text = text.strip()
    return min_length <= len(clean_text) <= max_length


def clean_input(text):
    """
    入力テキストを安全にクリーンアップ
    余分な空白を削除し、危険な文字をエスケープ
    """
    if not text:
        return ""
    
    # 前後の空白を削除
    clean_text = text.strip()
    
    # 基本的な安全対策（HTMLタグを無害化）
    clean_text = clean_text.replace("<", "&lt;")
    clean_text = clean_text.replace(">", "&gt;")
    
    return clean_text


def check_number_range(number, min_val=None, max_val=None):
    """
    数値が指定された範囲内にあるかチェック
    """
    try:
        num = float(number)
    except (ValueError, TypeError):
        return False
    
    if min_val is not None and num < min_val:
        return False
    
    if max_val is not None and num > max_val:
        return False
    
    return True
