# Day 20: 🌐 本番デプロイ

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

**開発したアプリケーションを実際に本番環境にデプロイし、世界中からアクセス可能にする**

---

## なぜこれを学ぶのか？

<div class="concept-box">

**🌐 本番公開の意義**

作ったアプリケーションを**実際に使ってもらう**最終ステップ！

- 実ユーザーによるテスト
- 実際の運用環境での動作確認
- フィードバック収集
- ポートフォリオとしての活用

</div>

---

## 実装内容

### ステップ 1: デプロイ先の選択と準備

複数のデプロイオプションを用意します。

```bash
# デプロイオプション比較
# 1. Heroku - 簡単だが有料
# 2. Railway - モダンで無料枠あり
# 3. Render - 無料でSSL対応
# 4. VPS (Digital Ocean) - 完全制御可能
# 5. Docker + クラウド - スケーラブル

# 今回はRender.comを使用（無料でHTTPS対応）
```

---

### ステップ 2: Render.com 用設定

```yaml
# render.yaml（新規作成）
services:
  # Webアプリケーション
  - type: web
    name: redmine-clone
    env: python
    plan: free
    buildCommand: |
      pip install -r requirements.txt
      flask db upgrade
    startCommand: gunicorn --bind 0.0.0.0:$PORT wsgi:app
    envVars:
      - key: FLASK_ENV
        value: production
      - key: SECRET_KEY
        generateValue: true
      - key: DATABASE_URL
        fromDatabase:
          name: redmine-clone-db
          property: connectionString
      - key: PYTHON_VERSION
        value: 3.11.0

  # PostgreSQLデータベース
  - type: pgsql
    name: redmine-clone-db
    plan: free
    databaseName: redmine_clone
    user: redmine_user
```

---

### ステップ 3: 本番用 requirements.txt

```txt
# requirements.txt（本番用最終版）
Flask==2.3.3
Flask-SQLAlchemy==3.0.5
Flask-Login==0.6.3
Flask-WTF==1.1.1
Flask-Migrate==4.0.5
WTForms==3.0.1
Werkzeug==2.3.7

# 本番環境用
gunicorn==21.2.0
psycopg2-binary==2.9.7
redis==5.0.1

# セキュリティ・監視
flask-limiter==3.3.1
python-dotenv==1.0.0

# パフォーマンス
SQLAlchemy==2.0.21
psutil==5.9.5

# 開発・テスト（本番では不要だが念のため）
pytest==7.4.2
pytest-flask==1.2.0
```

---

<div class="concept-box">

**🎯 デプロイプラットフォームの選択基準**

**Render.com の利点**:

- 無料プランでも HTTPS 対応
- PostgreSQL 無料枠
- GitHub 連携で自動デプロイ
- 設定が簡単
- SSL 証明書自動取得

**Railway や Heroku との違い**: より現代的なインフラ、設定ファイルベース

</div>

---

### ステップ 4: 本番用環境変数設定

```python
# app/__init__.py の本番用最終調整
import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect
from config import config

# 拡張機能初期化
db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()
csrf = CSRFProtect()

def create_app(config_name=None):
    """アプリケーションファクトリ"""
    app = Flask(__name__)

    # 設定読み込み
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    app.config.from_object(config[config_name])

    # 本番環境での追加設定
    if config_name == 'production':
        app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', '').replace('postgres://', 'postgresql://')
        app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')

        # Redis設定（セッション用）
        if os.environ.get('REDIS_URL'):
            app.config['SESSION_TYPE'] = 'redis'
            app.config['SESSION_REDIS'] = os.environ.get('REDIS_URL')

    # 拡張機能初期化
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    # Flask-Login設定
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'ログインが必要です'
    login_manager.login_message_category = 'info'

    @login_manager.user_loader
    def load_user(user_id):
        from app.models.user import User
        return User.query.get(int(user_id))

    # ブループリント登録
    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.user import user_bp
    from app.routes.project import project_bp
    from app.routes.task import task_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.report import report_bp
    from app.routes.health import health_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(project_bp)
    app.register_blueprint(task_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(report_bp)
    app.register_blueprint(health_bp)

    # 本番環境用セキュリティ設定
    if config_name == 'production':
        from app.core.security_enhanced import secure_headers_middleware
        app.after_request(secure_headers_middleware())

        # ログ設定
        from app.logging_config import setup_logging
        setup_logging(app)

    # パフォーマンス監視（本番環境のみ）
    if config_name == 'production':
        from app.core.performance import PerformanceMonitor
        app.performance_monitor = PerformanceMonitor()

    return app
```

---

### ステップ 5: デプロイ用データベース初期化

