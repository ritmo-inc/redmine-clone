# gunicorn.conf.py
import multiprocessing
import os

# Workerの設定
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
worker_connections = 1000
timeout = 30
keepalive = 2

# Bindingの設定
bind = f"0.0.0.0:{os.environ.get('PORT', '8000')}"

# Loggingの設定
accesslog = "-"
errorlog = "-"
loglevel = "info"

# SSL設定（必要な場合）
keyfile = os.environ.get("SSL_KEYFILE", None)
certfile = os.environ.get("SSL_CERTFILE", None)

# セキュリティ設定
limit_request_line = 4096
limit_request_fields = 100
limit_request_field_size = 8190

# その他の最適化設定
forwarded_allow_ips = "*"
proxy_protocol = False
proxy_allow_ips = "*"
graceful_timeout = 30
