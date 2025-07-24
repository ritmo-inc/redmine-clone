# Day 29: 🌍 「世界デビュー準備！」デプロイ設定

---

## 今日のゴール

本番環境へのデプロイ準備を完了し、世界中の人がアクセスできる Web アプリケーションとして公開する準備を整える

---

## なぜこれを学ぶのか？

ローカル環境で動くアプリケーションを作ることと、本番環境で安全に動作させることは全く別のスキルです。セキュリティ、パフォーマンス、可用性を考慮した本番環境設定を学ぶことで、「趣味レベル」から「プロダクションレベル」へとステップアップできます。

**例え話**: 家で作った美味しい料理を、レストランで提供するレベルにするための「商品化プロセス」。食品安全、品質管理、効率的な提供システムが必要になります。

---

## 実装内容

### 1. 本番環境用設定ファイルの準備

```python
# config.py の本番環境拡張
"""
Day 29: 本番環境設定

【初心者向け解説】
開発環境と本番環境では、セキュリティやパフォーマンスの
要件が大きく異なります。
"""

import os
from datetime import timedelta

class Config:
    """基本設定"""
    # セキュリティキー（本番では環境変数から取得）
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'

    # データベース設定
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///site.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # メール設定
    MAIL_SERVER = os.environ.get('MAIL_SERVER') or 'localhost'
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 587)
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'true').lower() in ['true', 'on', '1']
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')

    # アップロード設定
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER') or 'app/static/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB制限

    # セッション設定
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)

    # ログ設定
    LOG_LEVEL = os.environ.get('LOG_LEVEL') or 'INFO'

    # Redis設定（キャッシュ用）
    REDIS_URL = os.environ.get('REDIS_URL') or 'redis://localhost:6379/0'


class DevelopmentConfig(Config):
    """開発環境設定"""
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get('DEV_DATABASE_URL') or 'sqlite:///dev.db'
    LOG_LEVEL = 'DEBUG'


class ProductionConfig(Config):
    """本番環境設定"""
    DEBUG = False

    # セキュリティ強化
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

    # データベース接続プール設定
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_timeout': 20,
        'pool_recycle': 300,
        'pool_pre_ping': True,
        'max_overflow': 20,
        'pool_size': 10
    }

    # 本番用データベース（PostgreSQL推奨）
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')

    # セキュリティヘッダー
    SECURITY_HEADERS = {
        'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
        'X-Content-Type-Options': 'nosniff',
        'X-Frame-Options': 'DENY',
        'X-XSS-Protection': '1; mode=block',
        'Content-Security-Policy': "default-src 'self'; script-src 'self' 'unsafe-inline' cdn.jsdelivr.net; style-src 'self' 'unsafe-inline' cdn.jsdelivr.net fonts.googleapis.com; font-src 'self' fonts.gstatic.com; img-src 'self' data: via.placeholder.com;"
    }


class TestingConfig(Config):
    """テスト環境設定"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False


# 環境設定の選択
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
```

### 2. 本番用アプリケーションファクトリーの強化

