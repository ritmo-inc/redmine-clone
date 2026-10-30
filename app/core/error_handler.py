"""403・404・500 のエラーページ"""

from flask import render_template

ERROR_PAGES = {
    403: ("アクセスできません", "このページを見る権限がありません。"),
    404: ("ページが見つかりません", "お探しのページは存在しないか、移動しました。"),
    500: ("問題が発生しました", "しばらく時間をおいてから、もう一度お試しください。"),
}


def register_error_handlers(app):
    """ERROR_PAGES のステータスごとに、errors/error.html を返すハンドラを登録する"""

    def render_error(error):
        # 500 のときの例外の記録は Flask が行う（app.logger に traceback が出る）
        title, message = ERROR_PAGES[error.code]
        return (
            render_template(
                "errors/error.html",
                error_code=error.code,
                error_title=title,
                error_message=message,
            ),
            error.code,
        )

    for code in ERROR_PAGES:
        app.register_error_handler(code, render_error)
