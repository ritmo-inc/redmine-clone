# Day 2: 📝 「最初のタスク表示」基本的なタスク一覧

---

## 今日のゴール

データベースからタスクを取得して表示する基本機能を完成させ、実際のデータが画面に表示される楽しさを実感する

---

## なぜこれを学ぶのか？

Web アプリケーションの心臓部である「データの表示」を学びます。これはあらゆる Web アプリの基礎となる技術で、今後の全ての機能の土台になります。

---

## 実装内容

### 1. タスクモデルの確認

まず、現在のタスクがどのように定義されているかを確認しましょう：

```python
# app/models/task.py の確認
class Task(db.Model):
    """本格的なタスクモデル"""
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    title: Mapped[str] = mapped_column(db.String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(db.Text, nullable=True)
    status: Mapped[TaskStatus] = mapped_column(db.Enum(TaskStatus), default=TaskStatus.TODO)
    created_at: Mapped[datetime] = mapped_column(db.DateTime, default=datetime.utcnow)
```

### 2. 基本的なルート機能の確認

本格的なタスク表示機能を確認しましょう：

```python
# app/routes/task.py の確認
@task_bp.route("/")
def list():
    """タスク一覧ページ"""
    # フィルタリング機能
    search = request.args.get('search', '')
    status_filter = request.args.get('status', '')

    # 基本クエリ
    query = Task.query

    # 検索条件の適用
    if search:
        query = query.filter(Task.title.contains(search))

    if status_filter:
        query = query.filter(Task.status == status_filter)

    # 並び順
    tasks = query.order_by(Task.created_at.desc()).all()

    return render_template("task/list.html", tasks=tasks)
```

### 3. テンプレートの作成

実用的で分かりやすい HTML テンプレートを確認：

```html
<!-- app/templates/task/list.html -->
{% extends "base.html" %} {% block title %}📝 タスク一覧{% endblock %} {% block
content %}
<div class="container">
  <div class="row">
    <div class="col-md-12">
      <h2>📝 タスク管理</h2>

      <div class="mb-3">
        <a href="{{ url_for('task.create') }}" class="btn btn-primary">
          ➕ 新しいタスク
        </a>
      </div>

      {% if tasks %}
      <div class="row">
        {% for task in tasks %}
        <div class="col-md-6 mb-3">
          <div class="card">
            <div class="card-body">
              <h5 class="card-title">{{ task.title }}</h5>
              <p class="card-text">
                {{ task.description[:100] }}{% if task.description|length > 100
                %}...{% endif %}
              </p>
              <small class="text-muted">
                {{ task.created_at.strftime('%Y/%m/%d %H:%M') }}
              </small>
            </div>
          </div>
        </div>
        {% endfor %}
      </div>
      {% else %}
      <div class="alert alert-info">
        まだタスクがありません。最初のタスクを作ってみましょう！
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

### 1. MVC パターンの基本

今日学んだ構造は「MVC パターン」の基本形です：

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

   - `http://localhost:5000/tasks` にアクセス
   - タスク一覧ページが表示される

3. **基本操作を確認**
   - 「新しいタスク」ボタンをクリック
   - タスクのタイトルと説明を入力
   - 「保存」ボタンで送信
   - 一覧ページに戻って新しいタスクが表示される

### 期待される結果

- ✅ タスク一覧ページが正常に表示される
- ✅ 新しいタスクの作成ができる
- ✅ 作成したタスクが一覧に表示される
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
- Flask のルート（URL 処理）の基本を理解した
- テンプレートエンジンで HTML に動的データを表示する方法を覚えた
- MVC パターンの基本構造を体験した

**明日予告**: ユーザー登録機能を追加して、「自分だけのメモ帳」から「みんなが使えるアプリ」に進化させます！
