# Day 1: 🚀 「環境構築」開発環境をセットアップ

---

## 今日のゴール

Flask プロジェクトの基盤とデータベース設定を完成させ、「Hello World」が表示できる自分だけの開発環境を作り上げる

---

## なぜこれを学ぶのか？

プログラミングで何かを作るためには、まず「作業場」を整える必要があります。料理をするときにキッチンを整理するのと同じで、開発環境の構築は全ての始まりです。

**例え話**: 絵を描くために画材を揃え、キャンバスを準備するようなもの。環境が整えば、あとは思う存分創作できます！

---

## 実装内容

### 1. プロジェクトのクローンと確認

まず、既存のプロジェクトを確認しましょう：

```bash
# プロジェクトディレクトリに移動
cd /path/to/your/redmine-clone

# ファイル構造を確認
ls -la
```

### 2. Python環境の設定

```bash
# Pythonバージョンの確認
python3 --version

# 仮想環境の作成（まだない場合）
python3 -m venv venv

# 仮想環境の有効化
source venv/bin/activate  # Linux/Mac
# または
venv\Scripts\activate  # Windows

# 依存関係のインストール
pip install -r requirements.txt
```

### 3. データベースの初期化

```bash
# データベースの初期化
python init_db.py

# 初期データの投入
python -c "from app.seed import seed_data; seed_data()"
```

### 4. 最初のFlaskアプリケーション確認

既存のアプリケーションを起動してみましょう：

```bash
# 開発サーバーの起動
python wsgi.py
```

ブラウザで `http://localhost:5000` にアクセスして、アプリケーションが表示されることを確認します。

### 5. 今日作る「Hello World」ページ

シンプル機能用のルートファイルを確認・修正します：

```python
# app/routes/simple.py (既存ファイルの確認)
from flask import Blueprint, render_template

simple_bp = Blueprint("simple", __name__, url_prefix="/simple")

@simple_bp.route("/")
def index():
    """
    Day 1: 最初のページ
    
    「動いた！」を実感する第一歩
    """
    message = "🎉 おめでとう！あなたの開発環境が完成しました！"
    
    return render_template("simple/index.html", message=message)
```

### 6. 簡単なHTMLテンプレートの作成

```html
<!-- app/templates/simple/index.html -->
<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🚀 Day 1: 環境構築完了！</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
    <div class="container mt-5">
        <div class="row justify-content-center">
            <div class="col-md-8">
                <div class="card text-center">
                    <div class="card-header bg-success text-white">
                        <h1>🚀 Day 1 完了！</h1>
                    </div>
                    <div class="card-body">
                        <h2 class="text-success">{{ message }}</h2>
                        <hr>
                        <p class="lead">これから30日間、一緒に素晴らしいアプリを作っていきましょう！</p>
                        
                        <div class="mt-4">
                            <h4>📋 今日の成果</h4>
                            <ul class="list-unstyled">
                                <li>✅ Python環境の構築</li>
                                <li>✅ Flaskアプリケーションの起動</li>
                                <li>✅ データベースの設定</li>
                                <li>✅ 最初のWebページ表示</li>
                            </ul>
                        </div>
                        
                        <div class="mt-4">
                            <h4>🎯 明日の予定</h4>
                            <p>Day 2では、メモ帳機能を作って、データベースからの情報表示を学びます</p>
                        </div>
                        
                        <a href="/" class="btn btn-primary btn-lg mt-3">
                            🏠 ホームに戻る
                        </a>
                    </div>
                </div>
            </div>
        </div>
    </div>
</body>
</html>
```

---

## ポイント解説

### 1. 仮想環境の重要性

**例え話**: 仮想環境は「専用の作業部屋」のようなもの。プロジェクトごとに部屋を分けることで、道具（ライブラリ）が混ざらず、整理整頓された状態で作業できます。

```bash
# 仮想環境なし（危険）
pip install flask  # 全体に影響

# 仮想環境あり（安全）
source venv/bin/activate
pip install flask  # このプロジェクトだけに影響
```

### 2. データベース初期化の意味

データベースは「情報を整理して保管する倉庫」です。初期化することで、アプリケーションが使う「棚」を作ります。

### 3. Flask Blueprint

Blueprintは「機能ごとの設計図」のようなもの。大きなアプリケーションを小さな部品に分けて管理できます。

---

## 確認とテスト

### 1. 動作確認

1. サーバーが正常に起動する
2. `http://localhost:5000/simple/` にアクセスできる
3. 「おめでとう」メッセージが表示される

### 2. トラブルシューティング

#### よくあるエラーと解決方法

**エラー**: `ModuleNotFoundError: No module named 'flask'`
**解決**: 仮想環境が有効化されているか確認し、再度 `pip install -r requirements.txt`

**エラー**: `Database not found`
**解決**: `python init_db.py` を実行してデータベースを初期化

**エラー**: `Port 5000 is already in use`
**解決**: 他のアプリケーションでポートが使用されている。別のポートを使用するか、使用中のアプリを終了

---

## 今日の達成感

🎉 **おめでとうございます！**

今日あなたが成し遂げたこと：
- 自分専用の開発環境を構築
- Flaskアプリケーションを起動
- 最初のWebページを表示
- 30日間の冒険への第一歩を踏み出した

**明日への期待**: 明日はメモ帳機能を作って、「データの保存と表示」を学びます。実際に入力した内容がデータベースに保存されるのを見ると、プログラミングの魔法を実感できますよ！

---

## 次のステップ

**Day 2**: 📝 「最初のタスク表示」基本的なタスク一覧
- データベースからの情報取得
- HTMLでの情報表示
- フォームを使った入力の基礎

楽しい冒険が続きます！🚀
