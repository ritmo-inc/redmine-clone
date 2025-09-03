---
marp: true
theme: default
class:
  - lead
  - invert

style: |
  .bulk-hero {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin: 20px 0;
    text-align: center;
    box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
  }
  .efficiency-box {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    color: white;
    padding: 20px;
    border-radius: 12px;
    margin: 20px 0;
    box-shadow: 0 8px 25px rgba(240, 147, 251, 0.25);
  }
  .code-elegant {
    background: linear-gradient(135deg, #2d3748 0%, #1a1a1a 100%);
    color: #f7fafc;
    padding: 20px;
    border-radius: 10px;
    margin: 15px 0;
    border-left: 4px solid #667eea;
  }
  .concept-highlight {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
    color: white;
    padding: 15px;
    border-radius: 8px;
    margin: 15px 0;
    box-shadow: 0 6px 20px rgba(79, 172, 254, 0.2);
  }
---

# Day 14: 🎯 シンプル一括操作機能

<div class="bulk-hero">

## 今日学ぶこと 🎯

**複数のタスクを一度に「完了」にして、効率的なタスク管理ができるようにする**

一括操作の魔法で、作業効率を劇的にアップ！

---

### 📊 実装ステップ一覧

| パート | 内容 | ステップ数 | 所要時間 |
|--------|------|-----------|----------|
| **Part 1** | チェックボックス追加 | 2ステップ | 20分 |
| **Part 2** | 一括完了ルート作成 | 2ステップ | 25分 |
| **Part 3** | JavaScript制御 | 3ステップ | 30分 |
| **Part 4** | 権限チェック機能 | 2ステップ | 20分 |
| **合計** | - | **9ステップ** | **約95分** |

---

### 🎯 一括操作機能概要

| 機能名 | 用途 | 実装方法 | セキュリティ |
|--------|------|----------|-------------|
| **チェックボックス選択** | 複数タスク選択 | HTMLフォーム | 表示制御 |
| **全選択機能** | 一括選択・解除 | JavaScript | クライアント制御 |
| **一括完了処理** | 選択タスク状態変更 | サーバー処理 | 権限チェック |
| **確認ダイアログ** | 誤操作防止 | JavaScript確認 | ユーザビリティ |

---

### 🔒 セキュリティ・権限制御

| セキュリティ項目 | 実装方法 | 対象処理 |
|-----------------|----------|----------|
| **権限チェック** | 作成者・担当者のみ | 一括操作対象 |
| **CSRF保護** | Flask-WTF | POST処理 |
| **入力検証** | task_ids配列検証 | フォーム処理 |
| **エラーハンドリング** | try-catch + rollback | データベース操作 |

</div>

---

## なぜこれを学ぶのか？ 🤔

実際の仕事では、似たようなタスクがたくさんあります。

<div class="efficiency-box">

**⚡ 一括操作のパワー**

**例え話**: 洗濯物を一枚ずつ干すより、まとめて干した方が効率的！

- 📝 会議の議事録作成タスクが 10 個 → 会議後に一括完了
- 🧪 テスト項目が 20 個 → テスト終了後に一括完了
- 📋 ドキュメント確認タスクが 5 個 → 確認完了後に一括完了

**一つずつ完了にするのは時間の無駄**ですよね。
チェックボックスで複数選択して、一括で完了にする機能を作ります。

</div>

---

## 実装内容 🛠️

### ステップ 1: タスク一覧にチェックボックスを追加

<div class="code-elegant">

まずは、タスク一覧ページにチェックボックスを追加します。

```html
<!-- app/templates/task/list.html の修正 -->
{% extends "base.html" %}
{% block content %}
<div class="container mt-4">
    <div class="d-flex justify-content-between align-items-center mb-4">
        <h1>📋 タスク一覧</h1>
        <a href="{{ url_for('task.create') }}" class="btn btn-primary">
            <i class="fas fa-plus"></i> 新しいタスク
        </a>
    </div>

    {% if tasks %}
    <!-- 一括操作パネル -->
    <div class="card mb-4">
        <div class="card-body">
            <h6 class="card-title">一括操作</h6>
            <form method="POST" action="{{ url_for('task.bulk_complete') }}" id="bulk-form">
                {{ csrf_token() }}
                <div class="row align-items-end">
                    <div class="col-md-6">
                        <label class="form-check">
                            <input type="checkbox" id="select-all" class="form-check-input">
                            <span class="form-check-label">すべて選択</span>
                        </label>
                    </div>
                    <div class="col-md-6 text-end">
                        <button type="submit" class="btn btn-success" id="bulk-complete-btn" disabled>
                            <i class="fas fa-check"></i> 選択したタスクを完了にする
                        </button>
                    </div>
                </div>
            </form>
        </div>
    </div>

    <!-- タスクテーブル -->
    <div class="table-responsive">
        <table class="table table-hover">
            <thead class="table-dark">
                <tr>
                    <th width="40">選択</th>
                    <th>タイトル</th>
                    <th>プロジェクト</th>
                    <th>担当者</th>
                    <th>期限</th>
                    <th>ステータス</th>
                    <th>操作</th>
                </tr>
            </thead>
            <tbody>
                {% for task in tasks %}
                <tr {% if task.status == 'done' %}class="table-success"{% endif %}>
                    <td>
                        {% if task.status != 'done' %}
                        <input type="checkbox" name="task_ids" value="{{ task.id }}"
                               class="form-check-input task-checkbox">
                        {% endif %}
                    </td>
                    <td>
                        <a href="{{ url_for('task.detail', id=task.id) }}"
                           class="text-decoration-none">
                            {{ task.title }}
                        </a>
                    </td>
                    <td>
                        {% if task.project %}
                        <span class="badge" style="background-color: {{ task.project.color }}">
                            {{ task.project.name }}
                        </span>
                        {% else %}
                        <span class="text-muted">未分類</span>
                        {% endif %}
                    </td>
                    <td>
                        {% if task.assignee %}
                        {{ task.assignee.display_name or task.assignee.name }}
                        {% else %}
                        <span class="text-muted">未割り当て</span>
                        {% endif %}
                    </td>
                    <td>
                        {% if task.due_date %}
                        <span class="{% if task.due_date < today %}text-danger{% endif %}">
                            {{ task.due_date.strftime('%Y-%m-%d') }}
                        </span>
                        {% else %}
                        <span class="text-muted">未設定</span>
                        {% endif %}
                    </td>
                    <td>
                        <span class="badge bg-{{ task.status_badge_color }}">
                            {{ task.status_label }}
                        </span>
                    </td>
                    <td>
                        <div class="btn-group" role="group">
                            <a href="{{ url_for('task.detail', id=task.id) }}"
                               class="btn btn-sm btn-outline-info">詳細</a>
                            <a href="{{ url_for('task.edit', id=task.id) }}"
                               class="btn btn-sm btn-outline-primary">編集</a>
                        </div>
                    </td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
    {% else %}
    <div class="text-center py-5">
        <div class="display-1 mb-4">📝</div>
        <h3 class="text-muted mb-3">まだタスクがありません</h3>
        <p class="text-muted mb-4">最初のタスクを作成してみましょう！</p>
        <a href="{{ url_for('task.create') }}" class="btn btn-primary btn-lg">
            <i class="fas fa-plus"></i> 最初のタスクを作成
        </a>
    </div>
    {% endif %}
</div>

<script>
// シンプルな一括選択JavaScript
document.addEventListener('DOMContentLoaded', function() {
    const selectAllCheckbox = document.getElementById('select-all');
    const taskCheckboxes = document.querySelectorAll('.task-checkbox');
    const bulkCompleteBtn = document.getElementById('bulk-complete-btn');
    const bulkForm = document.getElementById('bulk-form');

    // 全選択チェックボックスの処理
    selectAllCheckbox.addEventListener('change', function() {
        taskCheckboxes.forEach(checkbox => {
            checkbox.checked = this.checked;
        });
        updateBulkButton();
    });

    // 個別チェックボックスの処理
    taskCheckboxes.forEach(checkbox => {
        checkbox.addEventListener('change', function() {
            updateSelectAllState();
            updateBulkButton();
        });
    });

    // 全選択の状態を更新
    function updateSelectAllState() {
        const checkedCount = document.querySelectorAll('.task-checkbox:checked').length;
        const totalCount = taskCheckboxes.length;

        selectAllCheckbox.checked = checkedCount === totalCount;
        selectAllCheckbox.indeterminate = checkedCount > 0 && checkedCount < totalCount;
    }

    // 一括完了ボタンの有効/無効を切り替え
    function updateBulkButton() {
        const checkedCount = document.querySelectorAll('.task-checkbox:checked').length;
        bulkCompleteBtn.disabled = checkedCount === 0;

        if (checkedCount > 0) {
            bulkCompleteBtn.textContent = `選択した${checkedCount}個のタスクを完了にする`;
        } else {
            bulkCompleteBtn.textContent = '選択したタスクを完了にする';
        }
    }

    // フォーム送信時の確認
    bulkForm.addEventListener('submit', function(e) {
        const checkedCount = document.querySelectorAll('.task-checkbox:checked').length;
        if (checkedCount === 0) {
            e.preventDefault();
            alert('タスクを選択してください');
            return;
        }

        if (!confirm(`選択した${checkedCount}個のタスクを完了にしますか？`)) {
            e.preventDefault();
        }
    });
});
</script>
{% endblock %}
```

---

### ステップ 2: 一括完了ルートの追加

`app/routes/task.py` に一括完了の処理を追加します。

```python
# app/routes/task.py に追加
@task_bp.route('/bulk-complete', methods=['POST'])
@login_required
def bulk_complete():
    """
    選択したタスクを一括で完了にする

    学習ポイント：
    - フォームから複数の値を取得する方法
    - データベースの一括更新
    - フラッシュメッセージでの結果通知
    """
    # フォームから選択されたタスクIDを取得
    task_ids = request.form.getlist('task_ids')

    if not task_ids:
        flash('タスクが選択されていません', 'warning')
        return redirect(url_for('task.list_tasks'))

    try:
        # 選択されたタスクを取得（権限チェック付き）
        tasks = Task.query.filter(
            Task.id.in_(task_ids),
            # 自分のタスクまたは自分が割り当てられたタスクのみ
            db.or_(
                Task.user_id == current_user.id,
                Task.assignee_id == current_user.id
            )
        ).all()

        if not tasks:
            flash('更新可能なタスクがありません', 'warning')
            return redirect(url_for('task.list_tasks'))

        # 一括でステータスを「完了」に更新
        completed_count = 0
        for task in tasks:
            if task.status != TaskStatus.DONE:  # 既に完了していないもののみ
                task.status = TaskStatus.DONE
                task.updated_at = datetime.utcnow()
                completed_count += 1

        # データベースに保存
        db.session.commit()

        if completed_count > 0:
            flash(f'{completed_count}個のタスクを完了にしました！', 'success')
        else:
            flash('選択されたタスクは既に完了しています', 'info')

    except Exception as e:
        db.session.rollback()
        flash('タスクの更新に失敗しました', 'danger')
        print(f"Bulk complete error: {e}")  # デバッグ用

---

## ポイント解説

**シンプル一括操作の重要な概念**

1. **チェックボックスでの複数選択**: HTMLの基本的な機能を活用
2. **JavaScript での UI制御**: ユーザビリティ向上のための基本スクリプト
3. **一括データベース更新**: 効率的なデータ操作の基礎
4. **権限チェック**: セキュリティの基本概念

往々にして、実際の業務システムでも「一括承認」「一括却下」のような機能は必須ですな。今回学んだ仕組みは、どんなWebアプリでも応用できる基礎的なパターンです。

---

## 今日の成果確認

このステップで学んだ機能の動作確認：

| 確認項目 | 操作手順 | 期待する動作 |
|---------|----------|-------------|
| **タスク選択** | タスク一覧でチェックボックス選択 | 未完了タスクにチェックボックスが表示 |
| **全選択機能** | 全選択チェックボックス | 全タスクが一括選択・解除される |
| **一括完了** | 選択後に一括完了ボタン | 確認ダイアログ→完了状態に変更 |
| **権限制御** | 他人のタスクを含む選択 | 権限のあるタスクのみ処理される |
| **結果表示** | 処理完了後 | フラッシュメッセージで処理件数表示 |

---

## まとめ

- **チェックボックス選択**: HTMLの基本フォーム要素を活用した複数選択
- **JavaScript制御**: ユーザビリティ向上のための動的制御
- **一括データベース操作**: 効率的なデータ更新の実装
- **権限制御**: 自分のタスクのみ操作可能な安全性確保

明日はステータス管理機能で、より詳細なタスクの状態管理を学びます！
        elif form.operation.data == 'update_project':
            success_count = bulk_update_project(tasks, form.new_project.data)
        elif form.operation.data == 'delete':
            success_count = bulk_delete_tasks(tasks)

        db.session.commit()
        flash(f'{success_count}件のタスクを正常に処理しました', 'success')

    except Exception as e:
        db.session.rollback()
        flash(f'一括操作中にエラーが発生しました: {str(e)}', 'danger')

    return redirect(url_for('task.list'))

def bulk_update_status(tasks, new_status):
    """ステータス一括更新"""
    count = 0
    for task in tasks:
        task.status = new_status
        count += 1
    return count

def bulk_update_assignee(tasks, new_assignee_id):
    """担当者一括更新"""
    count = 0
    assignee_id = new_assignee_id if new_assignee_id != 0 else None

    for task in tasks:
        task.assignee_id = assignee_id
        count += 1
    return count

def bulk_update_project(tasks, new_project_id):
    """プロジェクト一括移動"""
    count = 0
    project_id = new_project_id if new_project_id != 0 else None

    for task in tasks:
        task.project_id = project_id
        count += 1
    return count

def bulk_delete_tasks(tasks):
    """タスク一括削除"""
    count = 0
    for task in tasks:
        db.session.delete(task)
        count += 1
    return count

def get_operation_description(form):
    """操作内容の説明文を生成"""
    operation = form.operation.data

    if operation == 'update_status':
        return f'ステータスを「{form.new_status.data}」に変更'
    elif operation == 'update_assignee':
        if form.new_assignee.data == 0:
            return '担当者を「未指定」に変更'
        else:
            user = User.query.get(form.new_assignee.data)
            return f'担当者を「{user.username}」に変更'
    elif operation == 'update_project':
        if form.new_project.data == 0:
            return 'プロジェクトを「未分類」に移動'
        else:
            project = Project.query.get(form.new_project.data)
            return f'プロジェクトを「{project.name}」に移動'
    elif operation == 'delete':
        return 'タスクを削除'

    return '不明な操作'
```

---

### ステップ 4: タスク一覧での一括操作 UI

タスク一覧に一括操作機能を追加します。

```html
<!-- app/templates/task/list.html に一括操作セクションを追加 -->

<!-- 一括操作フォーム -->
<div class="card mb-4">
  <div class="card-header">
    <h6 class="mb-0">
      <i class="fas fa-tasks"></i> 一括操作
      <span id="selected-count" class="badge bg-secondary ms-2">0件選択中</span>
    </h6>
  </div>
  <div class="card-body">
    <form
      method="POST"
      action="{{ url_for('task.bulk_confirm') }}"
      id="bulk-form"
    >
      {{ bulk_form.hidden_tag() }}

      <div class="row g-3">
        <div class="col-md-3">
          {{ bulk_form.operation.label(class="form-label") }} {{
          bulk_form.operation(class="form-select", id="operation") }}
        </div>

        <div class="col-md-3" id="status-field" style="display: none;">
          {{ bulk_form.new_status.label(class="form-label") }} {{
          bulk_form.new_status(class="form-select") }}
        </div>

        <div class="col-md-3" id="assignee-field" style="display: none;">
          {{ bulk_form.new_assignee.label(class="form-label") }} {{
          bulk_form.new_assignee(class="form-select") }}
        </div>

        <div class="col-md-3" id="project-field" style="display: none;">
          {{ bulk_form.new_project.label(class="form-label") }} {{
          bulk_form.new_project(class="form-select") }}
        </div>

        <div class="col-md-3 d-flex align-items-end">
          {{ bulk_form.submit(class="btn btn-warning", id="execute-button",
          disabled="disabled") }}
        </div>
      </div>

      {{ bulk_form.selected_tasks(id="selected_tasks") }}
    </form>
  </div>
</div>

<!-- タスクテーブル（チェックボックス付き） -->
<div class="table-responsive">
  <table class="table table-hover">
    <thead class="table-dark">
      <tr>
        <th width="40px">
          <input type="checkbox" id="select-all" class="form-check-input" />
        </th>
        <th>タイトル</th>
        <th>プロジェクト</th>
        <th>担当者</th>
        <th>期限</th>
        <th>ステータス</th>
        <th>操作</th>
      </tr>
    </thead>
    <tbody>
      {% for task in tasks %}
      <tr>
        <td>
          <input
            type="checkbox"
            class="form-check-input task-checkbox"
            value="{{ task.id }}"
          />
        </td>
        <td>
          <a
            href="{{ url_for('task.detail', id=task.id) }}"
            class="text-decoration-none"
          >
            {{ task.title }}
          </a>
        </td>
        <td>
          {% if task.project %}
          <span class="badge bg-info">{{ task.project.name }}</span>
          {% else %}
          <span class="text-muted">未分類</span>
          {% endif %}
        </td>
        <td>
          {% if task.assignee %}
          <span class="badge bg-success">
            <i class="fas fa-user"></i> {{ task.assignee.username }}
          </span>
          {% else %}
          <span class="badge bg-secondary">未割り当て</span>
          {% endif %}
        </td>
        <td>
          {% if task.due_date %} {{ task.due_date.strftime('%Y-%m-%d') }} {% if
          task.is_overdue %}
          <span class="badge bg-danger ms-1">期限切れ</span>
          {% endif %} {% else %}
          <span class="text-muted">期限なし</span>
          {% endif %}
        </td>
        <td>
          <span class="badge bg-primary">{{ task.status }}</span>
        </td>
        <td>
          <a
            href="{{ url_for('task.edit', id=task.id) }}"
            class="btn btn-sm btn-outline-primary"
            >編集</a
          >
        </td>
      </tr>
      {% endfor %}
    </tbody>
  </table>
</div>
```

---

### ステップ 5: 確認画面テンプレート

```html
<!-- app/templates/task/bulk_confirm.html -->
{% extends "base.html" %} {% block content %}
<div class="container mt-4">
  <div class="row justify-content-center">
    <div class="col-md-8">
      <div class="card">
        <div class="card-header bg-warning text-dark">
          <h4 class="mb-0">
            <i class="fas fa-exclamation-triangle"></i> 一括操作の確認
          </h4>
        </div>
        <div class="card-body">
          <div class="alert alert-warning">
            <strong>以下の操作を実行します：</strong><br />
            {{ operation_text }}
          </div>

          <h5>対象タスク（{{ tasks|length }}件）</h5>
          <div class="table-responsive">
            <table class="table table-sm">
              <thead>
                <tr>
                  <th>タイトル</th>
                  <th>現在のステータス</th>
                  <th>現在の担当者</th>
                  <th>現在のプロジェクト</th>
                </tr>
              </thead>
              <tbody>
                {% for task in tasks %}
                <tr>
                  <td>{{ task.title }}</td>
                  <td>
                    <span class="badge bg-primary">{{ task.status }}</span>
                  </td>
                  <td>
                    {% if task.assignee %} {{ task.assignee.username }} {% else
                    %}
                    <span class="text-muted">未指定</span>
                    {% endif %}
                  </td>
                  <td>
                    {% if task.project %} {{ task.project.name }} {% else %}
                    <span class="text-muted">未分類</span>
                    {% endif %}
                  </td>
                </tr>
                {% endfor %}
              </tbody>
            </table>
          </div>

          <div class="d-flex gap-2 mt-4">
            <form
              method="POST"
              action="{{ url_for('task.bulk_execute') }}"
              class="d-inline"
            >
              {{ form.hidden_tag() }}
              <button type="submit" class="btn btn-danger">
                <i class="fas fa-check"></i> 実行する
              </button>
            </form>
            <a
              href="{{ url_for('task.list') }}"
              class="btn btn-outline-secondary"
            >
              <i class="fas fa-times"></i> キャンセル
            </a>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

---

### ステップ 6: タスクルートの更新

タスク一覧に一括操作フォームを渡します。

```python
# app/routes/task.py を更新
from app.forms.task import BulkOperationForm

@task_bp.route('/list')
@login_required
def list():
    # 既存のコード...

    # 一括操作フォーム
    bulk_form = BulkOperationForm()

    return render_template('task/list.html',
                         tasks=tasks,
                         current_filter=assignee_filter,
                         urgency_filter=urgency_filter,
                         search_query=search_query,
                         bulk_form=bulk_form)  # 追加
```

---

## ポイント解説

<div class="concept-box">

**🎯 一括操作システムの設計**

1. **安全性**: 確認画面での操作内容検証
2. **権限制御**: 自分のタスクのみ操作可能
3. **ユーザビリティ**: JavaScript での動的 UI 制御
4. **エラーハンドリング**: ロールバック機能付きトランザクション

</div>

---

<div class="checkpoint">

**✅ 動作確認のチェックポイント**

1. 複数タスクの選択ができるか
2. 操作種別に応じてフォームが動的変化するか
3. 確認画面で操作内容が正確に表示されるか
4. 一括操作が正常に実行されるか

</div>

---

## 今日の成果

```bash
# サーバー起動
task run
```

**確認すること:**

1. http://localhost:5000/task/list で一括操作フォームが表示される
2. 複数タスクを選択して操作種別を選べる
3. 確認画面で操作内容が確認できる
4. 一括操作が正常に実行される

---

## まとめ

- **効率性**: 複数タスクの一括処理で作業効率向上
- **安全性**: 確認画面とトランザクションで安全な操作
- **ユーザビリティ**: JavaScript での直感的 UI 制御
- **拡張性**: 新しい一括操作の追加が容易な設計

**明日**: Week 3 に突入！ステータス管理機能でタスクの詳細な状態管理を実現！

---

**🎯 一括操作機能完成！大量のタスクを効率的に管理できるようになりました！**
