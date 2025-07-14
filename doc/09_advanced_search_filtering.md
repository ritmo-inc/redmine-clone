# Day 9: 高度な検索・フィルタリング機能の実装

## 今日のゴール

タスク管理システムに高度な検索・フィルタリング機能を実装し、ユーザーが大量のタスクから効率的に必要な情報を見つけられるようにします。

## なぜこれを学ぶのか？

実際のプロジェクトでは、数百から数千のタスクが存在することも珍しくありません。そのような大量のデータの中から、特定の条件に合うタスクを素早く見つけるためには、高度な検索・フィルタリング機能が必要不可欠です。これは「情報の海で宝物を見つける」ような作業を効率化する重要な機能です。

## 実装内容

### 1. 検索フィルタリング関数の実装

まず、複数の条件でタスクを絞り込むための関数を作成しました。

**app/routes/task.py** に検索フィルタリング関数を追加：

```python
def apply_task_filters(query: Any, filters: dict[str, Any]) -> Any:
    """タスククエリにフィルタリング条件を適用"""
    # キーワード検索（タイトルまたは説明に含まれる）
    if filters['keyword']:
        keyword = f"%{filters['keyword']}%"
        query = query.filter(
            or_(
                Task.title.ilike(keyword),
                Task.description.ilike(keyword)
            )
        )

    # プロジェクトフィルタ
    if filters['project_id']:
        query = query.filter(Task.project_id == filters['project_id'])

    # ステータスフィルタ
    if filters['status_id']:
        query = query.filter(Task.status_id == filters['status_id'])

    # 優先度フィルタ
    if filters['priority']:
        query = query.filter(Task.priority == filters['priority'])

    # 担当者フィルタ
    if filters['assignee_id']:
        query = query.filter(Task.user_id == filters['assignee_id'])

    # 期限日フィルタ
    if filters['due_date_start']:
        try:
            start_date = datetime.strptime(filters['due_date_start'], '%Y-%m-%d').date()
            query = query.filter(Task.due_at >= start_date)
        except ValueError:
            pass

    if filters['due_date_end']:
        try:
            end_date = datetime.strptime(filters['due_date_end'], '%Y-%m-%d').date()
            query = query.filter(Task.due_at <= end_date)
        except ValueError:
            pass

    return query
```

### 2. ソート機能の実装

次に、様々な項目でのソート機能を実装しました：

```python
def apply_task_sorting(query: Any, sort_by: str, sort_order: str) -> Any:
    """タスククエリにソート条件を適用"""
    # ソート対象のカラムを決定
    sort_column = Task.created_at  # デフォルト

    if sort_by == 'title':
        sort_column = Task.title
    elif sort_by == 'status_id':
        sort_column = Task.status_id
    elif sort_by == 'priority':
        sort_column = Task.priority
    elif sort_by == 'due_at':
        sort_column = Task.due_at
    elif sort_by == 'updated_at':
        sort_column = Task.updated_at
    elif sort_by == 'project_id':
        sort_column = Task.project_id

    # ソート方向を適用
    if sort_order == 'asc':
        query = query.order_by(asc(sort_column))
    else:
        query = query.order_by(desc(sort_column))

    # 副次ソート（作成日の降順）
    if sort_by != 'created_at':
        query = query.order_by(desc(Task.created_at))

    return query
```

### 3. タスク一覧画面の拡張

**list_tasks**関数を拡張して、多様な検索条件に対応：

