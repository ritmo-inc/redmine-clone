---
marp: true
theme: default
class:
  - lead
  - invert

style: |
  .deploy-hero {
    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin: 20px 0;
    text-align: center;
    box-shadow: 0 8px 32px rgba(16, 185, 129, 0.3);
  }
  .feature-card {
    background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
    border: 2px solid #10b981;
    border-radius: 12px;
    padding: 20px;
    margin: 15px 0;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
  }
  .code-block {
    background: #0f172a;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 20px;
    margin: 15px 0;
    font-family: 'JetBrains Mono', monospace;
  }
  .warning {
    background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
    color: white;
    padding: 15px;
    border-radius: 8px;
    margin: 15px 0;
  }
---

# Day 19: 🚀 Render デプロイ準備

<div class="deploy-hero">
  <h2>🌐 世界に公開する準備</h2>
  <p>本番環境での動作に必要な設定を整えよう</p>
</div>

---

## 今日学ぶこと 🎯

Render でのデプロイに必要なファイルと設定を準備し、本番環境で安全に動作するアプリケーションに仕上げます。

---

### 📊 実装ステップ一覧

| パート | 内容 | ステップ数 | 所要時間 |
|--------|------|-----------|----------|
| **Part 1** | 本番用設定追加 | 2ステップ | 20分 |
| **Part 2** | render.yaml作成 | 2ステップ | 15分 |
| **Part 3** | ビルドスクリプト | 2ステップ | 20分 |
| **Part 4** | 依存関係更新 | 1ステップ | 10分 |
| **Part 5** | セキュリティ強化 | 3ステップ | 25分 |
| **合計** | - | **10ステップ** | **約90分** |

---

### 🌍 デプロイ環境概要

| 環境 | データベース | サーバー | セキュリティ |
|------|------------|--------|------------|
| **開発** | SQLite | Flask dev server | 簡易設定 |
| **本番** | PostgreSQL | Gunicorn + Render | フルセキュリティ |

---

### 📁 デプロイ設定ファイル

| ファイル名 | 用途 | 必須項目 |
|-----------|------|----------|
| **render.yaml** | インフラ定義 | データベース・サービス設定 |
| **build.sh** | ビルドスクリプト | 依存インストール・DBマイグレーション |
| **requirements.txt** | Python依存 | 本番用ライブラリ |
| **gunicorn.conf.py** | WSGI設定 | パフォーマンス最適化 |
| **.env.example** | 環境変数例 | 必要な設定項目 |

---

### 🔒 セキュリティ強化項目

| セキュリティ項目 | 実装方法 | 効果 |
|-----------------|----------|------|
| **HTTPS強制** | Strict-Transport-Security | 通信暗号化 |
| **XSS保護** | X-XSS-Protection | スクリプトインジェクション防止 |
| **CSRF保護** | Flask-WTF | クロスサイト攻撃防止 |
| **環境変数検証** | 必須項目チェック | 設定ミス防止 |

---

### ⚙️ パフォーマンス最適化

| 最適化項目 | 設定値 | 効果 |
|------------|-------|------|
| **Worker数** | CPUコア数 × 2 + 1 | 並行処理性能向上 |
| **タイムアウト** | 30秒 | レスポンシブ性確保 |
| **コネクション** | keep-alive | リソース効率化 |
| **ログレベル** | INFO | 適切なログ出力 |

---

## なぜこれを学ぶのか？

作成したアプリケーションを**世界中からアクセス可能**にするため、本番環境用の設定が必要です。開発環境とは異なり、セキュリティや性能を重視した設定に変更します。

---

## 実装内容

### ステップ 1: 本番用設定の追加

まず、本番環境用の設定クラスを追加します：

```python
# config.py に本番設定を追加
import os
from datetime import timedelta

class Config:
    """基本設定"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # セッション設定（セキュリティ強化）
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    SESSION_COOKIE_HTTPONLY = True  # XSS対策
    SESSION_COOKIE_SAMESITE = 'Lax'  # CSRF対策

class DevelopmentConfig(Config):
    """開発環境設定"""
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///instance/site.db'

class ProductionConfig(Config):
    """本番環境設定（Render用）"""
    DEBUG = False

    # RenderのPostgreSQLデータベース
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')

    # セキュリティ強化
    SESSION_COOKIE_SECURE = True  # HTTPS必須

    # ログ設定
    LOG_TO_STDOUT = True

# 環境に応じた設定選択
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
```