```python
# app/__init__.py の本番環境対応強化
"""
Day 29: 本番環境対応アプリケーションファクトリー

【初心者向け解説】
本番環境では、エラーハンドリング、ログ記録、セキュリティ対策を
強化する必要があります。
"""

import os
import logging
from logging.handlers import RotatingFileHandler, SMTPHandler
from flask import Flask, request, current_app
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_mail import Mail
from flask_migrate import Migrate
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_caching import Cache
import redis

# 拡張機能の初期化
db = SQLAlchemy()
login_manager = LoginManager()
mail = Mail()
migrate = Migrate()
limiter = Limiter(key_func=get_remote_address)
cache = Cache()

def create_app(config_name=None):
    """
    アプリケーションファクトリー関数
    本番環境に対応した設定を含む
    """
    app = Flask(__name__)

    # 設定の読み込み
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    from config import config
    app.config.from_object(config[config_name])

    # 拡張機能の初期化
    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)
    migrate.init_app(app, db)

    # レート制限の設定
    limiter.init_app(app)

    # キャッシュの設定
    cache.init_app(app, config={'CACHE_TYPE': 'redis',
                                'CACHE_REDIS_URL': app.config['REDIS_URL']})

    # ログイン設定
    login_manager.login_view = 'user.login'
    login_manager.login_message = 'このページにアクセスするにはログインが必要です。'
    login_manager.login_message_category = 'info'

    @login_manager.user_loader
    def load_user(user_id):
        from app.models.user import User
        return User.query.get(int(user_id))

    # ブループリントの登録
    from app.routes.main import bp as main_bp
    app.register_blueprint(main_bp)

    from app.routes.user import bp as user_bp
    app.register_blueprint(user_bp, url_prefix='/user')

    from app.routes.task import bp as task_bp
    app.register_blueprint(task_bp, url_prefix='/task')

    from app.routes.project import bp as project_bp
    app.register_blueprint(project_bp, url_prefix='/project')

    from app.routes.comment import bp as comment_bp
    app.register_blueprint(comment_bp, url_prefix='/comment')

    from app.routes.search import bp as search_bp
    app.register_blueprint(search_bp, url_prefix='/search')

    from app.routes.report import bp as report_bp
    app.register_blueprint(report_bp, url_prefix='/report')

    # エラーハンドリングの設定
    register_error_handlers(app)

    # セキュリティヘッダーの設定
    register_security_headers(app)

    # ログ設定
    configure_logging(app)

    # ヘルスチェックエンドポイント
    @app.route('/health')
    def health_check():
        """アプリケーションのヘルスチェック"""
        try:
            # データベース接続確認
            db.session.execute('SELECT 1')

            # Redis接続確認（キャッシュ）
            r = redis.from_url(app.config['REDIS_URL'])
            r.ping()

            return {'status': 'healthy', 'message': 'All systems operational'}, 200
        except Exception as e:
            current_app.logger.error(f'Health check failed: {str(e)}')
            return {'status': 'unhealthy', 'message': str(e)}, 500

    # アプリケーション情報
    @app.route('/info')
    def app_info():
        """アプリケーション情報（本番では無効化推奨）"""
        if app.config['DEBUG']:
            return {
                'name': 'TaskMaster Pro',
                'version': '1.0.0',
                'environment': config_name,
                'debug': app.config['DEBUG']
            }
        else:
            return {'message': 'Information not available in production'}, 404

    return app


def register_error_handlers(app):
    """エラーハンドラーの登録"""

    @app.errorhandler(404)
    def not_found_error(error):
        from flask import render_template
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        from flask import render_template
        db.session.rollback()
        current_app.logger.error(f'Server Error: {error}')
        return render_template('errors/500.html'), 500

    @app.errorhandler(403)
    def forbidden_error(error):
        from flask import render_template
        return render_template('errors/403.html'), 403

    @app.errorhandler(429)
    def ratelimit_handler(error):
        from flask import render_template, jsonify, request
        if request.is_json:
            return jsonify(error='Rate limit exceeded'), 429
        return render_template('errors/429.html'), 429


def register_security_headers(app):
    """セキュリティヘッダーの設定"""

    @app.after_request
    def set_security_headers(response):
        if app.config.get('SECURITY_HEADERS'):
            for header, value in app.config['SECURITY_HEADERS'].items():
                response.headers[header] = value

        # CSRF対策
        if not request.endpoint or not request.endpoint.startswith('api'):
            response.headers['X-Frame-Options'] = 'SAMEORIGIN'

        return response


def configure_logging(app):
    """ログ設定"""
    if not app.debug:
        # ファイルログの設定
        if not os.path.exists('logs'):
            os.mkdir('logs')

        file_handler = RotatingFileHandler(
            'logs/taskmaster.log',
            maxBytes=10240000,  # 10MB
            backupCount=10
        )
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)

        # メール通知の設定（重要なエラー用）
        if app.config.get('MAIL_SERVER'):
            auth = None
            if app.config.get('MAIL_USERNAME') or app.config.get('MAIL_PASSWORD'):
                auth = (app.config['MAIL_USERNAME'], app.config['MAIL_PASSWORD'])

            secure = None
            if app.config.get('MAIL_USE_TLS'):
                secure = ()

            mail_handler = SMTPHandler(
                mailhost=(app.config['MAIL_SERVER'], app.config['MAIL_PORT']),
                fromaddr='no-reply@' + app.config['MAIL_SERVER'],
                toaddrs=app.config.get('ADMIN_EMAIL', 'admin@example.com'),
                subject='TaskMaster Pro Application Error',
                credentials=auth,
                secure=secure
            )
            mail_handler.setLevel(logging.ERROR)
            app.logger.addHandler(mail_handler)

        app.logger.setLevel(logging.INFO)
        app.logger.info('TaskMaster Pro startup')
```

