---
marp: true
theme: default
class:
  - lead
  - invert

style: |
  .setup-hero {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin: 20px 0;
    text-align: center;
    box-shadow: 0 8px 32px rgba(102, 126, 234, 0.3);
  }
  .highlight {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 20px;
    border-radius: 10px;
    margin: 20px 0;
  }
  .feature-card {
    background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
    border: 2px solid #667eea;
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
---

# Day 1: 🚀 環境構築

<div class="setup-hero">
  <h2>⚡ 開発環境のセットアップ</h2>
  <p>素晴らしいWebアプリケーション作成の第一歩！</p>
</div>

---

**既存プロジェクトの理解と動作確認**

21 日間で完成するタスク管理アプリの全体像を把握し、開発環境を整えます。

### 🎯 今日の学習目標

この1日の学習を完了すると、以下のスキルが身につきます：

| 学習目標 | 実務での活用場面 | 習得レベル |
|---------|---------------|----------|
| **Flask開発環境の構築** | 新しいWebプロジェクト開始時 | ✅ 一人で環境構築ができる |
| **Taskfile の活用** | チーム開発での作業効率化 | ✅ コマンド一つでアプリを起動できる |
| **プロジェクト構造の理解** | 既存コードの解読・保守 | ✅ どのファイルが何の役割かわかる |
| **データベース初期化** | 開発・本番環境のセットアップ | ✅ DB準備からアプリ起動まで完結 |
| **基本的な動作確認** | 機能テスト・デバッグの基礎 | ✅ 正常動作を自分で確認できる |

### 🏆 21日後のあなたの姿

この教材を完走すると、以下のレベルに到達します：
- **実務レベルのWebアプリ**を一から開発できる
- **チーム開発**で即戦力として活躍できる技術力
- **本番環境**へのデプロイまで一人で完結できる
- **現場のベストプラクティス**を理解し実践できる

---

## なぜこれを学ぶのか？ 🤔

Web アプリ開発の第一歩は、**完成品を理解すること**です。

**例え話**: 料理を覚えるとき、まず完成した料理を食べて「これを作りたい！」と思うのと同じです。

今日は「これから作るアプリがどんなものか」を体験しましょう！

---

## 実装内容

### 1. 事前準備：必要なツールの確認とインストール

開発を始める前に、以下のツールがインストールされているか確認します。

#### 🔍 **Python のインストール確認**

```bash
# Pythonのバージョン確認（3.9以上が必要）
python --version
# または
python3 --version
```

**期待される出力例:**
```
Python 3.11.0
```

**Pythonがインストールされていない場合:**

<details>
<summary>📦 macOS の場合</summary>

```bash
# Homebrewを使用してインストール
brew install python@3.11
```
</details>

<details>
<summary>📦 Ubuntu/Debian の場合</summary>

```bash
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip
```
</details>

<details>
<summary>📦 Windows の場合</summary>

1. [Python公式サイト](https://www.python.org/downloads/)からインストーラーをダウンロード
2. インストール時に「Add Python to PATH」にチェックを入れる
3. コマンドプロンプトで `python --version` を実行して確認
</details>

---

#### 🔍 **Poetry のインストール確認**

Poetry は Python の依存関係管理ツールです。このプロジェクトでは Poetry を使用して依存パッケージを管理します。

```bash
# Poetryのバージョン確認
poetry --version
```

**期待される出力例:**
```
Poetry (version 1.7.0)
```

**Poetryがインストールされていない場合:**

<details>
<summary>📦 公式インストールスクリプトを使用（推奨）</summary>

```bash
# macOS / Linux / WSL
curl -sSL https://install.python-poetry.org | python3 -

# インストール後、PATHを通す
export PATH="$HOME/.local/bin:$PATH"

# .bashrc または .zshrc に追記して永続化
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
# または zsh を使用している場合
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
```
</details>

<details>
<summary>📦 pipx を使用（代替方法）</summary>

```bash
# pipxのインストール
python3 -m pip install --user pipx
python3 -m pipx ensurepath

# Poetryのインストール
pipx install poetry
```
</details>

<details>
<summary>📦 Homebrew を使用（macOS）</summary>

```bash
brew install poetry
```
</details>

**インストール後の確認:**
```bash
# シェルを再起動するか、設定を再読み込み
source ~/.bashrc  # または source ~/.zshrc

# バージョン確認
poetry --version
```

---

### 2. プロジェクトのクローン・セットアップ

現在のプロジェクトを理解し、動作させてみます。

### 📋 環境構築コマンド一覧

| コマンド | 目的 | 実行タイミング | 所要時間 |
|---------|------|--------------|----------|
| `task install` | 必要なライブラリをインストール | 最初に1回 | 約2分 |
| `task db:setup` | データベースを初期化 | 最初に1回 | 約10秒 |
| `task start` | アプリケーションを起動 | 開発時に毎回 | 約5秒 |
| `task stop` | アプリケーションを停止 | 終了時 | 即座 |

```bash
# 依存関係のインストール（Poetryを使用）
poetry install

# データベースのマイグレーション実行
poetry run flask db upgrade

# 初期ユーザーデータの投入
poetry run python seed_data.py

# アプリケーションの起動
poetry run python wsgi.py
```

**または、Taskfileを使用する場合:**

```bash
# 依存関係のインストール
task install

# データベースのセットアップ
task db:setup

# アプリケーションの起動
task start
```

### 🔑 **デフォルトログイン情報**

初期セットアップ後、以下のアカウントでログインできます：

| 役割 | メールアドレス | パスワード |
|------|---------------|-----------|
| 管理者 | `admin@example.com` | `Admin123!` |
| テストユーザー | `test@example.com` | `Test123!` |

---

## ポイント解説

### 🏗️ **Flask アプリケーションの構造**

```
app/
├── models/     # データベース設計
├── routes/     # 機能の処理
├── templates/  # 画面デザイン
└── forms/      # フォーム定義
```

### 📂 フォルダの役割と内容

| フォルダ名 | 役割 | 含まれるファイル例 | 料理に例えると |
|-----------|------|------------------|---------------|
| `models/` | データの構造を定義 | `user.py`, `task.py` | レシピカード（材料と分量） |
| `routes/` | URLと処理を結びつける | `auth.py`, `main.py` | 調理手順書 |
| `templates/` | HTMLで画面を作る | `login.html`, `index.html` | 盛り付け見本 |
| `forms/` | 入力フォームを定義 | `login_form.py` | 注文伝票 |

**例え話**: 家の設計図と同じで、それぞれに役割があります。

---

## 今日の成果

### ✅ **環境構築チェックリスト**

| ステップ | 確認項目 | 完了 | 確認方法 |
|---------|---------|------|----------|
| 1 | Pythonのインストール | ☐ | `python --version` でバージョン確認 |
| 2 | 依存ライブラリのインストール | ☐ | `task install` が正常終了 |
| 3 | データベースの初期化 | ☐ | `task db:setup` が正常終了 |
| 4 | アプリケーションの起動 | ☐ | `task start` でエラーなし |
| 5 | ブラウザでアクセス | ☐ | `http://127.0.0.1:5001` が表示 |
| 6 | ログイン画面の表示 | ☐ | ログインフォームが見える |
| 7 | テストユーザーでログイン | ☐ | ダッシュボードが表示される |

### 🌐 **動作確認**

ブラウザで `http://127.0.0.1:5001` にアクセスして、タスク管理アプリが表示されることを確認します。

---

## まとめ

- Flask アプリケーションの基本構造を理解しました
- 開発環境の準備が完了しました
- 21 日間で作る完成品のイメージを掴みました

---

## 🎊 今日の成果

### ✅ 完了した内容

1. **プロジェクト構造の理解** - Flask アプリの基本的なフォルダ構成を把握
2. **開発環境の準備** - Python仮想環境、必要なライブラリの確認
3. **データベースの初期化** - ユーザー・タスク情報を保存する準備
4. **アプリの動作確認** - 実際にブラウザで動くことを確認
5. **基本機能の体験** - ユーザー登録・ログイン機能を体験

### 💡 理解できたこと

- **Flask アプリの構造**: models（データ）、routes（処理）、templates（画面）の役割分担
- **開発の流れ**: 準備 → 確認 → 体験 → 理解のサイクル
- **Web アプリの基本**: ユーザー登録・ログイン・画面表示の仕組み

### 🚀 明日への準備

明日（Day 2）は、ユーザー認証機能をより深く学びます：
- パスワードのハッシュ化（安全な保存方法）
- セッション管理（ログイン状態の維持）
- フォームバリデーション（入力チェック）

### 🔧 よくあるエラーと解決方法

| エラーメッセージ | 原因 | 解決方法 |
|----------------|------|----------|
| `ModuleNotFoundError: No module named 'flask'` | ライブラリがインストールされていない | `poetry install` または `task install` を実行 |
| `Address already in use` | ポート5001が使用中 | `lsof -i:5001` で確認後、`kill -9 [PID]` または `task stop` を実行 |
| `sqlite3.OperationalError: no such table` | データベースが初期化されていない | `poetry run flask db upgrade` を実行 |
| `TemplateNotFound` | テンプレートファイルが見つからない | ファイルパスとファイル名を確認 |
| `ImportError` | Pythonパスの問題 | プロジェクトのルートディレクトリから実行 |
| `CSRF token is missing` | CSRFトークンが欠落 | ブラウザのハードリフレッシュ（Command+Shift+R） |
| `No module named 'app'` | 仮想環境が有効化されていない | `poetry shell` または `poetry run` を使用 |
| `FileNotFoundError: uploads/` | アップロードディレクトリが存在しない | `mkdir -p app/static/uploads/attachments` を実行 |

<div class="warning-box">
💾 **重要**: 今日の環境は明日も使用します。仮想環境を無効化する場合は、明日 `task install` を実行して再度有効化してください。
</div>

---

## まとめ

- Flask 開発環境の構築完了
- 基本的なプロジェクト構造の理解
- 明日からの本格開発の準備完了

### 🧠 理解度チェック（5分）

以下の質問に答えて、今日の学習内容を確認しましょう：

| 質問 | 回答欄 | 解答例 |
|------|--------|--------|
| アプリを起動するコマンドは？ | _____________ | `task start` |
| データベースを初期化するコマンドは？ | _____________ | `task db:setup` |
| models/フォルダの役割は？ | _____________ | データベース設計 |
| templates/フォルダの役割は？ | _____________ | HTML画面のデザイン |
| ブラウザでアクセスするURLは？ | _____________ | `http://127.0.0.1:5001` |

### ✅ セルフチェックリスト

今日の学習で以下ができるようになったかチェック：
- [ ] `task install`でライブラリをインストールできる
- [ ] `task db:setup`でデータベースを初期化できる
- [ ] `task start`でアプリを起動できる  
- [ ] ブラウザでタスク管理アプリにアクセスできる
- [ ] アプリの基本的な操作（ログイン試行）ができる
- [ ] Flaskアプリの基本構造（models/routes/templates）が理解できた
- [ ] 明日の学習内容（ユーザー認証）が楽しみになった

**お疲れさまでした！**
明日はいよいよユーザー登録・ログイン機能の実装です。今日作った土台の上に、着実に機能を積み上げていきましょう！