### ステップ 2: render.yaml 設定ファイルの作成

Render では`render.yaml`でインフラを定義できます：

```yaml
# render.yaml（新規作成）
databases:
  - name: redmine-clone-db
    databaseName: redmine_clone
    user: redmine_user
    region: oregon

services:
  - type: web
    name: redmine-clone
    runtime: python3
    buildCommand: "./build.sh"
    startCommand: "gunicorn wsgi:app"
    plan: free
    region: oregon
    envVars:
      - key: FLASK_ENV
        value: production
      - key: DATABASE_URL
        fromDatabase:
          name: redmine-clone-db
          property: connectionString
      - key: SECRET_KEY
        generateValue: true
      - key: PYTHON_VERSION
        value: 3.11.0
```

### ステップ 3: ビルドスクリプトの作成

```bash
#!/usr/bin/env bash
# build.sh（新規作成）

set -o errexit  # エラー時に停止

# Pythonの依存関係をインストール
pip install --upgrade pip
pip install -r requirements.txt

# データベースのマイグレーション
flask db upgrade

# 初期データがあれば挿入
if [ "$FLASK_ENV" = "production" ]; then
    python -c "
from app import create_app, db
from app.models.user import User
import os

app = create_app()
with app.app_context():
    # 管理者ユーザーが存在しなければ作成
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@example.com',
            display_name='システム管理者',
            is_admin=True
        )
        admin.set_password(os.environ.get('ADMIN_PASSWORD', 'admin123'))
        db.session.add(admin)
        db.session.commit()
        print('管理者ユーザーを作成しました')
"
fi
```

### ステップ 4: 本番用依存関係の更新

```toml
# pyproject.toml の依存関係を更新
[tool.poetry.dependencies]
python = "^3.11"
flask = "^3.0.0"
flask-sqlalchemy = "^3.1.0"
flask-migrate = "^4.0.5"
flask-login = "^0.6.3"
flask-wtf = "^1.2.0"
wtforms = "^3.1.0"
email-validator = "^2.1.0"
gunicorn = "^21.2.0"    # 本番用WSGIサーバー
psycopg2-binary = "^2.9.9"  # PostgreSQL用
python-dotenv = "^1.0.0"

[tool.poetry.group.dev.dependencies]
pytest = "^7.4.0"
pytest-flask = "^1.3.0"
flake8 = "^6.1.0"
black = "^23.9.0"
```

### ステップ 5: 環境変数設定ファイル

```bash
# .env.example（新規作成）
# 本番環境で必要な環境変数の例

# 必須設定
SECRET_KEY=your-secret-key-here
FLASK_ENV=production

# データベース（Renderで自動設定）
DATABASE_URL=postgresql://user:password@host:port/database

# 管理者設定
ADMIN_PASSWORD=secure-admin-password

# オプション設定
LOG_LEVEL=INFO
```

### ステップ 6: Gunicorn 設定の最適化

既存の`gunicorn.conf.py`を本番用に最適化：

```python
# gunicorn.conf.py を更新
import os
import multiprocessing

# サーバー設定
bind = f"0.0.0.0:{os.environ.get('PORT', 5000)}"
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 100

# パフォーマンス設定
preload_app = True
timeout = 30
keepalive = 2
user = None
group = None

# ログ設定
accesslog = "-"  # stdout
errorlog = "-"   # stderr
loglevel = os.environ.get('LOG_LEVEL', 'info').lower()
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# セキュリティ
limit_request_line = 4096
limit_request_fields = 100
limit_request_field_size = 8190

def when_ready(server):
    server.log.info("Server is ready. Spawning workers")

def worker_int(worker):
    worker.log.info("worker received INT or QUIT signal")

def pre_fork(server, worker):
    server.log.info("Worker spawned (pid: %s)", worker.pid)
```

### ステップ 7: セキュリティ強化