### 3. Docker 設定ファイル

```dockerfile
# Dockerfile
# Day 29: Docker設定

# 【初心者向け解説】
# Dockerを使ってアプリケーションをコンテナ化することで、
# 環境に依存しない一貫したデプロイが可能になります。

# Python 3.11の公式イメージを使用
FROM python:3.11-slim

# 作業ディレクトリの設定
WORKDIR /app

# システムの依存関係をインストール
RUN apt-get update && apt-get install -y \
    gcc \
    pkg-config \
    default-libmysqlclient-dev \
    && rm -rf /var/lib/apt/lists/*

# Pythonの依存関係ファイルをコピー
COPY requirements.txt .

# Pythonパッケージのインストール
RUN pip install --no-cache-dir -r requirements.txt

# アプリケーションコードをコピー
COPY . .

# 非rootユーザーの作成
RUN adduser --disabled-password --gecos '' appuser
RUN chown -R appuser:appuser /app
USER appuser

# ポート8000を公開
EXPOSE 8000

# ヘルスチェックの設定
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# アプリケーションの起動コマンド
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "4", "--timeout", "120", "wsgi:app"]
```

```yaml
# docker-compose.yml
# Day 29: Docker Compose設定

version: "3.8"

services:
  web:
    build: .
    ports:
      - "8000:8000"
    environment:
      - FLASK_ENV=production
      - DATABASE_URL=postgresql://taskmaster:password@db:5432/taskmaster_prod
      - REDIS_URL=redis://redis:6379/0
      - SECRET_KEY=${SECRET_KEY}
    volumes:
      - ./uploads:/app/uploads
      - ./logs:/app/logs
    depends_on:
      - db
      - redis
    restart: unless-stopped

  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=taskmaster_prod
      - POSTGRES_USER=taskmaster
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./init.sql:/docker-entrypoint-initdb.d/init.sql
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
      - ./uploads:/var/www/uploads
    depends_on:
      - web
    restart: unless-stopped

volumes:
  postgres_data:
  redis_data:
```

### 4. Nginx 設定ファイル

```nginx
# nginx.conf
# Day 29: Nginx設定

# 【初心者向け解説】
# Nginxをリバースプロキシとして使用し、
# 静的ファイルの配信とSSL終端を行います。

events {
    worker_connections 1024;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    # ログ設定
    log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" '
                    '"$http_user_agent" "$http_x_forwarded_for"';

    access_log /var/log/nginx/access.log main;
    error_log /var/log/nginx/error.log;

    # gzip圧縮
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript
               application/javascript application/xml+rss
               application/json application/xml;

    # セキュリティヘッダー
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

    # レート制限
    limit_req_zone $binary_remote_addr zone=login:10m rate=5r/m;
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;

    # HTTPからHTTPSへのリダイレクト
    server {
        listen 80;
        server_name your-domain.com www.your-domain.com;
        return 301 https://$server_name$request_uri;
    }

    # HTTPSサーバー設定
    server {
        listen 443 ssl http2;
        server_name your-domain.com www.your-domain.com;

        # SSL設定
        ssl_certificate /etc/nginx/ssl/cert.pem;
        ssl_certificate_key /etc/nginx/ssl/key.pem;
        ssl_session_timeout 1d;
        ssl_session_cache shared:SSL:50m;
        ssl_session_tickets off;

        # モダンなSSL設定
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384;
        ssl_prefer_server_ciphers off;

        # 静的ファイルの配信
        location /static/ {
            alias /var/www/static/;
            expires 1y;
            add_header Cache-Control "public, immutable";
        }

        location /uploads/ {
            alias /var/www/uploads/;
            expires 1M;
            add_header Cache-Control "public";
        }

        # ログイン画面のレート制限
        location /user/login {
            limit_req zone=login burst=3 nodelay;
            proxy_pass http://web:8000;
            include proxy_params;
        }

        # API エンドポイントのレート制限
        location /api/ {
            limit_req zone=api burst=20 nodelay;
            proxy_pass http://web:8000;
            include proxy_params;
        }

        # メインアプリケーション
        location / {
            proxy_pass http://web:8000;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;

            # タイムアウト設定
            proxy_connect_timeout 60s;
            proxy_send_timeout 60s;
            proxy_read_timeout 60s;
        }

        # ヘルスチェック
        location /health {
            proxy_pass http://web:8000/health;
            access_log off;
        }
    }
}
```

