# Day 19: 🚀 デプロイ準備

---

marp: true
theme: default
class:

- lead
- invert

style: |
.concept-box {
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
color: white;
padding: 20px;
border-radius: 10px;
margin: 20px 0;
}
.example-box {
background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
color: white;
padding: 15px;
border-radius: 8px;
margin: 15px 0;
}
.checkpoint {
background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
color: white;
padding: 15px;
border-radius: 8px;
margin: 15px 0;
}

---

## 今日のゴール

**本番環境へのデプロイに向けて、設定の最適化・セキュリティ強化・パフォーマンス改善を行う**

---

## なぜこれを学ぶのか？

<div class="concept-box">

**🚀 本番運用の重要性**

開発したアプリケーションを**実際に使ってもらう**ために必須！

- セキュリティの強化
- パフォーマンスの最適化
- 信頼性の確保
- 運用・保守の準備

</div>

---

## 実装内容

### ステップ 1: 本番用設定の作成

まず、本番環境用の設定を整備します。

```python
# config.py の本番環境設定を強化
import os
from datetime import timedelta

class Config:
    """基本設定"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # セッション設定
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    SESSION_COOKIE_SECURE = True  # HTTPS必須
    SESSION_COOKIE_HTTPONLY = True  # XSS対策
    SESSION_COOKIE_SAMESITE = 'Lax'  # CSRF対策

    # ファイルアップロード制限
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB制限

    # ログ設定
    LOG_TO_STDOUT = os.environ.get('LOG_TO_STDOUT')
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')

    # メール設定（将来の拡張用）
    MAIL_SERVER = os.environ.get('MAIL_SERVER')
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 587)
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'true').lower() in ['true', 'on', '1']
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')

    # Celery設定（バックグラウンドタスク用）
    CELERY_BROKER_URL = os.environ.get('CELERY_BROKER_URL', 'redis://localhost:6379')
    CELERY_RESULT_BACKEND = os.environ.get('CELERY_RESULT_BACKEND', 'redis://localhost:6379')

class DevelopmentConfig(Config):
    """開発環境設定"""
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get('DEV_DATABASE_URL') or \
        'sqlite:///' + os.path.join(os.path.dirname(__file__), 'instance', 'dev.db')

    # 開発環境では緩和
    SESSION_COOKIE_SECURE = False
    WTF_CSRF_ENABLED = True

class TestingConfig(Config):
    """テスト環境設定"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    SESSION_COOKIE_SECURE = False

class ProductionConfig(Config):
    """本番環境設定"""
    DEBUG = False
    TESTING = False

    # データベースURL（環境変数から取得）
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(os.path.dirname(__file__), 'instance', 'prod.db')

    # セキュリティ強化
    SESSION_COOKIE_SECURE = True
    WTF_CSRF_ENABLED = True

    # パフォーマンス設定
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_size': 20,
        'pool_recycle': 3600,
        'pool_pre_ping': True
    }

class HerokuConfig(ProductionConfig):
    """Heroku用設定"""
    @classmethod
    def init_app(cls, app):
        ProductionConfig.init_app(app)

        # Heroku用ログ設定
        import logging
        from logging import StreamHandler
        file_handler = StreamHandler()
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)

# 設定マッピング
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'heroku': HerokuConfig,
    'default': DevelopmentConfig
}
```

---

<div class="concept-box">

**🎯 本番環境設定の重要ポイント**

**セキュリティファースト**:

- 強力なシークレットキー
- HTTPS 必須のセッション
- CSRF・XSS 対策の強化
- 適切な Cookie 設定

**パフォーマンス重視**: データベース接続プールの最適化

</div>

---

### ステップ 2: 環境変数設定ファイル

```bash
# .env.example（本番環境用テンプレート）
# === セキュリティ設定 ===
SECRET_KEY=your-very-secure-secret-key-here
FLASK_ENV=production

# === データベース設定 ===
DATABASE_URL=postgresql://username:password@localhost/redmine_clone

# === アプリケーション設定 ===
FLASK_APP=wsgi.py
WTF_CSRF_ENABLED=true

# === ログ設定 ===
LOG_LEVEL=INFO
LOG_TO_STDOUT=false

# === メール設定（オプション） ===
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# === Redis設定（セッション・キャッシュ用） ===
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# === 本番環境固有設定 ===
PREFERRED_URL_SCHEME=https
SERVER_NAME=your-domain.com
```

---

### ステップ 3: ログ設定の強化

