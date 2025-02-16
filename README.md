# Redmine Clone

タスク管理システムの Redmine クローンプロジェクトです。Flask と Bootstrap 5 を使用して実装されています。

## 必要条件

- asdf (バージョン管理ツール)
- Python 3.12.8
- Poetry 2.0.1

## 環境構築

1. asdf のインストール（未インストールの場合）

```bash
git clone https://github.com/asdf-vm/asdf.git ~/.asdf --branch v0.13.1
echo '. "$HOME/.asdf/asdf.sh"' >> ~/.bashrc
echo '. "$HOME/.asdf/completions/asdf.bash"' >> ~/.bashrc
source ~/.bashrc
```

2. Python プラグインのインストールとバージョン設定

```bash
asdf plugin add python
asdf install python 3.12.8
asdf global python 3.12.8
```

3. プロジェクトのクローンとセットアップ

```bash
git clone [repository-url]
cd redmine-clone
```

4. Poetry のインストールとセットアップ

```bash
asdf plugin add poetry
asdf install poetry 2.0.1
asdf global poetry 2.0.1
poetry config virtualenvs.in-project true
```

5. 依存関係のインストール

```bash
poetry install
```

6. 環境変数の設定

```bash
cp .env.example .env
# .envファイルを編集して適切な値を設定してください
```

7. データベースの初期化とマイグレーション

```bash
poetry run flask db upgrade
```

8. シードデータの投入

```bash
poetry run python -m app.seed
```

## 開発サーバーの起動

```bash
poetry run flask run
```

アプリケーションは http://localhost:5000 で利用可能になります。

## テストの実行

```bash
poetry run pytest
```

## 開発ガイドライン

詳細な開発ガイドラインは `.github/copilot-instructions.md` を参照してください。

## ディレクトリ構造

```
app/
├── __init__.py          # アプリケーション初期化
├── main/               # メインルート
├── project/            # プロジェクト関連
├── task/              # タスク関連
├── user/              # ユーザー関連
├── templates/         # テンプレート
└── static/            # 静的ファイル
```

## デプロイ

このプロジェクトは Render へのデプロイに対応しています。
デプロイ設定は `render.yaml` に定義されています。

1. Render でアカウントを作成
2. 新しい Web サービスを作成
3. GitHub リポジトリを接続
4. 環境変数を設定
5. デプロイを実行

## テストユーザー

シードデータには以下のテストユーザーが含まれています：

- 管理者: admin@example.com / password
- 一般ユーザー 1: user1@example.com / password
- 一般ユーザー 2: user2@example.com / password

## ライセンス

UNLICENSED