```python
# scripts/init_production_db.py（新規作成）
"""本番データベース初期化スクリプト"""

import os
import sys
from flask import Flask
from app import create_app, db
from app.models.user import User, UserRole
from app.models.project import Project
from werkzeug.security import generate_password_hash

def init_production_database():
    """本番データベースの初期化"""

    app = create_app('production')

    with app.app_context():
        # テーブル作成
        db.create_all()

        # 管理者ユーザー作成
        admin_email = os.environ.get('ADMIN_EMAIL', 'admin@example.com')
        admin_password = os.environ.get('ADMIN_PASSWORD', 'SecurePassword123!')

        admin_user = User.query.filter_by(email=admin_email).first()
        if not admin_user:
            admin_user = User(
                username='admin',
                email=admin_email,
                display_name='システム管理者',
                role=UserRole.ADMIN.value,
                is_active=True
            )
            admin_user.set_password(admin_password)

            db.session.add(admin_user)
            print(f"✅ 管理者ユーザーを作成しました: {admin_email}")
        else:
            print(f"ℹ️  管理者ユーザーは既に存在します: {admin_email}")

        # デモプロジェクト作成
        demo_project = Project.query.filter_by(name='デモプロジェクト').first()
        if not demo_project:
            demo_project = Project(
                name='デモプロジェクト',
                description='アプリケーションのデモンストレーション用プロジェクト',
                created_by=admin_user.id,
                is_active=True
            )
            db.session.add(demo_project)
            print("✅ デモプロジェクトを作成しました")

        # コミット
        db.session.commit()
        print("✅ データベース初期化完了")

if __name__ == '__main__':
    init_production_database()
```

---

### ステップ 6: GitHub Actions 自動デプロイ

```yaml
# .github/workflows/deploy.yml（新規作成）
name: Deploy to Production

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest

    services:
      postgres:
        image: postgres:13
        env:
          POSTGRES_PASSWORD: postgres
          POSTGRES_DB: test_db
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 5432:5432

    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: "3.11"

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt
          pip install pytest pytest-flask

      - name: Run tests
        env:
          DATABASE_URL: postgresql://postgres:postgres@localhost:5432/test_db
          FLASK_ENV: testing
        run: |
          pytest tests/ -v

      - name: Security scan
        run: |
          pip install safety bandit
          safety check
          bandit -r app/ -f json

  deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'

    steps:
      - uses: actions/checkout@v3

      - name: Deploy to Render
        env:
          RENDER_API_KEY: ${{ secrets.RENDER_API_KEY }}
          RENDER_SERVICE_ID: ${{ secrets.RENDER_SERVICE_ID }}
        run: |
          curl -X POST \
            -H "Accept: application/json" \
            -H "Authorization: Bearer $RENDER_API_KEY" \
            "https://api.render.com/v1/services/$RENDER_SERVICE_ID/deploys"
```

---

<div class="example-box">

**🏇 磯貝さんなら理解しやすい例え**

本番デプロイは**競走馬を JRA のレースに出走させる**ことと同じですな！

- 健康診断 = テスト実行
- JRA 登録 = ドメイン取得
- 馬運車輸送 = ファイルアップロード
- 最終検査 = デプロイ後確認

ルバーノを初めて大きなレースに送り出す時の緊張感と興奮、まさにその瞬間です！

</div>

---

### ステップ 7: デプロイ手順書

````markdown
# 本番デプロイ手順

## 事前準備

1. **Render.com アカウント作成**

   - https://render.com でアカウント作成
   - GitHub と連携

2. **GitHub 設定**
   ```bash
   # リポジトリをGitHubにプッシュ
   git add .
   git commit -m "Production ready"
   git push origin main
   ```
````

3. **環境変数準備**
   - `SECRET_KEY`: 強力なランダム文字列
   - `ADMIN_EMAIL`: 管理者メールアドレス
   - `ADMIN_PASSWORD`: 管理者パスワード

## デプロイ実行

### 1. データベース作成

1. Render.com ダッシュボードで「New」→「PostgreSQL」
2. 名前: `redmine-clone-db`
3. プラン: Free
4. 作成後、接続情報をメモ

### 2. Web サービス作成

1. 「New」→「Web Service」
2. GitHub リポジトリを選択
3. 設定:
   - Name: `redmine-clone`
   - Environment: Python 3
   - Build Command: `pip install -r requirements.txt && flask db upgrade`
   - Start Command: `gunicorn --bind 0.0.0.0:$PORT wsgi:app`

### 3. 環境変数設定

```
FLASK_ENV=production
SECRET_KEY=your-secret-key-here
DATABASE_URL=postgresql://[generated-by-render]
ADMIN_EMAIL=your-email@example.com
ADMIN_PASSWORD=YourSecurePassword123!
```

### 4. デプロイ実行

1. 「Create Web Service」クリック
2. 自動デプロイ開始
3. ログを確認

### 5. 初期設定

```bash
# データベース初期化（必要に応じて）
curl -X POST https://your-app.onrender.com/admin/init-db
```

## デプロイ後確認

1. **ヘルスチェック**

   ```bash
   curl https://your-app.onrender.com/health
   ```

2. **機能確認**

   - ユーザー登録・ログイン
   - プロジェクト作成
   - タスク管理
   - レポート表示

3. **パフォーマンス確認**
   - レスポンス時間
   - エラーログ
   - メモリ使用量

## トラブルシューティング

### よくある問題

1. **データベース接続エラー**

   ```
   解決策: DATABASE_URLが正しく設定されているか確認
   ```

