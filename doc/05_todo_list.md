# Day 5: 📋 初めての To-Do リスト

---

## 今日のゴール

やることリストを作成・表示・管理できる実用的な To-Do 機能を完成させる

---

## なぜこれを学ぶのか？

今日から「実際に使えるアプリ」に進化します！タスク管理の基本である「作成・表示・完了」の流れを通して、Web アプリケーションの核心的な機能を学びます。

---

## 実装内容

### 1. 既存のシンプル To-Do 機能の確認

現在実装されているシンプル To-Do 機能を確認しましょう：

```python
# app/models/simple_models.py
class SimpleTodo(db.Model):
    """シンプルなTo-Do機能"""
    __tablename__ = 'simple_todo'
    
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String(200), nullable=False)
    is_completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    def mark_complete(self):
        """タスクを完了にする"""
        self.is_completed = True
        self.completed_at = datetime.utcnow()
    
    def mark_incomplete(self):
        """タスクを未完了に戻す"""
        self.is_completed = False
        self.completed_at = None
    
    @property
    def status_badge(self):
        """ステータス表示用のバッジ"""
        if self.is_completed:
            return {'text': '完了', 'class': 'bg-success'}
        return {'text': '未完了', 'class': 'bg-warning'}
```

### 2. To-Do 一覧機能の実装

```python
# app/routes/simple.py の todos_list 関数
@simple_bp.route("/todos")
def todos_list():
    """To-Do一覧ページ"""
    todos = SimpleTodo.query.order_by(SimpleTodo.created_at.desc()).all()
    
    # 統計情報（初心者にとって「動いてる感」が大事）
    total_count = len(todos)
    completed_count = sum(1 for todo in todos if todo.is_completed)
    remaining_count = total_count - completed_count
    
    stats = {
        'total': total_count,
        'completed': completed_count,
        'remaining': remaining_count,
        'completion_rate': (completed_count / total_count * 100) if total_count > 0 else 0
    }
    
    return render_template('simple/todos_list.html', todos=todos, stats=stats)
```

### 3. To-Do 作成機能

```python
@simple_bp.route("/todos/new", methods=["GET", "POST"])
def todos_new():
    """新しいTo-Doを作成"""
    if request.method == "POST":
        text = request.form.get("text", "").strip()
        
        if not text:
            flash("❌ To-Doの内容を入力してください", "error")
            return render_template("simple/todos_new.html")
        
        # 新しいTo-Doを作成
        todo = SimpleTodo()
        todo.text = text
        
        db.session.add(todo)
        db.session.commit()
        
        flash(f"✅ To-Do「{text}」を追加しました！", "success")
        return redirect(url_for("simple.todos_list"))
    
    return render_template("simple/todos_new.html")
```

### 4. To-Do 一覧テンプレート

