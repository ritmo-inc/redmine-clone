# Day 10: ページネーション機能の実装

## 今日のゴール

タスク一覧画面にページネーション機能を実装し、大量のタスクデータを効率的に表示・ナビゲーションできる機能を提供します。

## なぜこれを学ぶのか？

アプリケーションが成長し、タスクデータが増加してくると、全データを一度に表示することはパフォーマンス上問題となります。ページネーション機能は、データを適切な単位で分割表示し、ユーザーが快適にアプリケーションを利用できるようにする重要な機能です。これは、**雑誌のページをめくるように**、データを整理して見せる技術なのです。

## 実装内容

### 1. Flask-SQLAlchemy の paginate 機能を活用

Flask-SQLAlchemy が提供する paginate()メソッドを使って、クエリ結果を自動でページ分割します。

```python
# app/routes/task.py（抜粋）
def list_tasks():
    page = request.args.get('page', 1, type=int)
    per_page = 20  # 1ページあたりの表示件数

    query = apply_task_filters(query, request.args)
    query = apply_task_sorting(query, request.args)

    # ページネーション処理
    tasks = query.paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    return render_template('task/list.html',
                         tasks=tasks,
                         projects=projects,
                         users=users)
```

### 2. テンプレートでのページネーション表示

タスク一覧テンプレートに Bootstrap ベースのページネーション UI を追加します。

```html
<!-- app/templates/task/list.html（抜粋） -->
<!-- タスクリスト表示部分 -->
{% for task in tasks.items %}
<tr
  class="{% if task.due_at and task.due_at < moment().datetime %}table-danger{% endif %}
           {% if task.start_at %}table-info{% endif %}"
>
  <!-- タスク表示内容 -->
</tr>
{% endfor %}

<!-- ページネーション部分 -->
{% if tasks.pages > 1 %}
<nav aria-label="ページナビゲーション" class="mt-4">
  <ul class="pagination justify-content-center">
    <!-- 前のページボタン -->
    {% if tasks.has_prev %}
    <li class="page-item">
      <a
        class="page-link"
        href="{{ url_for('task.list_tasks', page=tasks.prev_num, **request.args) }}"
        >&laquo; 前へ</a
      >
    </li>
    {% endif %}

    <!-- ページ番号ボタン -->
    {% for page_num in tasks.iter_pages() %} {% if page_num %} {% if page_num !=
    tasks.page %}
    <li class="page-item">
      <a
        class="page-link"
        href="{{ url_for('task.list_tasks', page=page_num, **request.args) }}"
        >{{ page_num }}</a
      >
    </li>
    {% else %}
    <li class="page-item active">
      <span class="page-link">{{ page_num }}</span>
    </li>
    {% endif %} {% else %}
    <li class="page-item disabled">
      <span class="page-link">…</span>
    </li>
    {% endif %} {% endfor %}

    <!-- 次のページボタン -->
    {% if tasks.has_next %}
    <li class="page-item">
      <a
        class="page-link"
        href="{{ url_for('task.list_tasks', page=tasks.next_num, **request.args) }}"
        >次へ &raquo;</a
      >
    </li>
    {% endif %}
  </ul>
</nav>

<!-- ページ情報表示 -->
<div class="text-center text-muted mt-2">
  {{ tasks.total }}件中 {{ (tasks.page - 1) * tasks.per_page + 1 }}～{{
  (tasks.page - 1) * tasks.per_page + tasks.items|length }}件を表示
</div>
{% endif %}
```

### 3. マイタスク画面でのページネーション対応

マイタスク画面でも同様にページネーション機能を実装します。

```python
# app/routes/task.py（my_tasks関数の抜粋）
@task_bp.route('/my_tasks')
@login_required
def my_tasks():
    page = request.args.get('page', 1, type=int)
    per_page = 20

    query = Task.query.filter_by(user_id=current_user.id)
    query = apply_task_filters(query, request.args)
    query = apply_task_sorting(query, request.args)

    tasks = query.paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    return render_template('task/my_tasks.html',
                         tasks=tasks,
                         projects=projects,
                         users=users)
```

## ポイント解説

### 1. Flask-SQLAlchemy の paginate メソッド

Flask-SQLAlchemy の paginate メソッドは、クエリ結果を自動でページ分割してくれる強力な機能です。まるで本のページを自動で整理してくれる図書館司書のような存在です。

**主要なパラメータ：**

- `page`: 表示したいページ番号（1 から開始）
- `per_page`: 1 ページあたりの表示件数
- `error_out`: ページが存在しない場合の動作（False で 404 エラーを回避）

**戻り値の主要属性：**

- `items`: そのページのデータ一覧
- `page`: 現在のページ番号
- `pages`: 総ページ数
- `total`: 総データ件数
- `has_prev`/`has_next`: 前/次のページが存在するか
- `prev_num`/`next_num`: 前/次のページ番号

### 2. URL パラメータの維持

ページネーションリンクで検索条件やソート条件を維持するため、`**request.args`を使って現在のクエリパラメータを引き継いでいます。これにより、フィルタリング状態を保ったままページを移動できます。

### 3. Bootstrap のページネーションコンポーネント

Bootstrap の標準ページネーションクラスを使用することで、統一感のある美しい UI を実現しています。`pagination`、`page-item`、`page-link`クラスの適切な組み合わせが重要です。

## 今日の成果

ページネーション機能の実装により、以下が実現できました：

1. **パフォーマンス向上**: 大量データを一度に読み込まないため、ページ表示速度が向上
2. **ユーザビリティ向上**: 直感的なページナビゲーションでデータ探索が容易
3. **フィルタ条件維持**: 検索・ソート条件を保ったままページ移動が可能

### 動作確認手順

1. `task run`でサーバーを起動
2. タスク一覧画面（/tasks）にアクセス
3. 20 件以上のタスクがある場合、ページネーション操作を確認
4. フィルタリング適用後、ページ移動してもフィルタ条件が維持されることを確認
5. マイタスク画面（/tasks/my_tasks）でも同様の動作を確認

## まとめ

- Flask-SQLAlchemy の paginate メソッドで簡単にページネーション実装
- URL パラメータ維持により、フィルタ条件を保ったページ移動を実現
- Bootstrap の標準コンポーネントで統一感のある UI を構築
- パフォーマンスとユーザビリティの両方を向上

## 更新履歴

- Day 10: 初版作成
