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

- Python 3.11.11
- Poetry 2.0.1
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

# Python 3.11.11のインストール
asdf install python 3.11.11
asdf global python 3.11.11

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

3. データベースのセットアップ:

   ```bash
   # データベースディレクトリとファイルの作成・権限設定
   poetry run python setup.py
   
   # データベースマイグレーションの実行
   poetry run flask db upgrade
   
   # サンプルデータの読み込み（オプション）
   poetry run python -m app.seed
   ```

4. 開発サーバーの実行:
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

### プリコミットフック

プリコミットフックのインストール:

```bash
poetry run pre-commit install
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
├── user/               # ユーザー管理
├── project/            # プロジェクト管理
├── task/              # タスク管理
├── timelog/           # 時間追跡
├── templates/         # Jinja2テンプレート
└── static/            # 静的アセット
```

## デプロイ

### Render

1. このリポジトリをフォーク
2. Render で新しい Web サービスを作成
3. フォークしたリポジトリを接続
4. 環境変数の追加:
   - `PYTHON_VERSION`: 3.11.11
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
- パスワード: password

## トラブルシューティング

データベースエラーが発生する場合:

1. `instance` ディレクトリが存在し、適切な権限があることを確認:
   ```bash
   mkdir -p instance
   chmod 777 instance
   ```

2. データベースファイルに書き込み権限があることを確認:
   ```bash
   touch instance/site.db
   chmod 666 instance/site.db
   ```

3. セットアップスクリプトを実行して自動的に環境を設定:
   ```bash
   poetry run python setup.py
   ```

## ライセンス

このプロジェクトはライセンスなし - 詳細は[LICENSE](LICENSE)ファイルを参照してください。