```html
<!-- app/templates/simple/todos_list.html -->
{% extends "base.html" %}

{% block title %}✅ To-Do リスト{% endblock %}

{% block content %}
<div class="container">
    <div class="row">
        <div class="col-md-12">
            <div class="d-flex justify-content-between align-items-center mb-4">
                <h2>✅ To-Do リスト</h2>
                <a href="{{ url_for('simple.todos_new') }}" class="btn btn-primary">
                    ➕ 新しいタスク
                </a>
            </div>
            
            <!-- 進捗統計 -->
            <div class="row mb-4">
                <div class="col-md-3">
                    <div class="card text-center">
                        <div class="card-body">
                            <h5 class="card-title">{{ stats.total }}</h5>
                            <p class="card-text">総タスク数</p>
                        </div>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="card text-center">
                        <div class="card-body">
                            <h5 class="card-title text-success">{{ stats.completed }}</h5>
                            <p class="card-text">完了済み</p>
                        </div>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="card text-center">
                        <div class="card-body">
                            <h5 class="card-title text-warning">{{ stats.remaining }}</h5>
                            <p class="card-text">残りタスク</p>
                        </div>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="card text-center">
                        <div class="card-body">
                            <h5 class="card-title text-info">{{ "%.1f"|format(stats.completion_rate) }}%</h5>
                            <p class="card-text">完了率</p>
                        </div>
                    </div>
                </div>
            </div>
            
            <!-- To-Doリスト -->
            {% if todos %}
                <div class="card">
                    <div class="card-body">
                        <div class="list-group list-group-flush">
                            {% for todo in todos %}
                            <div class="list-group-item">
                                <div class="d-flex justify-content-between align-items-center">
                                    <div class="d-flex align-items-center">
                                        <form method="POST" action="{{ url_for('simple.todos_toggle', todo_id=todo.id) }}" style="display: inline;">
                                            <button type="submit" class="btn btn-sm me-3 {{ 'btn-success' if todo.is_completed else 'btn-outline-secondary' }}">
                                                {% if todo.is_completed %}
                                                    ✅
                                                {% else %}
                                                    ⭕
                                                {% endif %}
                                            </button>
                                        </form>
                                        <div>
                                            <span class="{{ 'text-decoration-line-through text-muted' if todo.is_completed else '' }}">
                                                {{ todo.text }}
                                            </span>
                                            <br>
                                            <small class="text-muted">
                                                作成: {{ todo.created_at.strftime('%Y/%m/%d %H:%M') }}
                                                {% if todo.completed_at %}
                                                    | 完了: {{ todo.completed_at.strftime('%Y/%m/%d %H:%M') }}
                                                {% endif %}
                                            </small>
                                        </div>
                                    </div>
                                    
                                    <div>
                                        <span class="badge {{ todo.status_badge.class }}">
                                            {{ todo.status_badge.text }}
                                        </span>
                                        <form method="POST" action="{{ url_for('simple.todos_delete', todo_id=todo.id) }}" 
                                              style="display: inline;" 
                                              onsubmit="return confirm('本当に削除しますか？')">
                                            <button type="submit" class="btn btn-sm btn-outline-danger ms-2">
                                                🗑️
                                            </button>
                                        </form>
                                    </div>
                                </div>
                            </div>
                            {% endfor %}
                        </div>
                    </div>
                </div>
            {% else %}
                <div class="alert alert-info text-center">
                    <h4>📝 まだタスクがありません</h4>
                    <p>最初のタスクを作成して始めましょう！</p>
                    <a href="{{ url_for('simple.todos_new') }}" class="btn btn-primary">
                        ➕ 最初のタスクを作成
                    </a>
                </div>
            {% endif %}
        </div>
    </div>
</div>
{% endblock %}
```

### 5. タスク作成テンプレート

```html
<!-- app/templates/simple/todos_new.html -->
{% extends "base.html" %}

{% block title %}➕ 新しいタスク{% endblock %}

{% block content %}
<div class="container">
    <div class="row justify-content-center">
        <div class="col-md-8">
            <div class="card">
                <div class="card-header">
                    <h3>➕ 新しいタスクを追加</h3>
                </div>
                <div class="card-body">
                    <form method="POST">
                        <div class="mb-3">
                            <label for="text" class="form-label">タスクの内容</label>
                            <input type="text" class="form-control" id="text" name="text" 
                                   placeholder="例：プレゼン資料を作成する" required maxlength="200">
                            <div class="form-text">200文字以内で入力してください</div>
                        </div>
                        
                        <div class="d-flex justify-content-between">
                            <a href="{{ url_for('simple.todos_list') }}" class="btn btn-secondary">
                                ⬅️ 戻る
                            </a>
                            <button type="submit" class="btn btn-primary">
                                ✅ タスクを追加
                            </button>
                        </div>
                    </form>
                </div>
            </div>
            
            <!-- 使い方のヒント -->
            <div class="alert alert-info mt-4">
                <h6>💡 タスク作成のコツ</h6>
                <ul class="mb-0">
                    <li>具体的で実行可能な内容にしましょう</li>
                    <li>大きなタスクは小さく分割しましょう</li>
                    <li>「〜を完了する」など、明確な目標にしましょう</li>
                </ul>
            </div>
        </div>
    </div>
</div>
{% endblock %}
```

### 6. タスクの完了切り替え機能

