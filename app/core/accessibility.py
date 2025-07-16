"""
ユーザビリティとアクセシビリティ向上のためのヘルパー関数
"""

from typing import Dict, List, Optional, Any
from markupsafe import Markup


class AccessibilityHelper:
    """
    アクセシビリティ向上のためのヘルパークラス
    """

    @staticmethod
    def generate_aria_label(base_label: str, context: Optional[str] = None) -> str:
        """
        ARIAラベルを生成する
        
        Args:
            base_label: 基本のラベル
            context: 追加のコンテキスト情報
            
        Returns:
            完全なARIAラベル
        """
        if context:
            return f"{base_label} - {context}"
        return base_label

    @staticmethod
    def generate_skip_link(target_id: str, label: str) -> Markup:
        """
        スキップリンクを生成する
        
        Args:
            target_id: ジャンプ先のID
            label: リンクのラベル
            
        Returns:
            スキップリンクのHTML
        """
        return Markup(
            f'<a href="#{target_id}" class="skip-link sr-only sr-only-focusable">'
            f'{label}</a>'
        )

    @staticmethod
    def generate_breadcrumb_nav(
        items: List[Dict[str, str]],
        current_page: str
    ) -> Markup:
        """
        アクセシブルなパンくずナビゲーションを生成
        
        Args:
            items: パンくずのアイテムリスト [{"label": "ホーム", "url": "/"}]
            current_page: 現在のページ名
            
        Returns:
            パンくずナビゲーションのHTML
        """
        breadcrumb_html = '<nav aria-label="パンくずナビゲーション"><ol class="breadcrumb">'
        
        for item in items:
            breadcrumb_html += (
                f'<li class="breadcrumb-item">'
                f'<a href="{item["url"]}">{item["label"]}</a></li>'
            )
        
        breadcrumb_html += (
            f'<li class="breadcrumb-item active" aria-current="page">'
            f'{current_page}</li></ol></nav>'
        )
        
        return Markup(breadcrumb_html)

    @staticmethod
    def generate_status_badge(
        status: str,
        label_mapping: Optional[Dict[str, str]] = None
    ) -> Markup:
        """
        ステータスバッジを生成（色覚障害対応）
        
        Args:
            status: ステータス値
            label_mapping: ステータスのラベルマッピング
            
        Returns:
            ステータスバッジのHTML
        """
        if not label_mapping:
            label_mapping = {
                'open': '未着手',
                'in_progress': '進行中',
                'done': '完了',
                'blocked': '停止中'
            }
        
        icon_mapping = {
            'open': '○',
            'in_progress': '▶',
            'done': '✓',
            'blocked': '■'
        }
        
        color_mapping = {
            'open': 'secondary',
            'in_progress': 'primary',
            'done': 'success',
            'blocked': 'warning'
        }
        
        label = label_mapping.get(status, status)
        icon = icon_mapping.get(status, '?')
        color = color_mapping.get(status, 'secondary')
        
        return Markup(
            f'<span class="badge badge-{color}" '
            f'aria-label="ステータス: {label}">'
            f'<span aria-hidden="true">{icon}</span> {label}</span>'
        )

    @staticmethod
    def generate_form_field_wrapper(
        field,
        error_id: Optional[str] = None
    ) -> Markup:
        """
        アクセシブルなフォームフィールドラッパーを生成
        
        Args:
            field: WTFormsフィールド
            error_id: エラーメッセージのID
            
        Returns:
            ラップされたフィールドのHTML
        """
        field_html = str(field)
        
        # エラーがある場合はaria-describedbyを追加
        if field.errors and error_id:
            field_html = field_html.replace(
                f'id="{field.id}"',
                f'id="{field.id}" aria-describedby="{error_id}"'
            )
        
        # 必須フィールドの場合はaria-requiredを追加
        if hasattr(field, 'validators'):
            for validator in field.validators:
                validator_class = str(validator.__class__)
                if hasattr(validator, '__class__') and 'Required' in validator_class:
                    field_html = field_html.replace(
                        f'id="{field.id}"',
                        f'id="{field.id}" aria-required="true"'
                    )
                    break
        
        return Markup(field_html)