2. **静的ファイル 404 エラー**

   ```
   解決策: WhiteNoiseが正しくインストールされているか確認
   ```

3. **メモリ不足エラー**
   ```
   解決策: 無料プランの制限内に収まるよう最適化
   ```

````

---

### ステップ8: 本番監視ダッシュボード

```python
# app/routes/admin.py に監視機能を追加
@admin_bp.route('/monitoring')
@login_required
@requires_permission(Permission.ADMIN_SETTINGS)
def monitoring():
    """本番監視ダッシュボード"""

    # システム統計
    system_stats = {}
    if hasattr(current_app, 'performance_monitor'):
        system_stats = current_app.performance_monitor.get_system_stats()

    # データベース統計
    from app.models.user import User
    from app.models.project import Project
    from app.models.task import Task

    db_stats = {
        'users': User.query.count(),
        'projects': Project.query.count(),
        'tasks': Task.query.count(),
        'active_users': User.query.filter_by(is_active=True).count()
    }

    # 最近のエラーログ
    error_logs = []
    try:
        with open('logs/errors.log', 'r') as f:
            lines = f.readlines()
            error_logs = lines[-10:]  # 最新10件
    except FileNotFoundError:
        error_logs = ['ログファイルが見つかりません']

    return render_template('admin/monitoring.html',
                         system_stats=system_stats,
                         db_stats=db_stats,
                         error_logs=error_logs)
````

---

### ステップ 9: カスタムドメイン設定

```bash
# カスタムドメイン設定手順

# 1. ドメイン取得（例: your-domain.com）

# 2. DNS設定
# Aレコード: your-domain.com → Renderの提供するIP
# CNAMEレコード: www.your-domain.com → your-app.onrender.com

# 3. Render設定
# Settings → Custom Domains → Add Custom Domain
# your-domain.com を追加
# SSL証明書の自動取得を有効化

# 4. 確認
curl https://your-domain.com/health
```

---

### ステップ 10: 本番運用チェックリスト

```markdown
# 本番運用チェックリスト

## デプロイ完了後

### 🔒 セキュリティ確認

- [ ] HTTPS 通信確認
- [ ] セキュリティヘッダー確認
- [ ] 管理者アカウントセキュリティ確認
- [ ] CSRF 保護動作確認

### 📊 機能確認

- [ ] ユーザー登録・ログイン
- [ ] プロジェクト作成・編集
- [ ] タスク管理機能
- [ ] レポート表示
- [ ] 権限制御

### ⚡ パフォーマンス確認

- [ ] ページ読み込み速度
- [ ] データベースクエリ最適化
- [ ] メモリ使用量
- [ ] レスポンス時間

### 🔧 運用機能確認

- [ ] ヘルスチェック API
- [ ] ログ出力
- [ ] エラー監視
- [ ] バックアップ設定

### 📱 ユーザビリティ確認

- [ ] モバイル表示
- [ ] ブラウザ互換性
- [ ] アクセシビリティ
- [ ] 日本語表示

## 継続的監視項目

### 毎日

- [ ] エラーログ確認
- [ ] レスポンス時間確認
- [ ] ヘルスチェック確認

### 毎週

- [ ] セキュリティアップデート確認
- [ ] パフォーマンス分析
- [ ] ユーザーフィードバック確認

### 毎月

- [ ] データベースバックアップ確認
- [ ] セキュリティ監査
- [ ] 依存関係アップデート
```

---

## ポイント解説

<div class="concept-box">

**🌐 本番デプロイの成功要因**

1. **段階的アプローチ**: テスト → ステージング → 本番の順次展開
2. **自動化**: CI/CD パイプラインによる品質保証
3. **監視体制**: ログ・メトリクス・アラートの整備
4. **障害対応**: ロールバック手順とトラブルシューティング

</div>

---

<div class="checkpoint">

**✅ デプロイ成功確認のチェックポイント**

1. アプリケーションが HTTPS でアクセス可能
2. 全機能が本番環境で正常動作
3. ヘルスチェックエンドポイントが応答
4. 監視・ログ機能が動作

</div>

---

## 今日の成果

```bash
# デプロイ準備確認
task deploy-prepare

# ヘルスチェック
curl https://your-app.onrender.com/health

# 機能確認
curl https://your-app.onrender.com/

# 監視ダッシュボード確認
# https://your-app.onrender.com/admin/monitoring
```

**確認すること:**

1. https://your-app.onrender.com でアプリケーションにアクセス
2. 全機能が正常に動作する
3. ヘルスチェックが通る
4. ログが正常に出力される

---

## まとめ

- **本番公開**: 開発したアプリケーションを世界に公開
- **継続監視**: ヘルスチェック・ログ・パフォーマンス監視
- **運用体制**: 障害対応とメンテナンスの準備
- **成功体験**: 自分の作品が実際に使える状態に

**明日**: 最終確認と完成祝賀！21 日間の総まとめ

---

**🎉 本番デプロイ完了！あなたのアプリケーションが世界中からアクセス可能になりました！**
