# Day 1: 🚀 環境構築---## 今日のゴール Flask 開発環境と初期プロジェクト構造を作成し、"Hello World"が表示される基本 Web アプリを完成させる---## なぜこれを学ぶのか？Web アプリ開発の第一歩は、開発環境の準備です。今日作る環境が、今後 21 日間の学習基盤となります。最初にしっかりとした土台を作ることで、後の学習がスムーズに進みます。**例え話**: 家を建てるときの「地盤工事」のようなもの。見た目は地味だけど、この土台がしっかりしていないと、後で立派な家（アプリ）は建ちません。---## 実装内容### 1. Python 仮想環境の作成`bash# プロジェクトディレクトリの作成mkdir taskmaster-procd taskmaster-pro# 仮想環境の作成（Python 3.9以上）python3 -m venv venv# 仮想環境の有効化# macOS/Linux:source venv/bin/activate# Windows:# venv\Scripts\activate`### 2. 必要パッケージのインストール`bash# Flask と関連パッケージをインストールpip install flaskpip install flask-sqlalchemypip install flask-wtfpip install flask-loginpip install flask-migrate# 開発用パッケージpip install python-dotenv# 依存関係を記録pip freeze > requirements.txt`### 3. 基本プロジェクト構造の作成`taskmaster-pro/├── app/│   ├── __init__.py│   ├── models/│   │   └── __init__.py│   ├── routes/│   │   └── __init__.py│   ├── templates/│   │   └── base.html│   └── static/│       └── css/│           └── style.css├── venv/├── config.py├── run.py└── requirements.txt`### 4. アプリケーション初期化ファイルの作成`python# app/__init__.pyfrom flask import Flaskfrom flask_sqlalchemy import SQLAlchemyfrom flask_login import LoginManagerdb = SQLAlchemy()login_manager = LoginManager()def create_app():    app = Flask(__name__)    app.config['SECRET_KEY'] = 'dev-secret-key-change-later'    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False        db.init_app(app)    login_manager.init_app(app)    login_manager.login_view = 'main.login'        from app.routes.main import main_bp    app.register_blueprint(main_bp)        return app`### 5. メインルートの作成`python# app/routes/main.pyfrom flask import Blueprint, render_templatemain_bp = Blueprint('main', __name__)@main_bp.route('/')def home():    return render_template('index.html', title='TaskMaster Pro')@main_bp.route('/about')def about():    return render_template('about.html', title='About - TaskMaster Pro')`### 6. 基本テンプレートの作成`html<!-- app/templates/base.html --><!DOCTYPE html><html lang="ja"><head>    <meta charset="UTF-8">    <meta name="viewport" content="width=device-width, initial-scale=1.0">    <title>{% if title %}{{ title }}{% else %}TaskMaster Pro{% endif %}</title>    <!-- Bootstrap CSS -->    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">    <!-- カスタムCSS -->    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}"></head><body>    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">        <div class="container">            <a class="navbar-brand" href="{{ url_for('main.home') }}">                🚀 TaskMaster Pro            </a>            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">                <span class="navbar-toggler-icon"></span>            </button>            <div class="collapse navbar-collapse" id="navbarNav">                <ul class="navbar-nav ms-auto">                    <li class="nav-item">                        <a class="nav-link" href="{{ url_for('main.home') }}">ホーム</a>                    </li>                    <li class="nav-item">                        <a class="nav-link" href="{{ url_for('main.about') }}">このアプリについて</a>                    </li>                </ul>            </div>        </div>    </nav>    <main class="container mt-4">        {% block content %}{% endblock %}    </main>    <!-- Bootstrap JS -->    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script></body></html>`### 7. ホームページテンプレート```html<!-- app/templates/index.html -->{% extends "base.html" %}{% block content %}<div class="jumbotron bg-light p-5 rounded mb-4"> <h1 class="display-4">🎉 TaskMaster Pro へようこそ！</h1> <p class="lead"> これから 21 日間で、一緒に最高のタスク管理アプリを作りましょう！ 今日は環境構築の日です。 </p> <hr class="my-4"> <p>このアプリでは以下の機能を実装していきます：</p> <ul class="list-unstyled"> <li>✅ タスク管理機能</li> <li>👥 プロジェクト管理</li> <li>📊 進捗レポート</li> <li>💬 コメント機能</li> <li>⏰ 時間計測機能</li> </ul> <a class="btn btn-primary btn-lg" href="{{ url_for('main.about') }}" role="button"> 詳しく見る </a></div><div class="row"> <div class="col-md-4"> <div class="card"> <div class="card-body"> <h5 class="card-title">📚 Day 1 完了！</h5> <p class="card-text"> Flask 開発環境が正常に動作しています。 明日から本格的な機能開発を始めましょう！ </p> </div> </div> </div> <div class="col-md-4"> <div class="card"> <div class="card-body"> <h5 class="card-title">🛠️ 開発環境</h5> <p class="card-text"> Python + Flask + SQLAlchemy + Bootstrap で モダンな Web アプリを構築中です。 </p> </div> </div> </div> <div class="col-md-4"> <div class="card"> <div class="card-body"> <h5 class="card-title">🎯 次のステップ</h5> <p class="card-text"> 明日（Day 2）はユーザー登録・ログイン機能を 実装します。お楽しみに！ </p> </div> </div> </div></div>

{% endblock %}

````

### 8. アプリケーション起動ファイル

```python
# run.py
from app import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
````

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
