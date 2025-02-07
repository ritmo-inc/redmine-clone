# Redmine Clone

このリポジトリは、Redmineのクローンとして機能するタスク管理ツールです。

## 環境構築

### 前提条件

- Python (最新バージョン)
- asdf
- poetry

### セットアップ手順

1. リポジトリをクローンします。

    ```sh
    git clone https://github.com/yourusername/redmine-clone.git
    cd redmine-clone
    ```

2. 必要なPythonバージョンをインストールします。

    ```sh
    asdf install
    ```

3. poetryを使用して依存関係をインストールします。

    ```sh
    poetry install
    ```

4. データベースを初期化します。

    ```sh
    poetry run flask db init
    ```

5. データベースをマイグレーションします。

    ```sh
    poetry run flask db upgrade
    ```

6. シードデータを挿入します。

    ```sh
    poetry run python app/seed.py
    ```

7. アプリケーションを起動します。

    ```sh
    poetry run flask run
    ```

## デプロイ手順

### Render.comへのデプロイ

1. リポジトリをRender.comにリンクします。
2. 自動デプロイを設定します。
3. 環境変数を設定します。


## 使用技術

- Flask (最新バージョン)
- Flask-Login
- SQLite
- Bootstrap (最新バージョン)

## 機能

- ユーザー認証 (メールアドレスとパスワード)
- 権限ベースのユーザー管理 (一般ユーザーと管理者)
- タスク管理 (CRUD操作)
- タスクリストページ (テーブル形式、検索機能、ソート機能)

## タスクリストページ

タスクリストページでは、ユーザーが自分のタスクを一覧表示し、検索およびソートすることができます。ページは以下のURLでアクセスできます。

```
/tasks
```

## 参考資料

- [Bootstrap Table](https://bootstrap-table.com/docs/extensions/multiple-sort/)
- [Flask-Login](https://jobcode.jp/flask-login/)
- [Qiita: Flask-Login](https://qiita.com/mycndev/items/fc7a8fecd7d0b0d09828)


```
kouiso@ritmokouiso:<del>/develop/asdf/redmine-clone$ asdf install python 3.12.8 && asdf local python 3.12.8 python-build 3.12.8 /home/kouiso/.asdf/installs/python/3.12.8 Downloading Python-3.12.8.tar.xz... -> https://www.python.org/ftp/python/3.12.8/Python-3.12.8.tar.xz Installing Python-3.12.8... Traceback (most recent call last): File "<string>", line 1, in <module> File "/home/kouiso/.asdf/installs/python/3.12.8/lib/python3.12/tkinter/init.py", line 38, in <module> import _tkinter # If this fails your Python may not be configured for Tk ^^^^^^^^^^^^^^^ ModuleNotFoundError: No module named '_tkinter' WARNING: The Python tkinter extension was not compiled and GUI subsystem has been detected. Missing the Tk toolkit? Traceback (most recent call last): File "<string>", line 1, in <module> File "/home/kouiso/.asdf/installs/python/3.12.8/lib/python3.12/lzma.py", line 27, in <module> from _lzma import * ModuleNotFoundError: No module named '_lzma' WARNING: The Python lzma extension was not compiled. Missing the lzma lib? Installed Python-3.12.8 to /home/kouiso/.asdf/installs/python/3.12.8 kouiso@ritmokouiso:</del>/develop/asdf/redmine-clone$
```

→　対処方法
```bash
sudo apt-get update
sudo apt-get install -y tk-dev liblzma-dev
```
これをしてからasdf install python 3.12.8を実行


TODO: Patchとcreateのタスク変更時に画面遷移がおかしいのを治す