```python
# app/core/security.py（新規作成）
from flask import current_app
import os
import secrets

def generate_secret_key():
    """セキュアなシークレットキーを生成"""
    return secrets.token_urlsafe(32)

def validate_environment():
    """本番環境の必須設定をチェック"""
    required_vars = [
        'SECRET_KEY',
        'DATABASE_URL',
    ]

    missing_vars = []
    for var in required_vars:
        if not os.environ.get(var):
            missing_vars.append(var)

    if missing_vars:
        raise EnvironmentError(
            f"Missing required environment variables: {', '.join(missing_vars)}"
        )

def setup_security_headers(app):
    """セキュリティヘッダーを設定"""
    @app.after_request
    def add_security_headers(response):
        # XSS保護
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'

        # HTTPS強制（本番環境のみ）
        if current_app.config.get('ENV') == 'production':
            response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'

        return response
```

### ステップ 8: アプリケーション初期化の更新

```python
# app/__init__.py を更新
def create_app(config_name=None):
    app = Flask(__name__)

    # 設定の読み込み
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    app.config.from_object(config[config_name])

    # 本番環境でのセキュリティチェック
    if config_name == 'production':
        from app.core.security import validate_environment, setup_security_headers
        validate_environment()
        setup_security_headers(app)

    # 既存の初期化処理...
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    return app
```

### ステップ 9: Taskfile.yml にデプロイタスクを追加

```yaml
# Taskfile.yml にデプロイ関連タスクを追加
tasks:
  # 既存のタスク...

  deploy-check:
    desc: デプロイ前チェック
    cmds:
      - echo "デプロイ前チェックを実行中..."
      - python -c "from app.core.security import validate_environment; validate_environment()" || echo "環境変数を確認してください"
      - task lint
      - task test
      - echo "✅ デプロイ準備完了"

  build-production:
    desc: 本番用ビルド
    cmds:
      - echo "本番用ビルドを実行中..."
      - chmod +x build.sh
      - FLASK_ENV=production python -c "from app import create_app; app = create_app('production'); print('✅ 本番設定が正常です')"

  local-production:
    desc: ローカルで本番設定テスト
    env:
      FLASK_ENV: production
      SECRET_KEY: test-secret-key
      DATABASE_URL: sqlite:///test_production.db
    cmds:
      - echo "ローカル本番環境テスト中..."
      - flask db upgrade
      - gunicorn wsgi:app --bind 127.0.0.1:8000 --timeout 10 &
      - sleep 3
      - curl http://127.0.0.1:8000 || echo "サーバー起動を確認してください"
      - pkill -f gunicorn
```

---

## ポイント解説

**Render デプロイの重要な概念**

1. **Infrastructure as Code**: `render.yaml`でインフラを定義
2. **環境変数**: 機密情報は環境変数で管理
3. **自動データベース**: PostgreSQL が自動でプロビジョニング
4. **セキュリティ**: HTTPS とセキュリティヘッダーが自動

デプロイは引っ越しの準備と同じです。**適切な準備と設定により、安全でスムーズな移行**が実現できます。

---

## 今日の成果確認

このステップで学んだ機能の動作確認：

| 確認項目 | コマンド | 期待する動作 |
|---------|---------|-------------|
| **本番設定検証** | `python -c "from config import ProductionConfig"` | 設定が正常に読み込まれる |
| **環境変数チェック** | `task deploy-check` | 必須設定の検証が動作する |
| **セキュリティヘッダー** | curlでレスポンス確認 | セキュリティヘッダーが設定されている |
| **Gunicorn起動** | `task local-production` | 本番モードで正常起動できる |
| **ビルドスクリプト** | `./build.sh` | エラーなく完了する |

**実行コマンド:**
```bash
# デプロイ準備チェック
task deploy-check

# ローカル本番環境テスト
task local-production
```

---

## まとめ

- **Render 特化設定**: Docker ではなく Python ネイティブデプロイ
- **セキュリティ強化**: 本番環境に必要なセキュリティ設定
- **自動化**: render.yaml とビルドスクリプトで再現可能なデプロイ
- **検証機能**: デプロイ前の自動チェック

明日は実際に Render へデプロイして、アプリケーションを公開します！
