# Day 14: 🎯 一括操作機能

---

marp: true
theme: default
class:

- lead
- invert

style: |
.concept-box {
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
color: white;
padding: 20px;
border-radius: 10px;
margin: 20px 0;
}
.example-box {
background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
color: white;
padding: 15px;
border-radius: 8px;
margin: 15px 0;
}
.checkpoint {
background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
color: white;
padding: 15px;
border-radius: 8px;
margin: 15px 0;
}

---

## 今日のゴール

**複数のタスクを一度に操作して、大量のタスク管理を効率化できるようにする**

---

## なぜこれを学ぶのか？

<div class="concept-box">

**🎯 効率性の追求**

プロジェクトが大きくなると**一括操作**が必須機能に！

- 複数タスクのステータス一括変更
- 担当者の一括割り当て
- 不要タスクの一括削除
- プロジェクト移動の一括処理

</div>

---

## 実装内容

### ステップ 1: 一括操作フォームの作成

複数タスクを選択して一括操作するフォームを作成します。

```python
# app/forms/bulk_operation.py
from flask_wtf import FlaskForm
from wtforms import SelectField, SelectMultipleField, SubmitField, HiddenField
from wtforms.validators import DataRequired
from app.models.user import User
from app.models.project import Project

class BulkOperationForm(FlaskForm):
    # 選択されたタスクのID（隠しフィールド）
    selected_tasks = HiddenField('選択タスク')

    # 操作の種類
    operation = SelectField('操作',
                          choices=[
                              ('', '操作を選択'),
                              ('update_status', 'ステータス変更'),
                              ('update_assignee', '担当者変更'),
                              ('update_project', 'プロジェクト移動'),
                              ('delete', 'タスク削除')
                          ],
                          validators=[DataRequired()])

    # ステータス変更用
    new_status = SelectField('新しいステータス',
                           choices=[
                               ('未着手', '未着手'),
                               ('進行中', '進行中'),
                               ('完了', '完了'),
                               ('保留', '保留')
                           ])

    # 担当者変更用
    new_assignee = SelectField('新しい担当者', coerce=int)

    # プロジェクト移動用
    new_project = SelectField('移動先プロジェクト', coerce=int)

    submit = SubmitField('一括実行')

    def __init__(self, *args, **kwargs):
        super(BulkOperationForm, self).__init__(*args, **kwargs)

        # 担当者選択肢
        users = User.query.all()
        self.new_assignee.choices = [(0, '担当者未指定')] + [(u.id, u.username) for u in users]

        # プロジェクト選択肢
        projects = Project.query.all()
        self.new_project.choices = [(0, '未分類')] + [(p.id, p.name) for p in projects]
```

---

<div class="concept-box">

**🔄 一括操作の設計思想**

**効率的な操作設計**:

- チェックボックスでの複数選択
- 操作種別に応じた動的フォーム表示
- 確認画面での安全性確保
- 実行結果の詳細フィードバック

</div>

---

### ステップ 2: JavaScript での動的フォーム制御

操作種別に応じてフォーム項目を動的に表示します。

