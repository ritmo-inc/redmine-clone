# 本番環境デプロイガイド

## Render.com へのデプロイ手順

### 1. 事前準備

1. [Render.com](https://render.com) でアカウントを作成
2. GitHub リポジトリと連携

### 2. データベースのセットアップ

1. Render ダッシュボードで「New +」→「PostgreSQL」を選択
2. 以下の設定を行う：
   - Name: redmine-db
   - Database: redmine
   - User: redmine
   - Region: お近くのリージョン
   - Plan: Starter（無料プラン）

### 3. Web サービスの作成

1. 「New +」→「Web Service」を選択
2. GitHub リポジトリを選択
3. 以下の設定を行う：
   - Name: redmine-clone
   - Region: データベースと同じリージョン
   - Branch: main
   - Runtime: Python
   - Build Command: `render.yaml`の設定を使用
   - Start Command: `render.yaml`の設定を使用

### 4. 環境変数の設定

以下の環境変数が自動的に設定されます：

- `DATABASE_URL`: データベース接続情報（自動設定）
- `SECRET_KEY`: セキュリティキー（自動生成）
- `PYTHON_VERSION`: 3.11.11
- `FLASK_ENV`: production

### 5. デプロイ後の確認

1. デプロイログを確認
2. アプリケーションの URL にアクセス
3. 以下の動作確認：
   - ユーザー登録
   - ログイン/ログアウト
   - プロジェクト作成
   - タスク作成

### トラブルシューティング

1. データベース接続エラー

   - データベースのステータスを確認
   - 接続文字列が正しく設定されているか確認

2. 静的ファイル表示エラー

   - キャッシュのクリア
   - CDN の URL が正しいか確認

3. アプリケーションエラー
   - ログを確認
   - 環境変数が正しく設定されているか確認