```python
@task_bp.route("/")
@login_required
def list_tasks() -> ResponseType:
    """タスク一覧を表示（高度な検索・フィルタリング機能付き）"""
    now = datetime.now()

    # フィルタリング用のパラメータを取得
    filters = {
        'keyword': request.args.get('keyword', '').strip(),
        'project_id': request.args.get('project_id', type=int),
        'status_id': request.args.get('status_id', type=int),
        'priority': request.args.get('priority', type=int),
        'assignee_id': request.args.get('assignee_id', type=int),
        'due_date_start': request.args.get('due_date_start'),
        'due_date_end': request.args.get('due_date_end'),
        'created_date_start': request.args.get('created_date_start'),
        'created_date_end': request.args.get('created_date_end'),
        'sort_by': request.args.get('sort_by', 'created_at'),
        'sort_order': request.args.get('sort_order', 'desc'),
    }

    # 基本クエリの構築
    if current_user.is_admin:
        query = Task.query
    else:
        member_project_ids = (
            db.session.query(project_members.c.project_id)
            .filter(project_members.c.user_id == current_user.id)
            .subquery()
        )
        query = Task.query.join(Project).filter(
            (Project.created_by == current_user.id)
            | (Project.id.in_(db.session.query(member_project_ids.c.project_id)))
            | (Task.user_id == current_user.id)
        )

    # フィルタリングを適用
    query = apply_task_filters(query, filters)

    # ソート順を適用
    query = apply_task_sorting(
        query,
        str(filters['sort_by']),
        str(filters['sort_order'])
    )

    tasks = query.all()
```

### 4. due_at フィールドの追加

期限日による検索を可能にするため、Task モデルに`due_at`フィールドを追加しました：

```python
# app/models/task.py
class Task(db.Model):
    # ...existing fields...
    due_at: Mapped[Optional[datetime]] = mapped_column(db.DateTime, nullable=True)
    # ...rest of the fields...
```

マイグレーションを作成・適用：

```bash
poetry run flask db migrate -m "Add due_at field to Task model"
poetry run flask db upgrade
```

### 5. フロントエンドの拡張

**app/templates/task/list.html** の検索フォームを拡張：

```html
<form method="get" action="{{ url_for('task.list_tasks') }}" id="filter-form">
  <div class="row g-3">
    <!-- キーワード検索 -->
    <div class="col-md-4">
      <div class="form-group">
        <label for="keyword" class="form-label">キーワード</label>
        <input type="text" class="form-control" id="keyword" name="keyword"
               value="{{ filters.keyword or '' }}" placeholder="タイトルまたは説明">
      </div>
    </div>

    <!-- プロジェクト選択 -->
    <div class="col-md-4">
      <div class="form-group">
        <label for="project_id" class="form-label">プロジェクト</label>
        <select class="form-select" id="project_id" name="project_id">
          <option value="">すべてのプロジェクト</option>
          {% for project in projects %}
          <option value="{{ project.id }}"
                  {% if filters.project_id and filters.project_id == project.id|int %}selected{% endif %}>
            {{ project.title }}
          </option>
          {% endfor %}
        </select>
      </div>
    </div>

    <!-- ステータス選択 -->
    <div class="col-md-4">
      <div class="form-group">
        <label for="status_id" class="form-label">ステータス</label>
        <select class="form-select" id="status_id" name="status_id">
          <option value="">すべてのステータス</option>
          {% for status_id, status in task_statuses.items() %}
          <option value="{{ status_id }}"
                  {% if filters.status_id and filters.status_id == status_id|int %}selected{% endif %}>
            {{ status.label }}
          </option>
          {% endfor %}
        </select>
      </div>
    </div>

    <!-- 担当者選択 -->
    <div class="col-md-4">
      <div class="form-group">
        <label for="assignee_id" class="form-label">担当者</label>
        <select class="form-select" id="assignee_id" name="assignee_id">
          <option value="">すべての担当者</option>
          {% for user in users %}
          <option value="{{ user.id }}"
                  {% if filters.assignee_id and filters.assignee_id == user.id|int %}selected{% endif %}>
            {{ user.name }}
          </option>
          {% endfor %}
        </select>
      </div>
    </div>

    <!-- 期限日範囲 -->
    <div class="col-md-4">
      <div class="form-group">
        <label class="form-label">期限日</label>
        <div class="input-group">
          <input type="date" class="form-control" name="due_date_start"
                 value="{{ filters.due_date_start or '' }}">
          <span class="input-group-text">〜</span>
          <input type="date" class="form-control" name="due_date_end"
                 value="{{ filters.due_date_end or '' }}">
        </div>
      </div>
    </div>

    <!-- ソート順 -->
    <div class="col-md-4">
      <div class="form-group">
        <label class="form-label">ソート順</label>
        <select class="form-select" name="sort_by">
          <option value="created_at" {% if filters.sort_by == 'created_at' %}selected{% endif %}>作成日</option>
          <option value="updated_at" {% if filters.sort_by == 'updated_at' %}selected{% endif %}>更新日</option>
          <option value="due_at" {% if filters.sort_by == 'due_at' %}selected{% endif %}>期限日</option>
          <option value="priority" {% if filters.sort_by == 'priority' %}selected{% endif %}>優先度</option>
          <option value="title" {% if filters.sort_by == 'title' %}selected{% endif %}>タイトル</option>
        </select>
      </div>
    </div>

    <!-- ソート方向 -->
    <div class="col-md-4">
      <div class="form-group">
        <label class="form-label">ソート方向</label>
        <select class="form-select" name="sort_order">
          <option value="asc" {% if filters.sort_order == 'asc' %}selected{% endif %}>昇順</option>
          <option value="desc" {% if filters.sort_order == 'desc' or not filters.sort_order %}selected{% endif %}>降順</option>
        </select>
      </div>
    </div>
  </div>

  <div class="mt-3 d-flex justify-content-end">
    <button type="reset" class="btn btn-outline-secondary me-2">
      <i class="fas fa-undo"></i> リセット
    </button>
    <button type="submit" class="btn btn-primary">
      <i class="fas fa-search"></i> 検索
    </button>
  </div>
</form>
```

