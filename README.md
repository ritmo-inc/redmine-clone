# Redmine クローン

Redmine にインスパイアされた、最新の Python プラクティスと Bootstrap 5 で構築された Flask ベースのタスク管理システムです。

## 機能

- ユーザー認証と認可
- プロジェクト管理
- タスク追跡
- 時間記録
- レポート生成
- RESTful API 設計
- Bootstrap 5 UI

## 要件

- Python 3.14 系（手元で確かめた版は 3.14.6）
- Poetry 2.5.1
- SQLite3

## クイックスタート

### asdf の使用

```bash
# まだasdfをインストールしていない場合
git clone https://github.com/asdf-vm/asdf.git ~/.asdf --branch v0.13.1

# シェルに追加（bashの場合）
echo '. "$HOME/.asdf/asdf.sh"' >> ~/.bashrc
echo '. "$HOME/.asdf/completions/asdf.bash"' >> ~/.bashrc

# Pythonプラグインの追加
asdf plugin add python

# Python 3.14.6のインストール
asdf install python 3.14.6
asdf global python 3.14.6

# Poetryのインストール
curl -sSL https://install.python-poetry.org | python3 -
```

### プロジェクトのセットアップ

1. リポジトリをクローン:

   ```bash
   git clone https://github.com/yourusername/redmine-clone.git
   cd redmine-clone
   ```

2. 依存関係のインストール:

   ```bash
   poetry install
   ```

3. 環境ファイルの作成:

   ```bash
   cp .env.example .env
   ```

4. データベースの初期化:

   ```bash
   poetry run flask db upgrade
   ```

5. サンプルデータの読み込み（オプション）:

   ```bash
   poetry run flask seed
   ```

6. 開発サーバーの実行:
   ```bash
   poetry run flask run
   ```

アプリケーションは http://localhost:5000 で利用可能になります

## 開発

### VSCode のセットアップ

1. 推奨拡張機能のインストール:

   - VSCode を開く
   - Ctrl/Cmd + Shift + P を押す
   - "Show Recommended Extensions"と入力
   - すべての推奨拡張機能をインストール

2. Python インタープリターの設定:
   - Ctrl/Cmd + Shift + P を押す
   - "Python: Select Interpreter"と入力
   - .venv フォルダからインタープリターを選択

### テストの実行

```bash
poetry run pytest
```

カバレッジ付き:

```bash
poetry run pytest --cov=app --cov-report=term-missing
```

### コード品質

コードのフォーマット:

```bash
poetry run black .
poetry run isort .
```

リンターの実行:

```bash
poetry run flake8 .
poetry run mypy .
```

## データベースマイグレーション

マイグレーションの作成:

```bash
poetry run flask db migrate -m "migration description"
```

マイグレーションの適用:

```bash
poetry run flask db upgrade
```

マイグレーションの巻き戻し:

```bash
poetry run flask db downgrade
```

## プロジェクト構造

```
app/
├── __init__.py          # アプリケーションファクトリ
├── core/               # コア機能
├── forms/              # フォーム定義
├── models/             # データベースモデル
├── routes/             # ルート定義
├── static/             # 静的アセット
└── templates/          # Jinja2テンプレート
```

## デプロイ

### Render

1. このリポジトリをフォーク
2. Render で新しい Web サービスを作成
3. フォークしたリポジトリを接続
4. 環境変数の追加:
   - `PYTHON_VERSION`: 3.14.6
   - `POETRY_VERSION`: 2.5.1
   - `POETRY_VIRTUALENVS_CREATE`: false（値は `render.yaml` の envVars と同じ）
   - `SECRET_KEY`: あなたのシークレットキー
   - `DATABASE_URL`: あなたのデータベース URL

## 貢献

1. リポジトリをフォーク
2. 機能ブランチを作成
3. 変更をコミット
4. ブランチにプッシュ
5. プルリクエストを作成

## デフォルトログイン

シードスクリプト実行後:

- メール: admin@example.com
- パスワード: Admin123!

## ライセンス

このプロジェクトはライセンスなし - 詳細は[LICENSE](LICENSE)ファイルを参照してください。