```javascript
// app/static/js/bulk_operations.js
document.addEventListener("DOMContentLoaded", function () {
  const operationSelect = document.getElementById("operation");
  const statusField = document.getElementById("status-field");
  const assigneeField = document.getElementById("assignee-field");
  const projectField = document.getElementById("project-field");
  const selectedTasksInput = document.getElementById("selected_tasks");
  const executeButton = document.getElementById("execute-button");
  const selectAllCheckbox = document.getElementById("select-all");
  const taskCheckboxes = document.querySelectorAll(".task-checkbox");

  // 操作種別変更時の表示切り替え
  operationSelect.addEventListener("change", function () {
    hideAllFields();

    switch (this.value) {
      case "update_status":
        statusField.style.display = "block";
        break;
      case "update_assignee":
        assigneeField.style.display = "block";
        break;
      case "update_project":
        projectField.style.display = "block";
        break;
      case "delete":
        // 削除の場合は追加フィールドなし
        break;
    }

    updateExecuteButton();
  });

  function hideAllFields() {
    statusField.style.display = "none";
    assigneeField.style.display = "none";
    projectField.style.display = "none";
  }

  // 全選択チェックボックス
  selectAllCheckbox.addEventListener("change", function () {
    taskCheckboxes.forEach((checkbox) => {
      checkbox.checked = this.checked;
    });
    updateSelectedTasks();
  });

  // 個別チェックボックス
  taskCheckboxes.forEach((checkbox) => {
    checkbox.addEventListener("change", function () {
      updateSelectedTasks();
      updateSelectAllState();
    });
  });

  function updateSelectedTasks() {
    const selectedIds = Array.from(taskCheckboxes)
      .filter((cb) => cb.checked)
      .map((cb) => cb.value);

    selectedTasksInput.value = selectedIds.join(",");
    updateExecuteButton();
  }

  function updateSelectAllState() {
    const checkedCount = Array.from(taskCheckboxes).filter(
      (cb) => cb.checked
    ).length;
    selectAllCheckbox.checked = checkedCount === taskCheckboxes.length;
    selectAllCheckbox.indeterminate =
      checkedCount > 0 && checkedCount < taskCheckboxes.length;
  }

  function updateExecuteButton() {
    const hasSelection = selectedTasksInput.value.length > 0;
    const hasOperation = operationSelect.value.length > 0;
    executeButton.disabled = !(hasSelection && hasOperation);

    // 選択数を表示
    const selectedCount = selectedTasksInput.value
      ? selectedTasksInput.value.split(",").length
      : 0;
    const countDisplay = document.getElementById("selected-count");
    if (countDisplay) {
      countDisplay.textContent = `${selectedCount}件選択中`;
    }
  }
});
```

---

<div class="example-box">

**🏇 磯貝さんなら理解しやすい例え**

一括操作は**複数の馬の管理**と同じですな！

- 「厩舎移動」= プロジェクト移動
- 「調教師変更」= 担当者変更
- 「出走状況更新」= ステータス変更

複数頭を一度に管理する時の効率性と正確性が重要です！

</div>

---

### ステップ 3: 一括操作ルートの実装

```python
# app/routes/bulk_operation.py
from flask import Blueprint, render_template, flash, redirect, url_for, request
from flask_login import login_required, current_user
from app import db
from app.models.task import Task
from app.forms.bulk_operation import BulkOperationForm

bulk_operation_bp = Blueprint('bulk_operation', __name__, url_prefix='/bulk')

@bulk_operation_bp.route('/confirm', methods=['POST'])
@login_required
def confirm():
    """一括操作の確認画面"""
    form = BulkOperationForm()

    if not form.validate_on_submit():
        flash('フォームの入力に問題があります', 'danger')
        return redirect(url_for('task.list'))

    # 選択されたタスクIDを取得
    task_ids = [int(id) for id in form.selected_tasks.data.split(',') if id.strip()]

    if not task_ids:
        flash('タスクが選択されていません', 'warning')
        return redirect(url_for('task.list'))

    # 選択されたタスクを取得（権限チェック）
    tasks = Task.query.filter(
        Task.id.in_(task_ids),
        Task.user_id == current_user.id  # 自分のタスクのみ
    ).all()

    if len(tasks) != len(task_ids):
        flash('操作権限のないタスクが含まれています', 'danger')
        return redirect(url_for('task.list'))

    # 操作内容の説明文を生成
    operation_text = get_operation_description(form)

    return render_template('bulk_operation/confirm.html',
                         form=form,
                         tasks=tasks,
                         operation_text=operation_text)

@bulk_operation_bp.route('/execute', methods=['POST'])
@login_required
def execute():
    """一括操作の実行"""
    form = BulkOperationForm()

    if not form.validate_on_submit():
        flash('操作の実行に失敗しました', 'danger')
        return redirect(url_for('task.list'))

    # 選択されたタスクIDを取得
    task_ids = [int(id) for id in form.selected_tasks.data.split(',') if id.strip()]

    # タスクを取得（権限チェック）
    tasks = Task.query.filter(
        Task.id.in_(task_ids),
        Task.user_id == current_user.id
    ).all()

    success_count = 0

    try:
        # 操作種別に応じた処理
        if form.operation.data == 'update_status':
            success_count = bulk_update_status(tasks, form.new_status.data)
        elif form.operation.data == 'update_assignee':
            success_count = bulk_update_assignee(tasks, form.new_assignee.data)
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
      action="{{ url_for('bulk_operation.confirm') }}"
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
<!-- app/templates/bulk_operation/confirm.html -->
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
              action="{{ url_for('bulk_operation.execute') }}"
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
from app.forms.bulk_operation import BulkOperationForm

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
