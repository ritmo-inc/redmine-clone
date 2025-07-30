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

---

## なぜこれを学ぶのか？ 🤔

Web アプリ開発の第一歩は、**完成品を理解すること**です。

**例え話**: 料理を覚えるとき、まず完成した料理を食べて「これを作りたい！」と思うのと同じです。

今日は「これから作るアプリがどんなものか」を体験しましょう！

---

## 実装内容

### 1. プロジェクトのクローン・セットアップ

現在のプロジェクトを理解し、動作させてみます。

```bash
# 依存関係のインストール
task install

# データベースのセットアップ
task db:setup

# アプリケーションの起動
task start
```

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

**例え話**: 家の設計図と同じで、それぞれに役割があります。

---

## 今日の成果

### ✅ **完了項目**

1. **プロジェクト構造の理解** - ファイル配置の把握
2. **開発環境の動作確認** - `task start` でアプリが起動
3. **基本機能の体験** - ログイン・タスク作成を体験

### 🌐 **動作確認**

ブラウザで `http://127.0.0.1:5001` にアクセスして、タスク管理アプリが表示されることを確認します。

---

## まとめ

- Flask アプリケーションの基本構造を理解しました
- 開発環境の準備が完了しました
- 21 日間で作る完成品のイメージを掴みました

### 9. 設定ファイルの作成

```python
# config.py
import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///site.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
```

---

## ポイント解説

### 1. 仮想環境の重要性

**仮想環境**は、プロジェクトごとに独立した Python 環境を作る仕組みです。馬でいえば「専用の馬場」のようなもの。他のプロジェクトの影響を受けず、必要なパッケージだけをインストールできます。

### 2. Flask アプリケーションファクトリ

**アプリケーションファクトリ**は、Flask アプリを作る「工場」の役割です。設定を分離し、テストしやすい構造を作るための重要なパターンです。

### 3. Blueprint の活用

**Blueprint**は、ルート（URL）を整理するための仕組みです。大きなアプリでは機能ごとにファイルを分けることで、管理しやすくなります。

---

## 今日の成果

以下の手順で動作確認をしてください：

1. ターミナルで仮想環境を有効化

   ```bash
   source venv/bin/activate  # macOS/Linux
   ```

2. アプリケーションを起動

   ```bash
   python run.py
   ```

3. ブラウザで `http://localhost:5000` にアクセス

4. 「TaskMaster Pro へようこそ！」のページが表示されることを確認

5. ナビゲーションメニューが動作することを確認

---

## まとめ

- Flask 開発環境の構築完了
- 基本的なプロジェクト構造の理解
- Bootstrap を使った美しい UI の基礎
- ブループリントによる整理されたコード構造
- 明日からの本格開発の準備完了

**お疲れさまでした！**
明日は いよいよユーザー登録・ログイン機能の実装です。今日作った土台の上に、着実に機能を積み上げていきましょう！
