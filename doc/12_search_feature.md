# Day 12: シンプル検索機能

---

## 今日のゴール

タスクとプロジェクトに基本的な検索機能を追加し、必要な情報を素早く見つけられるようにします。

---

## なぜこれを学ぶのか？

タスクが増えてくると、**特定のタスクを見つけるのが大変**になってきます。検索機能があることで、ユーザーの利便性が大幅に向上します。

---

## 実装内容

### ステップ 1: タスク検索機能の追加

まず、既存のタスク一覧に検索機能を追加しましょう：

```python
# app/routes/task.py の index関数を拡張
@task_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    # 検索クエリの取得
    search_query = request.args.get('search', '').strip()
    
    # 基本クエリ
    query = Task.query
    
    # 検索条件の追加
    if search_query:
        # タイトルまたは説明に検索語が含まれるタスクを検索
        search_pattern = f'%{search_query}%'
        query = query.filter(
            db.or_(
                Task.title.ilike(search_pattern),
                Task.description.ilike(search_pattern)
            )
        )
    
    # 既存のフィルタリング（ステータス、優先度など）
    status_filter = request.args.get('status', '')
    if status_filter:
        query = query.filter(Task.status == TaskStatus(status_filter))
    
    # 並び順とページネーション
    tasks = query.order_by(Task.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('task/index.html',
                         title='タスク一覧',
                         tasks=tasks,
                         search_query=search_query)
```

### ステップ 2: 検索フォームの追加

タスク一覧画面に検索ボックスを追加します：

```html
<!-- app/templates/task/index.html の検索フォーム -->
<div class="card mb-4">
  <div class="card-header">
    <h6 class="mb-0">🔍 タスク検索</h6>
  </div>
  <div class="card-body">
    <form method="GET" class="row g-3">
      <div class="col-md-8">
        <div class="input-group">
          <span class="input-group-text">
            <i class="fas fa-search"></i>
          </span>
          <input
            type="text"
            name="search"
            class="form-control"
            placeholder="タスクのタイトルや説明を検索..."
            value="{{ search_query }}"
          />
        </div>
      </div>
      
      <div class="col-md-4">
        <button type="submit" class="btn btn-primary">
          <i class="fas fa-search me-2"></i>検索
        </button>
        <a href="{{ url_for('task.index') }}" class="btn btn-outline-secondary ms-2">
          <i class="fas fa-times me-2"></i>クリア
        </a>
      </div>
    </form>
  </div>
</div>

<!-- 検索結果の表示 -->
{% if search_query %}
<div class="alert alert-info">
  「{{ search_query }}」の検索結果: {{ tasks.total }}件
</div>
{% endif %}
```

### ステップ 3: プロジェクト検索の追加

同様にプロジェクト一覧にも検索機能を追加します：

```python
# app/routes/project.py の index関数を拡張
@project_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    # 検索クエリの取得
    search_query = request.args.get('search', '').strip()
    
    # 基本クエリ
    query = Project.query.filter_by(is_active=True)
    
    # 検索条件の追加
    if search_query:
        search_pattern = f'%{search_query}%'
        query = query.filter(
            db.or_(
                Project.name.ilike(search_pattern),
                Project.description.ilike(search_pattern)
            )
        )
    
    projects = query.order_by(Project.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('project/index.html',
                         title='プロジェクト一覧',
                         projects=projects,
                         search_query=search_query)
```

### ステップ 4: 検索フォームの作成

```python
# app/forms/search.py（新規作成）
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, SelectField
from wtforms.validators import Optional, Length

class SearchForm(FlaskForm):
    """検索フォーム"""
    search = StringField('検索キーワード', 
                        validators=[Optional(), Length(max=100)],
                        render_kw={'placeholder': 'キーワードを入力...'})
    
    category = SelectField('カテゴリー',
                          choices=[
                              ('', '全て'),
                              ('task', 'タスク'),
                              ('project', 'プロジェクト')
                          ],
                          validators=[Optional()])
    
    submit = SubmitField('検索')
```

---

## ポイント解説

**基本検索機能の重要な概念**

1. **LIKE演算子**: `ilike()` を使った大文字小文字を区別しない部分一致検索
2. **OR条件**: `db.or_()` を使って複数のフィールドから検索
3. **ワイルドカード**: `%検索語%` で前後に任意の文字を許可
4. **ユーザビリティ**: 検索結果の件数表示とクリア機能

往々にして、検索は牧草地で特定の馬を見つけるようなもんですな。**適切な手がかりがあれば、広い場所でも目的のものがすぐに見つかる**というわけです。

---

## 今日の成果

動作確認してみましょう：

1. タスク一覧で「会議」と検索すると、タイトルや説明に「会議」が含まれるタスクが表示される
2. プロジェクト一覧でも同様に検索できる
3. 検索結果の件数が表示される
4. クリアボタンで検索状態をリセットできる

---

## まとめ

- **基本検索**: LIKE演算子による部分一致検索を実装
- **複数フィールド検索**: タイトルと説明の両方から検索可能
- **ユーザビリティ**: 検索結果表示とクリア機能でUX向上
- **拡張性**: 将来的により高度な検索機能を追加する基盤が完成

明日はコメント機能で、タスクにコミュニケーション機能を追加します！