```python
@simple_bp.route("/todos/<int:todo_id>/toggle", methods=["POST"])
def todos_toggle(todo_id):
    """To-Doの完了状態を切り替え"""
    todo = db.get_or_404(SimpleTodo, todo_id)
    
    if todo.is_completed:
        todo.mark_incomplete()
        flash(f"⭕ 「{todo.text}」を未完了に戻しました", "info")
    else:
        todo.mark_complete()
        flash(f"🎉 「{todo.text}」完了です！お疲れさまでした！", "success")
    
    db.session.commit()
    return redirect(url_for("simple.todos_list"))

@simple_bp.route("/todos/<int:todo_id>/delete", methods=["POST"])
def todos_delete(todo_id):
    """To-Doの削除"""
    todo = db.get_or_404(SimpleTodo, todo_id)
    text = todo.text
    
    db.session.delete(todo)
    db.session.commit()
    
    flash(f"🗑️ To-Do「{text}」を削除しました", "info")
    return redirect(url_for("simple.todos_list"))
```

### 7. ホームページからのナビゲーション

```python
@simple_bp.route("/")
def index():
    """シンプル機能のホーム"""
    # 簡単な統計
    notes_count = SimpleNote.query.count()
    todos_count = SimpleTodo.query.count()
    completed_todos = SimpleTodo.query.filter_by(is_completed=True).count()
    
    stats = {
        'notes': notes_count,
        'todos': todos_count,
        'completed_todos': completed_todos
    }
    
    return render_template('simple/index.html', stats=stats)
```

---

## ポイント解説

### 1. CRUD操作の基本

今日実装した機能は「CRUD」と呼ばれる基本操作です：

- **Create（作成）**: 新しいタスクを追加
- **Read（読取）**: タスクの一覧表示
- **Update（更新）**: 完了状態の切り替え
- **Delete（削除）**: タスクの削除

**例え話**: 手帳の「書く・読む・消す・修正する」と同じ基本操作です。

### 2. 状態管理の重要性

```python
def mark_complete(self):
    self.is_completed = True
    self.completed_at = datetime.utcnow()
```

タスクの「状態」を正確に管理することで、進捗が見えるアプリになります。

**例え話**: 信号機の「赤・青・黄」のように、データにも「状態」があり、それを正確に管理することが重要です。

### 3. ユーザーフィードバックの重要性

```python
flash(f"🎉 「{todo.text}」完了です！お疲れさまでした！", "success")
```

ユーザーのアクションに対する即座のフィードバックで、使いやすさが向上します。

**例え話**: 自動販売機で「ありがとうございました」と音声が出るように、アクションの結果を分かりやすく伝えることが大切です。

---

## 今日の成果

以下の手順で動作確認をしてください：

### 動作確認手順

1. **サーバーを起動**
   ```bash
   task run
   ```

2. **To-Do機能をテスト**
   - `http://localhost:5000/simple/todos` にアクセス
   - 初回は「まだタスクがありません」が表示される

3. **タスクの作成**
   - 「新しいタスク」をクリック
   - タスク内容を入力して作成
   - 一覧ページに戻って確認

4. **タスクの完了**
   - タスクの⭕ボタンをクリック
   - ✅に変わり、テキストに取り消し線が表示される
   - 完了時刻が記録される

5. **統計情報の確認**
   - 複数のタスクを作成・完了して統計の変化を確認
   - 完了率が正しく計算される

6. **タスクの削除**
   - 🗑️ボタンで削除確認ダイアログが表示される
   - 削除後、一覧から消える

### 期待される結果

- ✅ タスクの作成・表示が正常に動作する
- ✅ 完了状態の切り替えができる
- ✅ 統計情報が正しく表示される
- ✅ タスクの削除ができる
- ✅ 適切なフィードバックメッセージが表示される

---

## 実用性のポイント

### 1. 直感的な操作
- ⭕/✅ボタンで一目で状態が分かる
- ワンクリックで状態変更できる
- 確認ダイアログで誤操作を防止

### 2. 視覚的なフィードバック
- 完了タスクは取り消し線とグレー表示
- カラフルな統計カード
- 分かりやすいアイコン使用

### 3. 実用的な情報表示
- 作成日時と完了日時の記録
- 進捗率の自動計算
- タスク数の統計情報

---

## まとめ

- CRUD操作の基本を実装した
- タスクの状態管理を学んだ
- ユーザーフィードバックの重要性を理解した
- 統計情報による「見える化」を実現した

**明日予告**: タスクに「完了チェック」機能を追加して、達成感を視覚化します！完了したタスクを見ることで、自分の頑張りが実感できるアプリに進化させましょう！