```python
# app/logging_config.py の本番用強化
import logging
import logging.handlers
import os
from datetime import datetime

def setup_logging(app):
    """本番用ログ設定"""

    if not app.debug and not app.testing:
        # ファイルハンドラー設定
        if not os.path.exists('logs'):
            os.mkdir('logs')

        # アプリケーションログ
        file_handler = logging.handlers.RotatingFileHandler(
            'logs/redmine_clone.log',
            maxBytes=10240000,  # 10MB
            backupCount=10
        )
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)

        # エラーログ
        error_handler = logging.handlers.RotatingFileHandler(
            'logs/errors.log',
            maxBytes=10240000,
            backupCount=5
        )
        error_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]\n'
            'User: %(user)s, IP: %(ip)s, URL: %(url)s\n'
            'User-Agent: %(user_agent)s\n'
        ))
        error_handler.setLevel(logging.ERROR)
        app.logger.addHandler(error_handler)

        # セキュリティログ
        security_handler = logging.handlers.RotatingFileHandler(
            'logs/security.log',
            maxBytes=10240000,
            backupCount=10
        )
        security_handler.setFormatter(logging.Formatter(
            '%(asctime)s SECURITY: %(message)s'
        ))
        security_handler.setLevel(logging.WARNING)

        # セキュリティ専用ロガー作成
        security_logger = logging.getLogger('security')
        security_logger.addHandler(security_handler)
        security_logger.setLevel(logging.WARNING)

        app.logger.setLevel(logging.INFO)
        app.logger.info('Redmine Clone startup')

def log_security_event(event_type, user_id=None, details=None, ip_address=None):
    """セキュリティイベントのログ記録"""
    security_logger = logging.getLogger('security')

    log_data = {
        'event': event_type,
        'user_id': user_id,
        'ip': ip_address,
        'timestamp': datetime.utcnow().isoformat(),
        'details': details or {}
    }

    security_logger.warning(f"{event_type}: {log_data}")

# セキュリティイベント種別
class SecurityEvent:
    LOGIN_SUCCESS = "LOGIN_SUCCESS"
    LOGIN_FAILURE = "LOGIN_FAILURE"
    LOGOUT = "LOGOUT"
    PASSWORD_CHANGE = "PASSWORD_CHANGE"
    PERMISSION_DENIED = "PERMISSION_DENIED"
    SUSPICIOUS_ACTIVITY = "SUSPICIOUS_ACTIVITY"
    ADMIN_ACTION = "ADMIN_ACTION"
```

---

### ステップ 4: セキュリティ強化