class UsabilityHelper:
    """
    ユーザビリティ向上のためのヘルパークラス
    """

    @staticmethod
    def format_relative_time(datetime_obj) -> str:
        """
        相対時間を人間にとって読みやすい形式で表示
        
        Args:
            datetime_obj: datetime オブジェクト
            
        Returns:
            相対時間の文字列（例：「2時間前」「3日前」）
        """
        from datetime import datetime, timedelta
        
        if not datetime_obj:
            return "不明"
        
        now = datetime.utcnow()
        diff = now - datetime_obj
        
        if diff < timedelta(minutes=1):
            return "たった今"
        elif diff < timedelta(hours=1):
            minutes = int(diff.total_seconds() // 60)
            return f"{minutes}分前"
        elif diff < timedelta(days=1):
            hours = int(diff.total_seconds() // 3600)
            return f"{hours}時間前"
        elif diff < timedelta(days=7):
            days = diff.days
            return f"{days}日前"
        elif diff < timedelta(days=30):
            weeks = diff.days // 7
            return f"{weeks}週間前"
        else:
            months = diff.days // 30
            return f"{months}ヶ月前"

    @staticmethod
    def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
        """
        テキストを指定された長さに切り詰める
        
        Args:
            text: 元のテキスト
            max_length: 最大長
            suffix: 切り詰められた場合に追加する文字
            
        Returns:
            切り詰められたテキスト
        """
        if len(text) <= max_length:
            return text
        return text[:max_length - len(suffix)] + suffix

    @staticmethod
    def generate_pagination_info(
        page: int,
        total_pages: int,
        total_items: int,
        per_page: int
    ) -> Dict[str, Any]:
        """
        ページネーション情報を生成
        
        Args:
            page: 現在のページ
            total_pages: 総ページ数
            total_items: 総アイテム数
            per_page: ページあたりのアイテム数
            
        Returns:
            ページネーション情報の辞書
        """
        start_item = (page - 1) * per_page + 1
        end_item = min(page * per_page, total_items)
        
        return {
            'current_page': page,
            'total_pages': total_pages,
            'total_items': total_items,
            'start_item': start_item,
            'end_item': end_item,
            'has_prev': page > 1,
            'has_next': page < total_pages,
            'prev_page': page - 1 if page > 1 else None,
            'next_page': page + 1 if page < total_pages else None
        }

    @staticmethod
    def generate_search_highlight(
        text: str,
        search_term: str,
        max_length: int = 200
    ) -> str:
        """
        検索結果のハイライト表示を生成
        
        Args:
            text: 元のテキスト
            search_term: 検索語
            max_length: 表示する最大長
            
        Returns:
            ハイライトされたテキスト
        """
        if not search_term or search_term not in text.lower():
            return UsabilityHelper.truncate_text(text, max_length)
        
        # 検索語の位置を見つける
        lower_text = text.lower()
        lower_term = search_term.lower()
        term_pos = lower_text.find(lower_term)
        
        if term_pos == -1:
            return UsabilityHelper.truncate_text(text, max_length)
        
        # 検索語を中心とした範囲を取得
        start = max(0, term_pos - max_length // 2)
        end = min(len(text), start + max_length)
        
        # 実際のテキストを取得
        excerpt = text[start:end]
        
        # ハイライトを適用
        highlighted = excerpt.replace(
            text[term_pos:term_pos + len(search_term)],
            f'<mark>{text[term_pos:term_pos + len(search_term)]}</mark>'
        )
        
        prefix = "..." if start > 0 else ""
        suffix = "..." if end < len(text) else ""
        
        return f"{prefix}{highlighted}{suffix}"

    @staticmethod
    def format_file_size(size_bytes: int) -> str:
        """
        ファイルサイズを人間にとって読みやすい形式で表示
        
        Args:
            size_bytes: バイト数
            
        Returns:
            フォーマットされたファイルサイズ
        """
        if size_bytes == 0:
            return "0B"
        
        size_names = ["B", "KB", "MB", "GB", "TB"]
        import math
        i = int(math.floor(math.log(size_bytes, 1024)))
        p = math.pow(1024, i)
        s = round(size_bytes / p, 2)
        
        return f"{s} {size_names[i]}"