## ポイント解説

### 1. SQL クエリの動的構築

**条件分岐による柔軟な検索**：ユーザーが入力した条件のみをクエリに追加することで、効率的な検索を実現しています。馬術で言えば、騎手が馬に与える指示を状況に応じて調整するのと同じです。

**`ilike`によるあいまい検索**：PostgreSQL や SQLite で大文字小文字を区別しない部分一致検索を実現しています。

### 2. 日付フィルタリング

**日付の範囲検索**：開始日と終了日を指定して、期限日の範囲で絞り込めます。

**エラーハンドリング**：不正な日付フォーマットが入力された場合も、try-except 文で適切に処理しています。

### 3. 複合ソート

**主ソートと副ソート**：ユーザーが指定した項目で主ソートを行い、同じ値の場合は作成日で副ソートを行います。

**動的なソート列決定**：文字列パラメータに基づいて、実際のデータベースカラムを動的に選択しています。

### 4. フロントエンドの工夫

**状態保持**：検索実行後も、フィルター条件がフォームに保持され、ユーザーが条件を調整しやすくなっています。

**直感的な UI**：日付範囲は「〜」記号で視覚的にわかりやすく、ソート方向は「昇順」「降順」で明確に表示しています。

## 今日の成果

サーバーを起動（http://127.0.0.1:5003）して、以下の機能を確認してください：

1. **キーワード検索**でタイトルや説明を部分一致検索
2. **プロジェクト・ステータス・担当者**による絞り込み
3. **期限日の範囲指定**による検索
4. **複数条件の組み合わせ**検索
5. **様々な項目でのソート**（昇順・降順）
6. **検索条件の保持**（検索後もフォームに条件が残る）

## まとめ

- 複数条件による高度な検索・フィルタリング機能を実装
- SQL クエリの動的構築により効率的なデータ取得を実現
- 日付範囲検索やあいまい検索など実用的な機能を追加
- ユーザビリティを重視したフロントエンド設計
- データベースモデルの拡張（due_at フィールド追加）

## 更新履歴

- Day 9: 初版作成 - 高度な検索・フィルタリング機能の実装
