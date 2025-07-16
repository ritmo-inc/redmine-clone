# Day 28: Render.com へのデプロイ

## 今日のゴール

完成したタスク管理アプリケーションを Render.com にデプロイし、実際にインターネットで使える状態にします。

## なぜこれを学ぶのか？

Web アプリケーションは、インターネットで公開して初めて意味を持ちます。今日は、作ったアプリを世界に公開する方法を学びます。

## 実装手順

### 1. Render.com アカウントの作成

1. [Render.com](https://render.com) にアクセス
2. 「Sign Up」をクリック
3. GitHub アカウントでサインアップ

Render.com は初心者にとって最も簡単で確実なデプロイ方法の一つです。まるで **宅配便を送る** ように、自分の作品を世界中に届けることができます。

## 実装内容

### 1. Render.com アカウント準備

まず、無料アカウントを作成します：

1. **Render.com にアクセス**

   - https://render.com にアクセス
   - 「Get Started」をクリック
   - GitHub アカウントで登録（推奨）

2. **GitHub リポジトリの準備**
   ```bash
   # 最新の変更をプッシュ
   git add .
   git commit -m "準備完了：本番デプロイ用"
   git push origin main
   ```

### 2. デプロイ設定ファイルの確認

プロジェクトにはすでに準備済みの設定があります：

```yaml
# render.yaml（確認）
services:
  - type: web
    name: redmine-clone-app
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
      - key: DATABASE_URL
        value: sqlite:///instance/site.db
      - key: SECRET_KEY
        generateValue: true
      - key: FLASK_ENV
        value: production
```

### 3. Render.com でのデプロイ手順

**ステップ 1: New Web Service 作成**

1. Render ダッシュボードで「New +」をクリック
2. 「Web Service」を選択
3. GitHub リポジトリを選択

**ステップ 2: 基本設定**

- **Name**: `redmine-clone-app`（任意の名前）
- **Runtime**: `Python 3`
- **Build Command**:
  ```bash
  pip install --upgrade pip && pip install poetry && poetry config virtualenvs.create false && poetry install --no-dev && mkdir -p instance logs uploads && python init_db.py
  ```
- **Start Command**:
  ```bash
  gunicorn -c gunicorn.conf.py "app:create_app()"
  ```

**ステップ 3: 環境変数設定**

- `SECRET_KEY`: 「Generate」ボタンで自動生成
- `FLASK_ENV`: `production`
- `DATABASE_URL`: `sqlite:///instance/site.db`

### 4. デプロイ実行と確認

1. **「Create Web Service」をクリック**

   - デプロイが自動的に開始されます
   - ログを確認しながら進行状況を監視

2. **デプロイ完了後の確認**

   ```
   ✅ Build successful
   ✅ Deploy successful
   ✅ Service is live
   ```

3. **アクセス確認**
   - Render が提供する URL にアクセス
   - ログイン画面が表示されることを確認
   - 基本機能が動作することをテスト

### 5. 簡単な監視設定

```python
# app/__init__.py（確認済み）
@app.route('/health')
def health_check():
    """シンプルなヘルスチェック"""
    return {'status': 'ok', 'message': 'Application is running'}, 200
```

Render では自動的に：

- アプリケーションの生存監視
- 障害時の自動復旧
- HTTPS 化（SSL 証明書自動設定）

が提供されます。

## ポイント解説

### Render.com を選ぶ理由

1. **初心者に優しい**: 複雑な設定が不要
2. **自動 HTTPS**: SSL 証明書が自動で設定される
3. **無料プラン**: 学習用途には十分
4. **Git 連携**: プッシュするだけで自動デプロイ

### デプロイの流れ

今回のデプロイは以下の手順で進みます：

```
1. GitHubにプッシュ
     ↓
2. Renderがソースを取得
     ↓
3. 依存関係をインストール
     ↓
4. データベースを初期化
     ↓
5. アプリケーションを起動
     ↓
6. 世界中からアクセス可能に！
```

### 本番環境の特徴

- **安定性**: 24 時間稼働
- **セキュリティ**: HTTPS 通信で保護
- **スケーラビリティ**: アクセス増加に自動対応
- **メンテナンス性**: ログ監視とエラー追跡

## 今日の成果

デプロイ完了後、以下を確認してください：

### 1. 基本動作テスト

```
✅ アプリケーションが正常に起動
✅ ログイン機能が動作
✅ プロジェクト作成が可能
✅ タスク管理が機能
✅ 時間記録が動作
```

### 2. URL 確認

- Render 提供の URL: `https://your-app-name.onrender.com`
- カスタムドメイン設定（オプション）

### 3. パフォーマンス確認

- 初回アクセス: 少し時間がかかる場合あり（無料プランの制限）
- 2 回目以降: 通常速度で動作

## トラブルシューティング

### よくある問題と解決方法

**1. ビルドエラーが発生する場合**

```bash
# 依存関係を再確認
poetry install
poetry export -f requirements.txt --output requirements.txt
```

**2. データベースエラーが発生する場合**

- SQLite ファイルの権限を確認
- `instance`ディレクトリの作成を確認

**3. 環境変数が設定されていない場合**

- Render ダッシュボードで環境変数を再確認
- 必要に応じて値を更新

## まとめ

- **Render.com** を使った実践的なデプロイ方法を習得
- GitHub と連携した **自動デプロイ** の仕組みを理解
- 本番環境での **基本的な監視** 方法を学習
- インターネットで実際に使える **Web アプリケーションを完成**

これで、あなたが作ったタスク管理システムは世界中の誰でもアクセスできる本物の Web アプリケーションになりました！

## 更新履歴

- Day 28: 初版作成（Render.com デプロイ特化版）