```python
# app/core/security_enhanced.py（新規作成）
from flask import request, session, current_app
from flask_login import current_user
from werkzeug.exceptions import TooManyRequests
from datetime import datetime, timedelta
import hashlib
import os
from collections import defaultdict
from threading import Lock

class SecurityManager:
    """本番環境用セキュリティマネージャー"""

    def __init__(self):
        self.failed_attempts = defaultdict(list)
        self.blocked_ips = defaultdict(datetime)
        self.lock = Lock()

        # セキュリティ設定
        self.MAX_LOGIN_ATTEMPTS = 5
        self.LOCKOUT_DURATION = timedelta(minutes=15)
        self.RATE_LIMIT_WINDOW = timedelta(minutes=1)
        self.MAX_REQUESTS_PER_MINUTE = 60

    def check_rate_limit(self, identifier=None):
        """レート制限チェック"""
        if not identifier:
            identifier = request.remote_addr

        now = datetime.utcnow()

        with self.lock:
            # 古いエントリを削除
            cutoff = now - self.RATE_LIMIT_WINDOW
            attempts = [attempt for attempt in self.failed_attempts[identifier]
                       if attempt > cutoff]
            self.failed_attempts[identifier] = attempts

            # レート制限チェック
            if len(attempts) >= self.MAX_REQUESTS_PER_MINUTE:
                raise TooManyRequests('Rate limit exceeded')

    def record_failed_login(self, identifier=None):
        """ログイン失敗の記録"""
        if not identifier:
            identifier = request.remote_addr

        now = datetime.utcnow()

        with self.lock:
            self.failed_attempts[identifier].append(now)

            # 古い失敗記録を削除
            cutoff = now - self.LOCKOUT_DURATION
            attempts = [attempt for attempt in self.failed_attempts[identifier]
                       if attempt > cutoff]
            self.failed_attempts[identifier] = attempts

            # ブロック判定
            if len(attempts) >= self.MAX_LOGIN_ATTEMPTS:
                self.blocked_ips[identifier] = now + self.LOCKOUT_DURATION
                from app.logging_config import log_security_event, SecurityEvent
                log_security_event(
                    SecurityEvent.SUSPICIOUS_ACTIVITY,
                    details={'reason': 'Too many failed login attempts'},
                    ip_address=identifier
                )

    def is_blocked(self, identifier=None):
        """ブロック状態チェック"""
        if not identifier:
            identifier = request.remote_addr

        if identifier in self.blocked_ips:
            if datetime.utcnow() < self.blocked_ips[identifier]:
                return True
            else:
                # ブロック期間終了
                del self.blocked_ips[identifier]

        return False

    def clear_failed_attempts(self, identifier=None):
        """ログイン成功時の失敗記録クリア"""
        if not identifier:
            identifier = request.remote_addr

        with self.lock:
            if identifier in self.failed_attempts:
                del self.failed_attempts[identifier]

def generate_csrf_token():
    """CSRF トークン生成"""
    if 'csrf_token' not in session:
        session['csrf_token'] = hashlib.sha256(os.urandom(32)).hexdigest()
    return session['csrf_token']

def validate_csrf_token(token):
    """CSRF トークン検証"""
    return token and session.get('csrf_token') == token

def secure_headers_middleware():
    """セキュリティヘッダー設定"""
    def add_security_headers(response):
        # XSS Protection
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'

        # HTTPS Enforcement
        if current_app.config.get('PREFERRED_URL_SCHEME') == 'https':
            response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'

        # Content Security Policy (基本版)
        response.headers['Content-Security-Policy'] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com; "
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
            "font-src 'self' https://cdn.jsdelivr.net; "
            "img-src 'self' data:; "
            "connect-src 'self';"
        )

        return response

    return add_security_headers

# グローバルセキュリティマネージャー
security_manager = SecurityManager()
```

---

<div class="example-box">

**🏇 磯貝さんなら理解しやすい例え**

デプロイ準備は**競走馬の出走準備**と同じですな！

- 健康チェック = セキュリティ監査
- 調教仕上げ = パフォーマンス最適化
- 装具点検 = 設定確認
- 出走登録 = 本番デプロイ

ルバーノを大レースに出走させる時の入念な準備と同様、アプリケーションも本番運用に向けて完璧に仕上げる必要があります！

</div>

---

### ステップ 5: パフォーマンス最適化

```python
# app/core/performance.py（新規作成）
from flask import g, request, current_app
from functools import wraps
import time
import psutil
import os
from datetime import datetime, timedelta

class PerformanceMonitor:
    """パフォーマンス監視"""

    def __init__(self):
        self.slow_queries = []
        self.memory_usage = []
        self.response_times = []

    def track_query_performance(self, query, duration):
        """クエリパフォーマンス追跡"""
        if duration > 0.1:  # 100ms以上のクエリを記録
            self.slow_queries.append({
                'query': str(query),
                'duration': duration,
                'timestamp': datetime.utcnow()
            })

            # 古い記録を削除（24時間以内のみ保持）
            cutoff = datetime.utcnow() - timedelta(hours=24)
            self.slow_queries = [q for q in self.slow_queries if q['timestamp'] > cutoff]

    def track_response_time(self, endpoint, duration):
        """レスポンス時間追跡"""
        self.response_times.append({
            'endpoint': endpoint,
            'duration': duration,
            'timestamp': datetime.utcnow()
        })

        # 最新1000件のみ保持
        if len(self.response_times) > 1000:
            self.response_times = self.response_times[-1000:]

    def get_system_stats(self):
        """システム統計取得"""
        return {
            'cpu_percent': psutil.cpu_percent(),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_usage': psutil.disk_usage('/').percent,
            'load_average': os.getloadavg() if hasattr(os, 'getloadavg') else [0, 0, 0]
        }

    def get_slow_queries(self, limit=10):
        """遅いクエリ取得"""
        return sorted(self.slow_queries, key=lambda x: x['duration'], reverse=True)[:limit]

def monitor_performance(f):
    """パフォーマンス監視デコレータ"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        start_time = time.time()

        try:
            result = f(*args, **kwargs)
            return result
        finally:
            duration = time.time() - start_time

            # レスポンス時間を記録
            if hasattr(current_app, 'performance_monitor'):
                current_app.performance_monitor.track_response_time(
                    request.endpoint, duration
                )

            # 遅いリクエストをログ
            if duration > 2.0:  # 2秒以上
                current_app.logger.warning(
                    f'Slow request: {request.endpoint} took {duration:.2f}s'
                )

    return decorated_function

# SQLAlchemy クエリ監視
from sqlalchemy import event
from sqlalchemy.engine import Engine

@event.listens_for(Engine, "before_cursor_execute")
def receive_before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    context._query_start_time = time.time()

@event.listens_for(Engine, "after_cursor_execute")
def receive_after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    total = time.time() - context._query_start_time

    # 遅いクエリをログ
    if total > 0.1 and hasattr(current_app, 'performance_monitor'):
        current_app.performance_monitor.track_query_performance(statement, total)
```

