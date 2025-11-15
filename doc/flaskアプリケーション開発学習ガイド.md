# flaskアプリケーション開発学習ガイド

Flaskにおけるフレームワーク学習の前準備として、アプリケーション開発を進めるに当たっての環境構築方法を解説しています。

# **目次**

1\. プロジェクトの概要

    1.1. 実装する主な機能

    1.2. 技術スタック

2\. 環境構築

    2.1. 前提条件

    2.2. Poetryのインストール

        2.2.1. macOSでのインストール

        2.2.2. Windowsでのインストール

    2.3. Taskfileのインストール

        2.3.1. macOSでのインストール

        2.3.2. Windowsでのインストール

3\. プロジェクトの新規作成

    3.1. プロジェクトディレクトリの作成

    3.2. Poetryによるプロジェクト初期化

    3.3. 必要なパッケージのインストール

    3.4. ディレクトリ構造の作成

4\. 完成形GitHubURL

# **1\. プロジェクトの概要**

## **1.1. 実装する主な機能**

* ユーザー認証（ログイン・ログアウト）  
* プロジェクト管理（作成・編集・削除）  
* タスク管理（チケットの作成・編集・削除）  
* タスクのステータス管理  
* タスクの優先度設定  
* コメント機能  
* 検索・フィルタリング機能

## **1.2. 技術スタック**

| カテゴリ | 技術 | バージョン |
| :---- | :---- | :---- |
| **バックエンド** | Python | 3.11.11 |
|  | Flask | 3.1.0 |
|  | SQLAlchemy（ORM） | 2.0.28 |
|  | Flask-Login（認証） | 0.6.3 |
|  | Flask-Migrate（データベースマイグレーション） | 4.1.0 |
|  | Flask-WTF（フォーム） | 1.2.1 |
|  | Flask-Caching（キャッシュ） | 2.1.0 |
|  | Flask-Limiter（レート制限） | 3.12.0 |
|  | email-validator（メール検証） | 2.2.0 |
|  | Werkzeug（WSGI基盤） | 3.0.1 |
|  | Bleach（HTMLサニタイゼーション） | 6.2.0 |
|  | Gunicorn（WSGIサーバー） | 21.2.0 |
|  | python-dotenv（環境変数管理） | 1.0.1 |
| **フロントエンド** | Bootstrap（CSSフレームワーク） | 5.3.x |
|  | Jinja2（テンプレートエンジン） | 3.1.x |
|  | HTML/CSS/JavaScript | \- |
| **開発ツール** | Poetry（パッケージ管理） | 2.2.1 |
|  | Taskfile（タスクランナー） | 3.x |
|  | pytest（テストフレームワーク） | 8.0.0 |
|  | pytest-cov（テストカバレッジ） | 4.1.0 |
|  | pytest-flask（Flaskテストユーティリティ） | 1.3.0 |
|  | black（コードフォーマッター） | 24.2.0 |
|  | isort（インポート整理） | 6.0.0 |
|  | flake8（コード品質チェック） | 7.1.1 |
|  | mypy（型チェック） | 1.15.0 |
|  | pre-commit（Git hook管理） | 3.6.0 |

# **2\. 環境構築**

アプリケーション開発を始めるにあたっての環境構築方法を、macOSとWindowsそれぞれで解説します。

## **2.1. 前提条件**

環境構築を始める前に、以下のツールがインストールされている必要があります。

| ▼必要なツール Python 3.11以上 VSCode（推奨） |
| :---- |

Flaskの基本的なインストールと使い方については、「Flask基礎知識ガイド」を参照してください。

## **2.2. Poetryのインストール**

#### **Poetryとは**

Poetryは、Pythonプロジェクトの依存関係管理とパッケージングを行うツールです。従来のpipとrequirements.txtよりも高度な依存関係管理が可能です。

| ▼Poetryの主な機能 依存関係の管理：プロジェクトで使用するパッケージのバージョン管理 仮想環境の自動作成：プロジェクトごとに独立した環境を作成 ロックファイル：依存関係を厳密に固定（poetry.lock） |
| :---- |

### **2.2.1. macOSでのインストール**

ターミナルを開いて、以下のコマンドを実行します。

curl \-sSL https://install.python-poetry.org | python3 \-

#### **インストール後の設定**

Poetryをパスに追加するため、シェル設定ファイルを編集します。

zshの場合（macOS Catalina以降のデフォルト）

echo 'export PATH="$HOME/.local/bin:$PATH"' \>\> \~/.zshrc  
source \~/.zshrc

#### **インストール確認**

以下のコマンドを実行し、バージョン情報が返ってくればインストール成功です。以降の環境構築でも、この手法でインストール確認を行います。

poetry \--version

### 

### **2.2.2. Windowsでのインストール**

PowerShellを管理者権限で開き、以下のコマンドを実行します。

#### **実行ポリシーの確認**

Get-ExecutionPolicy

もしRestrictedと表示された場合は、以下のコマンドを実行します。

Set-ExecutionPolicy RemoteSigned \-Scope CurrentUser

#### **Poetryのインストール**