### 5. 本番用要件ファイル

```txt
# requirements-prod.txt
# Day 29: 本番環境用パッケージ

# 【初心者向け解説】
# 本番環境では、開発環境とは異なる
# パッケージやバージョンが必要になります。

# Flask core
Flask==2.3.3
Flask-SQLAlchemy==3.0.5
Flask-Login==0.6.3
Flask-Mail==0.9.1
Flask-Migrate==4.0.5

# Database
psycopg2-binary==2.9.7  # PostgreSQL用

# Security
Flask-Limiter==3.5.0
Flask-WTF==1.1.1
WTForms==3.0.1
Werkzeug==2.3.7

# Caching
Flask-Caching==2.1.0
redis==5.0.0

# Production server
gunicorn==21.2.0

# Monitoring and logging
psutil==5.9.5
prometheus-client==0.17.1

# Image processing
Pillow==10.0.0

# Date and time
python-dateutil==2.8.2

# Email validation
email-validator==2.0.0

# Environment management
python-dotenv==1.0.0

# Testing (optional for production)
pytest==7.4.2
pytest-flask==1.2.0
coverage==7.3.2
```

### 6. デプロイメントスクリプト

```bash
#!/bin/bash
# deploy.sh
# Day 29: デプロイメントスクリプト

# 【初心者向け解説】
# 本番環境へのデプロイを自動化するスクリプトです。
# 安全で確実なデプロイを実現します。

set -e  # エラー時に停止

echo "🚀 TaskMaster Pro デプロイメント開始"

# 環境変数の確認
if [ -z "$SECRET_KEY" ]; then
    echo "❌ エラー: SECRET_KEY環境変数が設定されていません"
    exit 1
fi

if [ -z "$DATABASE_URL" ]; then
    echo "❌ エラー: DATABASE_URL環境変数が設定されていません"
    exit 1
fi

# 1. 依存関係のインストール
echo "📦 依存関係をインストール中..."
pip install -r requirements-prod.txt

# 2. データベースマイグレーション
echo "🗄️ データベースマイグレーション実行中..."
flask db upgrade

# 3. 静的ファイルの収集（必要に応じて）
echo "📁 静的ファイルを準備中..."
mkdir -p /var/www/static
cp -r app/static/* /var/www/static/

# 4. アプリケーションのテスト
echo "🧪 アプリケーションテスト実行中..."
python -m pytest tests/ --verbose

# 5. 設定ファイルの確認
echo "⚙️ 設定を確認中..."
python -c "from app import create_app; app = create_app('production'); print('✅ 設定OK')"

# 6. ログディレクトリの作成
echo "📝 ログディレクトリを準備中..."
mkdir -p logs
chmod 755 logs

# 7. アップロードディレクトリの作成
echo "📁 アップロードディレクトリを準備中..."
mkdir -p uploads
chmod 755 uploads

# 8. Docker環境の場合
if command -v docker &> /dev/null; then
    echo "🐳 Dockerコンテナをビルド中..."
    docker-compose down
    docker-compose build
    docker-compose up -d

    # ヘルスチェック
    echo "🏥 ヘルスチェック実行中..."
    sleep 10
    curl -f http://localhost/health || {
        echo "❌ ヘルスチェック失敗"
        docker-compose logs
        exit 1
    }
else
    # 従来のデプロイ
    echo "🔄 Gunicornサーバーを再起動中..."
    pkill -f gunicorn || true
    sleep 5
    gunicorn --bind 0.0.0.0:8000 --workers 4 --daemon wsgi:app
fi

echo "✅ デプロイメント完了！"
echo "🌍 アプリケーションは https://your-domain.com でアクセス可能です"

# デプロイ後の確認
echo "🔍 最終確認中..."
sleep 5
curl -f http://localhost/health && echo "✅ アプリケーション正常動作中"
```

