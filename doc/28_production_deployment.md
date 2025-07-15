# Day 28: 本番環境デプロイとモニタリング

## 今日のゴール

Render.com への本番デプロイを実行し、運用監視とメンテナンス体制を構築します。

## なぜこれを学ぶのか？

開発したアプリケーションを実際に使ってもらうには、本番環境への適切なデプロイが必要です。また、安定運用のためのモニタリング体制も重要です。

## 実装内容

### 1. Render.com デプロイの実行

既に準備済みの `render.yaml` を使用してデプロイを行います。

```yaml
# render.yaml（準備済み）
services:
  - type: web
    name: redmine-clone
    runtime: python
    buildCommand: |
      pip install --upgrade pip
      pip install poetry
      poetry config virtualenvs.create false
      poetry install --no-dev
      mkdir -p instance logs uploads
      python init_db.py
    startCommand: gunicorn -c gunicorn.conf.py "app:create_app()"
    envVars:
      - key: PYTHON_VERSION
        value: 3.11.11
      - key: DATABASE_URL
        value: sqlite:///instance/site.db
      - key: SECRET_KEY
        value: "render-deployment-fixed-key-for-testing-only"
      - key: FLASK_ENV
        value: production
```

### 2. 環境変数の本番設定

```python
# config.py にて本番環境設定を確認
class ProductionConfig(Config):
    """本番環境設定"""
    DEBUG = False
    TESTING = False

    # セキュリティ設定
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

    # ログ設定
    LOG_LEVEL = 'INFO'
    LOG_FILE = 'logs/production.log'
```

### 3. ヘルスチェック機能の実装

```python
# app/__init__.py にて
@app.route('/health')
def health_check():
    """ヘルスチェックエンドポイント"""
    try:
        # データベース接続確認
        db.session.execute('SELECT 1')

        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'version': '1.0.0'
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500
```

### 4. ログ監視の設定

```python
# app/logging_config.py にて実装済み
def setup_logging(app):
    """本番環境用ログ設定"""
    if not app.debug:
        # ファイルログハンドラー
        file_handler = RotatingFileHandler(
            'logs/redmine_clone.log',
            maxBytes=10240000,
            backupCount=10
        )
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)

        app.logger.setLevel(logging.INFO)
        app.logger.info('Redmine Clone startup')
```

### 5. パフォーマンス監視

```python
# app/core/performance.py にて実装済み
def performance_monitor_middleware(app):
    """パフォーマンス監視ミドルウェア"""
    @app.before_request
    def before_request():
        request.start_time = time.time()

    @app.after_request
    def after_request(response):
        duration = time.time() - request.start_time

        # 遅いリクエストをログに記録
        if duration > 2.0:  # 2秒以上
            app.logger.warning(
                f'Slow request: {request.method} {request.path} '
                f'took {duration:.2f}s'
            )

        return response
```

## ポイント解説

### デプロイ戦略

本番デプロイでは以下を考慮します：

1. **段階的デプロイ**: まずステージング環境でテスト
2. **ロールバック計画**: 問題発生時の復旧手順
3. **監視体制**: システムの健全性を常時監視

### 運用監視のポイント

- **可用性監視**: システムが正常に動作しているか
- **パフォーマンス監視**: レスポンス時間やリソース使用量
- **エラー監視**: エラー発生の早期検知

### セキュリティ対策

本番環境では特に以下のセキュリティ対策が重要：

- **HTTPS 化**: SSL/TLS 通信の強制
- **セキュリティヘッダー**: XSS、CSRF 対策
- **認証強化**: パスワードポリシーの厳格化

## 今日の成果

デプロイ後、以下を確認してください：

1. Render.com でアプリケーションが正常に起動していること
2. ヘルスチェックエンドポイントが応答すること
3. ログが適切に出力されていること
4. 基本的な機能が本番環境で動作すること

## デプロイ手順

1. GitHub リポジトリを Render.com に接続
2. `render.yaml` の設定を確認
3. 環境変数を本番用に設定
4. デプロイを実行
5. 動作確認とモニタリング開始

## まとめ

- Render.com への本番デプロイを実行
- 運用監視とヘルスチェックを実装
- セキュリティ強化とパフォーマンス監視を設定

## 更新履歴

- Day 28: 初版作成