(Invoke-WebRequest \-Uri https://install.python-poetry.org \-UseBasicParsing).Content | py \-

#### **環境変数の設定**

* スタートメニューで「環境変数」を検索  
* 「システム環境変数の編集」をクリック  
* 「環境変数」ボタンをクリック  
* ユーザー環境変数の「Path」を選択して「編集」  
* 「新規」をクリックして以下のパスを追加

C:\\Users\\YourUsername\\AppData\\Roaming\\Python\\Scripts

#### **PowerShellを再起動してインストール確認**

poetry \--version

## **2.3. Taskfileのインストール**

### **Taskfileとは**

Taskfileは、Makefileに似たタスクランナーツールで、プロジェクトでよく使用するコマンドを簡単に実行できるようにします。

| ▼このプロジェクトで定義されているタスク task init：初期セットアップ task up：アプリケーションの起動 task test：テストの実行 task lint：コード品質チェック task format：コードの自動フォーマット task clean：生成されたファイルを削除 |
| :---- |

### **2.3.1. macOSでのインストール**

Homebrewを使用しインストールを行います。

#### **Homebrewがインストールされている場合**

brew install go-task

#### **Homebrewがインストールされていない場合**

/bin/bash \-c "$(curl \-fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"  
brew install go-task

#### **インストール確認**

task \--version

### 

### **2.3.2. Windowsでのインストール**

#### **方法1：Scoopを使用（推奨）**

PowerShell（管理者権限）で実行

Set-ExecutionPolicy RemoteSigned \-Scope CurrentUser  
irm get.scoop.sh | iex

Scoopがインストールされたら

scoop install task

**インストール確認**

task \--version

#### **方法2：Chocolateyを使用**

choco install go-task

**インストール確認**

task \--version

# **3\. プロジェクトの新規作成**

PoetryとTaskfileのインストールが完了したら、新しいプロジェクトを作成します。

## **3.1. プロジェクトディレクトリの作成**

プロジェクト用のディレクトリを作成します。

mkdir redmine-clone  
cd redmine-clone

## **3.2. Poetryによるプロジェクト初期化**

Poetryを使ってPythonプロジェクトを初期化します。

poetry init

対話形式で以下の質問に答えます。

| 質問 | 回答例 |
| :---- | :---- |
| **Package name** | redmine-clone |
| **Version** | 0.1.0 |
| **Description** | A task management system |
| **Author** | あなたの名前 |
| **License** | MIT |
| **Python version** | ^3.11 |
| **Would you like to define your main dependencies interactively?** | no |
| **Would you like to define your development dependencies interactively?** | no |
| **Do you confirm generation?** | yes |

または、対話を省略して直接作成する場合

poetry init \--no-interaction \--name redmine-clone \--python ^3.11

## **3.3. 必要なパッケージのインストール**

プロジェクトに必要な基本パッケージをインストールします。

### **Flaskと関連パッケージ**

poetry add flask  
poetry add flask-sqlalchemy  
poetry add flask-migrate  
poetry add flask-login  
poetry add flask-wtf  
poetry add flask-caching  
poetry add flask-limiter

### **セキュリティとバリデーション**

poetry add email-validator  
poetry add bleach

### **その他の必須パッケージ**

poetry add python-dotenv  
poetry add werkzeug  
poetry add gunicorn

### **開発用パッケージ**

poetry add \--group dev pytest  
poetry add \--group dev pytest-cov  
poetry add \--group dev pytest-flask  
poetry add \--group dev black  
poetry add \--group dev isort  
poetry add \--group dev flake8  
poetry add \--group dev mypy  
poetry add \--group dev pre-commit

## 

## **3.4. ディレクトリ構造の作成**

Flaskプロジェクトの基本的なディレクトリ構造を作成します。

### **3.4.1macOS / Linuxの場合**

mkdir \-p app/templates app/static/js app/static/uploads  
mkdir \-p app/models app/routes app/forms app/core  
touch app/\_\_init\_\_.py

### **3.4.2Windowsの場合（PowerShell）**

New-Item \-ItemType Directory \-Path app/templates  
New-Item \-ItemType Directory \-Path app/static/js  
New-Item \-ItemType Directory \-Path app/static/uploads  
New-Item \-ItemType Directory \-Path app/models  
New-Item \-ItemType Directory \-Path app/routes  
New-Item \-ItemType Directory \-Path app/forms  
New-Item \-ItemType Directory \-Path app/core  
New-Item \-ItemType File \-Path app/\_\_init\_\_.py

### **作成されるディレクトリ構造**

redmine-clone/

├── .venv/ \# Poetryが作成する仮想環境  
├── app/  
│   ├── \_\_init\_\_.py  
│   ├── core/              \# ビジネスロジック層  
│   ├── forms/             \# WTForms定義  
│   ├── models/            \# データベースモデル  
│   ├── routes/            \# ルーティング  
│   ├── static/  
│   │   ├── js/            \# JavaScript  
│   │   └── uploads/       \# アップロードファイル  
│   └── templates/         \# Jinjaテンプレート  
├── poetry.lock \# 依存関係のロックファイル（Poetryが自動生成）

└── pyproject.toml \# プロジェクト設定ファイル（poetry initで作成）

# **4\. 完成形GitHub URL**

[https://github.com/ritmo-inc/redmine-clone](https://github.com/ritmo-inc/redmine-clone)  
実装に迷ったときや、完成形を確認したいときの参考として活用してください。