---

### ステップ 6: ヘルスチェック機能

```python
# app/routes/health.py（新規作成）
from flask import Blueprint, jsonify, current_app
from app import db
from app.models.user import User
from app.core.performance import PerformanceMonitor
import time
from datetime import datetime

health_bp = Blueprint('health', __name__, url_prefix='/health')

@health_bp.route('/')
def health_check():
    """基本ヘルスチェック"""
    try:
        # データベース接続チェック
        start_time = time.time()
        user_count = User.query.count()
        db_response_time = time.time() - start_time

        status = {
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'database': {
                'status': 'connected',
                'response_time': round(db_response_time * 1000, 2),  # ms
                'user_count': user_count
            },
            'version': '1.0.0'
        }

        return jsonify(status), 200

    except Exception as e:
        current_app.logger.error(f'Health check failed: {str(e)}')

        status = {
            'status': 'unhealthy',
            'timestamp': datetime.utcnow().isoformat(),
            'error': str(e)
        }

        return jsonify(status), 500

@health_bp.route('/detailed')
def detailed_health_check():
    """詳細ヘルスチェック"""
    try:
        # システム統計
        if hasattr(current_app, 'performance_monitor'):
            system_stats = current_app.performance_monitor.get_system_stats()
            slow_queries = current_app.performance_monitor.get_slow_queries(5)
        else:
            system_stats = {}
            slow_queries = []

        # データベースチェック
        start_time = time.time()
        user_count = User.query.count()
        db_response_time = time.time() - start_time

        status = {
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'database': {
                'status': 'connected',
                'response_time_ms': round(db_response_time * 1000, 2),
                'user_count': user_count
            },
            'system': system_stats,
            'performance': {
                'slow_queries_count': len(slow_queries),
                'slow_queries': slow_queries
            }
        }

        return jsonify(status), 200

    except Exception as e:
        current_app.logger.error(f'Detailed health check failed: {str(e)}')

        status = {
            'status': 'unhealthy',
            'timestamp': datetime.utcnow().isoformat(),
            'error': str(e)
        }

        return jsonify(status), 500

@health_bp.route('/readiness')
def readiness_check():
    """Kubernetes Readiness Probe用"""
    try:
        # データベース接続確認
        db.session.execute('SELECT 1')

        return jsonify({
            'status': 'ready',
            'timestamp': datetime.utcnow().isoformat()
        }), 200

    except Exception as e:
        return jsonify({
            'status': 'not_ready',
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 503

@health_bp.route('/liveness')
def liveness_check():
    """Kubernetes Liveness Probe用"""
    return jsonify({
        'status': 'alive',
        'timestamp': datetime.utcnow().isoformat()
    }), 200
```

---

### ステップ 7: デプロイ用スクリプト

```bash
#!/bin/bash
# scripts/deploy.sh（新規作成）

set -e  # エラー時に停止

echo "🚀 Starting deployment process..."

# 環境変数チェック
if [ -z "$SECRET_KEY" ]; then
    echo "❌ SECRET_KEY environment variable is not set"
    exit 1
fi

if [ -z "$DATABASE_URL" ]; then
    echo "❌ DATABASE_URL environment variable is not set"
    exit 1
fi

# 依存関係インストール
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# データベースマイグレーション
echo "🗄️ Running database migrations..."
flask db upgrade

# 静的ファイル準備
echo "📁 Preparing static files..."
# 必要に応じて静的ファイルの最適化

# セキュリティチェック
echo "🔒 Running security checks..."
python scripts/security_check.py

# パフォーマンステスト
echo "⚡ Running performance tests..."
python scripts/performance_test.py

# ヘルスチェック
echo "🏥 Running health check..."
python scripts/health_test.py

echo "✅ Deployment preparation complete!"
echo "📋 Post-deployment checklist:"
echo "   - Verify application is running"
echo "   - Check logs for errors"
echo "   - Monitor performance metrics"
echo "   - Validate security settings"
```

