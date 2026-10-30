import os

# Render は PORT で待ち受けるポートを渡す（手元では 8000）
bind = f"0.0.0.0:{os.environ.get('PORT', '8000')}"
# Render の無料枠はメモリ 512MB。CPU 数から決めると足りなくなるかもしれないので固定にする
workers = 2
timeout = 30
accesslog = "-"