### 7. 環境変数設定例

```bash
# .env.production
# Day 29: 本番環境変数

# 【重要】本番環境では必ず安全な値に変更してください

# Flask設定
FLASK_ENV=production
SECRET_KEY=your-super-secure-secret-key-here

# データベース
DATABASE_URL=postgresql://user:password@localhost/taskmaster_prod

# Redis
REDIS_URL=redis://localhost:6379/0

# メール設定
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# 管理者メール
ADMIN_EMAIL=admin@your-domain.com

# セキュリティ設定
SESSION_COOKIE_SECURE=true
WTF_CSRF_TIME_LIMIT=3600

# ファイルアップロード
UPLOAD_FOLDER=/var/www/uploads
MAX_CONTENT_LENGTH=16777216

# ログレベル
LOG_LEVEL=INFO

# 監視設定
MONITORING_ENABLED=true
```

---

## ポイント解説

### 1. セキュリティの強化

**環境変数**: 秘密情報を環境変数で管理し、コードに含めない

**セキュリティヘッダー**: XSS、CSRF、クリックジャッキング対策

**レート制限**: DDoS 攻撃や総当たり攻撃の防止

### 2. 可用性の向上

**ヘルスチェック**: アプリケーションの稼働状況を監視

**プロセス管理**: Gunicorn でマルチプロセス対応

**ログ記録**: 問題の早期発見と原因調査

### 3. パフォーマンス最適化

**キャッシュシステム**: Redis でデータベース負荷軽減

**静的ファイル配信**: Nginx で効率的な配信

**gzip 圧縮**: 転送量削減でページ高速化

---

## デプロイ手順

### 1. 環境準備

```bash
# 本番サーバーでの準備
sudo apt update
sudo apt install python3 python3-pip postgresql redis-server nginx

# SSL証明書の取得（Let's Encrypt使用例）
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

### 2. アプリケーションデプロイ

```bash
# リポジトリをクローン
git clone https://github.com/your-username/taskmaster-pro.git
cd taskmaster-pro

# 環境変数を設定
cp .env.production.example .env
nano .env  # 本番用の値に編集

# デプロイスクリプト実行
chmod +x deploy.sh
./deploy.sh
```

### 3. 動作確認

```bash
# アプリケーションの確認
curl https://your-domain.com/health

# ログの確認
tail -f logs/taskmaster.log

# データベースの確認
psql -h localhost -U taskmaster -d taskmaster_prod -c "SELECT COUNT(*) FROM users;"
```

---

## 今日の成果

🌍 **世界デビュー準備完了！**

**完成した要素**:

- 本番環境用セキュリティ設定
- Docker による環境統一
- Nginx による高性能配信
- 自動デプロイメントシステム

**プロダクションレベル**: ★★★★★ - 企業レベルの本番環境対応

**明日への期待**: Day 30 では実際にデプロイして、世界中からアクセス可能なアプリケーションとして公開します！

---

## まとめ

- セキュリティを重視した本番環境設定を構築した
- Docker とオーケストレーションで安定したデプロイ環境を実現した
- 監視とログ記録で運用時の問題対応を可能にした
- 自動化されたデプロイプロセスで安全で確実な更新を実現した

**本番環境の重要性**: 開発環境で動くことと、本番環境で安全に動作することは全く別のスキル。今日で「プロダクションエンジニア」としての基礎を身につけました！