---

### ステップ 8: Docker ファイル

```dockerfile
# Dockerfile（新規作成）
FROM python:3.11-slim

# 作業ディレクトリ設定
WORKDIR /app

# システム依存関係インストール
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Python依存関係インストール
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# アプリケーションコピー
COPY . .

# 非rootユーザー作成
RUN useradd --create-home --shell /bin/bash app \
    && chown -R app:app /app
USER app

# ヘルスチェック
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# ポート公開
EXPOSE 5000

# 起動コマンド
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "--timeout", "120", "wsgi:app"]
```

---

### ステップ 9: Docker Compose 設定

```yaml
# docker-compose.yml（新規作成）
version: "3.8"

services:
  app:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - SECRET_KEY=${SECRET_KEY}
      - DATABASE_URL=postgresql://postgres:password@db:5432/redmine_clone
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - db
      - redis
    volumes:
      - ./logs:/app/logs
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=redmine_clone
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    restart: unless-stopped
    volumes:
      - redis_data:/data

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/ssl/certs
    depends_on:
      - app
    restart: unless-stopped

volumes:
  postgres_data:
  redis_data:
```

---

### ステップ 10: 本番用 Taskfile

```yaml
# Taskfile.yml に本番用タスクを追加
version: "3"

tasks:
  # 既存のタスク...

  # 本番環境用タスク
  prod-setup:
    desc: 本番環境セットアップ
    cmds:
      - echo "🔧 Setting up production environment..."
      - cp .env.example .env
      - echo "⚠️  Please edit .env with production values"

  security-check:
    desc: セキュリティチェック実行
    cmds:
      - python scripts/security_check.py

  performance-test:
    desc: パフォーマンステスト実行
    cmds:
      - python scripts/performance_test.py

  health-check:
    desc: ヘルスチェック実行
    cmds:
      - curl -f http://localhost:5000/health || echo "❌ Health check failed"

  deploy-prepare:
    desc: デプロイ準備
    deps: [security-check, performance-test]
    cmds:
      - echo "✅ Deployment preparation complete"

  docker-build:
    desc: Dockerイメージビルド
    cmds:
      - docker build -t redmine-clone:latest .

  docker-run:
    desc: Docker環境起動
    cmds:
      - docker-compose up -d

  docker-logs:
    desc: Dockerログ確認
    cmds:
      - docker-compose logs -f

  backup-db:
    desc: データベースバックアップ
    cmds:
      - mkdir -p backups
      - pg_dump $DATABASE_URL > backups/backup_$(date +%Y%m%d_%H%M%S).sql

  restore-db:
    desc: データベース復元
    cmds:
      - psql $DATABASE_URL < {{.CLI_ARGS}}
```

---

## ポイント解説

<div class="concept-box">

**🚀 デプロイ準備の重要要素**

1. **セキュリティ**: 本番環境用の強化されたセキュリティ設定
2. **監視**: ログ・パフォーマンス・ヘルスチェック機能
3. **自動化**: デプロイスクリプトと Docker 化
4. **復旧**: バックアップ・復元機能の準備

</div>

---

<div class="checkpoint">

**✅ 動作確認のチェックポイント**

1. 本番用設定が正しく動作するか
2. ヘルスチェックエンドポイントが応答するか
3. セキュリティ設定が適切に適用されているか
4. Docker コンテナが正常にビルド・起動するか

</div>

---

## 今日の成果

```bash
# 本番用設定確認
task prod-setup

# セキュリティチェック
task security-check

# ヘルスチェック
task health-check

# Docker環境テスト
task docker-build
task docker-run
```

**確認すること:**

1. http://localhost:5000/health でヘルスチェックが通る
2. ログが適切に出力される
3. セキュリティヘッダーが設定されている
4. パフォーマンス監視が動作している

---

## まとめ

- **設定最適化**: 本番環境用の適切な設定とセキュリティ強化
- **監視体制**: ログ・パフォーマンス・ヘルスチェック機能
- **自動化**: デプロイプロセスの自動化と Docker 化
- **運用準備**: バックアップ・復元・監視の仕組み

**明日**: いよいよ本番デプロイ実行！

---

**✅ デプロイ準備完了！本番環境への移行準備が整いました！**
