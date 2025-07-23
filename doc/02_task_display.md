# Day 2: 📝 「最初のタスク表示」基本的なタスク一覧

---

## 今日のゴール

データベースからタスクを取得して、ブラウザ上に一覧表示する基本的な機能を完成させる

---

## なぜこれを学ぶのか？

Web アプリケーションの心臓部である「データの表示」を学びます。これはあらゆる Web アプリの基礎となる技術で、今後の全ての機能の土台になります。

---

## 実装内容

### 1. シンプルなタスクモデルの確認

まず、現在のタスクがどのように定義されているかを確認しましょう：

```python
# app/models/simple_models.py の確認
class SimpleNote:
    """Day 2-5: シンプルなメモ機能"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class SimpleTodo:
    """Day 5: シンプルなTo-Do機能"""
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String(200), nullable=False)
    is_completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
```

### 2. 基本的なルート機能の確認

シンプルな機能から始めましょう：

```python
# app/routes/simple.py の確認
@simple_bp.route("/notes")
def notes_list():
    """メモ一覧ページ"""
    notes = SimpleNote.query.order_by(SimpleNote.created_at.desc()).all()
    return render_template("simple/notes_list.html", notes=notes)

@simple_bp.route("/notes/new", methods=["GET", "POST"])
def notes_new():
    """新しいメモを作成"""
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        
        # 基本的なバリデーション
        if not title:
            title = "無題のメモ"
        
        # 新しいメモを作成
        note = SimpleNote()
        note.title = title
        note.content = content
        
        # データベースに保存
        db.session.add(note)
        db.session.commit()
        
        flash(f"📝 メモ「{title}」を保存しました！", "success")
        return redirect(url_for("simple.notes_list"))
    
    return render_template("simple/notes_new.html")
```

### 3. テンプレートの作成

シンプルで分かりやすいHTMLテンプレートを確認：

```html
<!-- app/templates/simple/notes_list.html -->
{% extends "base.html" %}

{% block title %}📝 メモ一覧{% endblock %}

{% block content %}
<div class="container">
    <div class="row">
        <div class="col-md-12">
            <h2>📝 自分だけのメモ帳</h2>
            
            <div class="mb-3">
                <a href="{{ url_for('simple.notes_new') }}" class="btn btn-primary">
                    ➕ 新しいメモ
                </a>
            </div>
            
            {% if notes %}
                <div class="row">
                    {% for note in notes %}
                    <div class="col-md-6 mb-3">
                        <div class="card">
                            <div class="card-body">
                                <h5 class="card-title">{{ note.title }}</h5>
                                <p class="card-text">{{ note.content[:100] }}{% if note.content|length > 100 %}...{% endif %}</p>
                                <small class="text-muted">{{ note.created_at.strftime('%Y/%m/%d %H:%M') }}</small>
                            </div>
                        </div>
                    </div>
                    {% endfor %}
                </div>
            {% else %}
                <div class="alert alert-info">
                    まだメモがありません。最初のメモを作ってみましょう！
                </div>
            {% endif %}
        </div>
    </div>
</div>
{% endblock %}
```

### 4. アプリケーションにルートを登録

```python
# app/__init__.py の確認（ルート登録部分）
def create_app():
    app = Flask(__name__)
    
    # 設定読み込み
    app.config.from_object(config_class)
    
    # 拡張機能初期化
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    
    # ルート登録
    from app.routes.simple import simple_bp
    app.register_blueprint(simple_bp)
    
    return app
```

---

## ポイント解説

### 1. MVCパターンの基本

今日学んだ構造は「MVCパターン」の基本形です：

- **Model（モデル）**: `SimpleNote` - データの構造と操作
- **View（ビュー）**: `notes_list.html` - 画面表示
- **Controller（コントローラー）**: `notes_list()` - 処理の制御

**例え話**: レストランに例えると、
- **Model**: 冷蔵庫（データ保管）
- **View**: 皿とテーブルセッティング（見た目）
- **Controller**: シェフ（調理・処理）

### 2. データベースクエリの基本

```python
SimpleNote.query.order_by(SimpleNote.created_at.desc()).all()
```

これは「作成日時の新しい順にすべてのメモを取得」という意味です。

**例え話**: 図書館で「新着図書順に全ての本を持ってきて」と司書さんにお願いするようなものです。

### 3. テンプレートエンジンの威力

HTML の中に `{{ }}` や `{% %}` を使って Python の変数や制御文を埋め込めます。

**例え話**: Word の差し込み印刷のように、テンプレートに動的なデータを流し込んで、個別のページを生成できます。

---

## 今日の成果

以下の手順で動作確認をしてください：

### 動作確認手順

1. **サーバーを起動**
   ```bash
   task run
   ```

2. **ブラウザでアクセス**
   - `http://localhost:5000/simple/notes` にアクセス
   - メモ一覧ページが表示される

3. **基本操作を確認**
   - 「新しいメモ」ボタンをクリック
   - メモのタイトルと内容を入力
   - 「保存」ボタンで送信
   - 一覧ページに戻って新しいメモが表示される

### 期待される結果

- ✅ メモ一覧ページが正常に表示される
- ✅ 新しいメモの作成ができる
- ✅ 作成したメモが一覧に表示される
- ✅ エラーが発生しない

---

## 発展学習（時間があれば）

### メモの詳細表示機能

```python
@simple_bp.route("/notes/<int:note_id>")
def notes_view(note_id):
    """メモの詳細表示"""
    note = db.get_or_404(SimpleNote, note_id)
    return render_template("simple/notes_view.html", note=note)
```

### メモの編集機能

```python
@simple_bp.route("/notes/<int:note_id>/edit", methods=["GET", "POST"])
def notes_edit(note_id):
    """メモの編集"""
    note = db.get_or_404(SimpleNote, note_id)
    
    if request.method == "POST":
        note.title = request.form.get("title", "").strip()
        note.content = request.form.get("content", "").strip()
        
        db.session.commit()
        flash(f"📝 メモ「{note.title}」を更新しました！", "success")
        return redirect(url_for("simple.notes_view", note_id=note.id))
    
    return render_template("simple/notes_edit.html", note=note)
```

---

## まとめ

- データベースからデータを取得する方法を学んだ
- Flask のルート（URL処理）の基本を理解した
- テンプレートエンジンでHTMLに動的データを表示する方法を覚えた
- MVCパターンの基本構造を体験した

**明日予告**: ユーザー登録機能を追加して、「自分だけのメモ帳」から「みんなが使えるアプリ」に進化させます！
