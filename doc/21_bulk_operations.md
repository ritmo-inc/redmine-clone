````markdown
# Day 21: 🎯 「まとめて処理！」一括操作機能

---

## 今日のゴール

複数のタスクを選択してまとめて操作できる一括処理機能を完成させ、「効率的で気持ちいい」タスク管理を実現する

---

## なぜこれを学ぶのか？

タスクが増えてくると、「10 個のタスクを全部完了にしたい」「特定のプロジェクトのタスクをまとめて担当者変更したい」といったニーズが生まれます。一括操作機能があることで、作業効率が劇的に向上し、ストレスのない管理が可能になります。

**例え話**: 写真アプリで複数の写真を選択してまとめて削除するように、タスクも複数選択してまとめて処理できると、時間短縮と操作性向上の両方が実現できます。

---

## 実装内容

### 1. 一括選択機能付きタスク一覧

```html
<!-- app/templates/task/bulk_list.html -->
{% extends "base.html" %}
{% block title %}📋 タスク一括管理{% endblock %}

{% block content %}
<div class="container py-4">
  <div class="d-flex justify-content-between align-items-center mb-4">
    <h1>📋 タスク一括管理</h1>
    <div class="btn-group">
      <button type="button" class="btn btn-outline-primary" onclick="selectAll()">
        ☑️ 全選択
      </button>
      <button type="button" class="btn btn-outline-secondary" onclick="clearSelection()">
        ☐ 選択解除
      </button>
    </div>
  </div>

  <!-- フィルター -->
  <div class="card mb-4">
    <div class="card-body">
      <form method="GET" class="row g-3">
        <div class="col-md-4">
          <select class="form-select" name="project_id">
            <option value="">すべてのプロジェクト</option>
            {% for project in user_projects %}
            <option value="{{ project.id }}"
                    {% if request.args.get('project_id', type=int) == project.id %}selected{% endif %}>
              {{ project.name }}
            </option>
            {% endfor %}
          </select>
        </div>
        <div class="col-md-4">
          <select class="form-select" name="status">
            <option value="">すべてのステータス</option>
            <option value="pending"
                    {% if request.args.get('status') == 'pending' %}selected{% endif %}>
              未着手
            </option>
            <option value="in_progress"
                    {% if request.args.get('status') == 'in_progress' %}selected{% endif %}>
              進行中
            </option>
            <option value="completed"
                    {% if request.args.get('status') == 'completed' %}selected{% endif %}>
              完了
            </option>
          </select>
        </div>
        <div class="col-md-4">
          <button type="submit" class="btn btn-primary">🔍 フィルター適用</button>
        </div>
      </form>
    </div>
  </div>

  <!-- 一括操作パネル -->
  <div id="bulkActionPanel" class="card mb-4" style="display: none;">
    <div class="card-header bg-primary text-white">
      <h6 class="mb-0">
        <span id="selectedCount">0</span>件のタスクが選択されています
      </h6>
    </div>
    <div class="card-body">
      <div class="row g-2">
        <div class="col-md-3">
          <button type="button" class="btn btn-success w-100" onclick="bulkChangeStatus('completed')">
            ✅ 完了にする
          </button>
        </div>
        <div class="col-md-3">
          <button type="button" class="btn btn-warning w-100" onclick="bulkChangeStatus('in_progress')">
            🔄 進行中にする
          </button>
        </div>
        <div class="col-md-3">
          <div class="dropdown w-100">
            <button class="btn btn-info dropdown-toggle w-100" type="button" data-bs-toggle="dropdown">
              👤 担当者変更
            </button>
            <ul class="dropdown-menu w-100">
              {% for user in team_members %}
              <li>
                <a class="dropdown-item" href="#" onclick="bulkChangeAssignee({{ user.id }}, '{{ user.name }}')">
                  {{ user.name }}
                </a>
              </li>
              {% endfor %}
            </ul>
          </div>
        </div>
        <div class="col-md-3">
          <button type="button" class="btn btn-danger w-100" onclick="bulkDelete()">
            🗑️ 削除
          </button>
        </div>
      </div>
    </div>
  </div>

  <!-- タスク一覧テーブル -->
  <div class="card">
    <div class="card-body">
      {% if tasks %}
      <div class="table-responsive">
        <table class="table table-hover">
          <thead class="table-light">
            <tr>
              <th style="width: 50px;">
                <input type="checkbox" id="selectAllCheckbox" onchange="toggleSelectAll()">
              </th>
              <th>タスク名</th>
              <th>プロジェクト</th>
              <th>ステータス</th>
              <th>優先度</th>
              <th>担当者</th>
              <th>期限</th>
              <th>作成日</th>
            </tr>
          </thead>
          <tbody>
            {% for task in tasks %}
            <tr class="task-row" data-task-id="{{ task.id }}">
              <td>
                <input type="checkbox" class="task-checkbox" value="{{ task.id }}" onchange="updateSelection()">
              </td>
              <td>
                <a href="{{ url_for('task.detail', task_id=task.id) }}" class="text-decoration-none fw-bold">
                  {{ task.title }}
                </a>
                {% if task.description %}
                <br><small class="text-muted">{{ task.description[:50] }}...</small>
                {% endif %}
              </td>
              <td>
                <span class="badge bg-secondary">{{ task.project.name }}</span>
              </td>
              <td>
                <span class="badge bg-{{ task.status.badge_color }}">
                  {{ task.status.label }}
                </span>
              </td>
              <td>
                <span class="badge bg-{{ task.priority.badge_color }}">
                  {{ task.priority.label }}
                </span>
              </td>
              <td>
                {% if task.assignee %}
                <div class="d-flex align-items-center">
                  <div class="bg-info text-white rounded-circle d-flex align-items-center justify-content-center me-2"
                       style="width: 24px; height: 24px; font-size: 12px;">
                    {{ task.assignee.name[0].upper() }}
                  </div>
                  {{ task.assignee.name }}
                </div>
                {% else %}
                <span class="text-muted">未割当</span>
                {% endif %}
              </td>
              <td>
                {% if task.due_at %}
                <span class="{% if task.is_overdue %}text-danger{% elif task.is_due_soon %}text-warning{% endif %}">
                  {{ task.due_at.strftime('%m/%d') }}
                </span>
                {% else %}
                <span class="text-muted">-</span>
                {% endif %}
              </td>
              <td>
                <small class="text-muted">{{ task.created_at.strftime('%m/%d') }}</small>
              </td>
            </tr>
            {% endfor %}
          </tbody>
        </table>
      </div>

      <!-- ページネーション -->
      {% if pagination.pages > 1 %}
      <nav class="mt-4">
        <ul class="pagination justify-content-center">
          {% if pagination.has_prev %}
          <li class="page-item">
            <a class="page-link" href="{{ url_for('task.bulk_list', page=pagination.prev_num, **request.args) }}">
              前へ
            </a>
          </li>
          {% endif %}

          {% for page_num in pagination.iter_pages() %}
            {% if page_num %}
              {% if page_num != pagination.page %}
              <li class="page-item">
                <a class="page-link" href="{{ url_for('task.bulk_list', page=page_num, **request.args) }}">
                  {{ page_num }}
                </a>
              </li>
              {% else %}
              <li class="page-item active">
                <span class="page-link">{{ page_num }}</span>
              </li>
              {% endif %}
            {% else %}
            <li class="page-item disabled">
              <span class="page-link">…</span>
            </li>
            {% endif %}
          {% endfor %}

          {% if pagination.has_next %}
          <li class="page-item">
            <a class="page-link" href="{{ url_for('task.bulk_list', page=pagination.next_num, **request.args) }}">
              次へ
            </a>
          </li>
          {% endif %}
        </ul>
      </nav>
      {% endif %}

      {% else %}
      <div class="text-center py-5">
        <div class="text-muted mb-3">
          <i class="fas fa-tasks fa-3x"></i>
        </div>
        <h5 class="text-muted">条件に一致するタスクがありません</h5>
        <a href="{{ url_for('task.create') }}" class="btn btn-primary">
          ➕ 新しいタスクを作成
        </a>
      </div>
      {% endif %}
    </div>
  </div>
</div>

<!-- 確認モーダル -->
<div class="modal fade" id="confirmModal" tabindex="-1">
  <div class="modal-dialog">
    <div class="modal-content">
      <div class="modal-header">
        <h5 class="modal-title">操作の確認</h5>
        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
      </div>
      <div class="modal-body">
        <p id="confirmMessage"></p>
      </div>
      <div class="modal-footer">
        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">キャンセル</button>
        <button type="button" class="btn btn-primary" id="confirmButton">実行</button>
      </div>
    </div>
  </div>
</div>

<script>
let selectedTasks = new Set();

// 選択状態の更新
function updateSelection() {
  selectedTasks.clear();

  document.querySelectorAll('.task-checkbox:checked').forEach(checkbox => {
    selectedTasks.add(parseInt(checkbox.value));
  });

  updateUI();
}

// UI状態の更新
function updateUI() {
  const count = selectedTasks.size;
  const panel = document.getElementById('bulkActionPanel');
  const countElement = document.getElementById('selectedCount');

  if (count > 0) {
    panel.style.display = 'block';
    countElement.textContent = count;
  } else {
    panel.style.display = 'none';
  }

  // 全選択チェックボックスの状態更新
  const allCheckboxes = document.querySelectorAll('.task-checkbox');
  const checkedCheckboxes = document.querySelectorAll('.task-checkbox:checked');
  const selectAllCheckbox = document.getElementById('selectAllCheckbox');

  if (checkedCheckboxes.length === 0) {
    selectAllCheckbox.indeterminate = false;
    selectAllCheckbox.checked = false;
  } else if (checkedCheckboxes.length === allCheckboxes.length) {
    selectAllCheckbox.indeterminate = false;
    selectAllCheckbox.checked = true;
  } else {
    selectAllCheckbox.indeterminate = true;
  }
}

// 全選択/全解除
function toggleSelectAll() {
  const selectAllCheckbox = document.getElementById('selectAllCheckbox');
  const taskCheckboxes = document.querySelectorAll('.task-checkbox');

  taskCheckboxes.forEach(checkbox => {
    checkbox.checked = selectAllCheckbox.checked;
  });

  updateSelection();
}

function selectAll() {
  document.querySelectorAll('.task-checkbox').forEach(checkbox => {
    checkbox.checked = true;
  });
  updateSelection();
}

function clearSelection() {
  document.querySelectorAll('.task-checkbox').forEach(checkbox => {
    checkbox.checked = false;
  });
  updateSelection();
}

// 一括ステータス変更
function bulkChangeStatus(newStatus) {
  if (selectedTasks.size === 0) return;

  const statusLabels = {
    'completed': '完了',
    'in_progress': '進行中',
    'pending': '未着手'
  };

  showConfirmModal(
    `選択した${selectedTasks.size}件のタスクを「${statusLabels[newStatus]}」に変更しますか？`,
    () => executeBulkAction('change_status', { new_status: newStatus })
  );
}

// 一括担当者変更
function bulkChangeAssignee(userId, userName) {
  if (selectedTasks.size === 0) return;

  showConfirmModal(
    `選択した${selectedTasks.size}件のタスクの担当者を「${userName}」に変更しますか？`,
    () => executeBulkAction('change_assignee', { assignee_id: userId })
  );
}

// 一括削除
function bulkDelete() {
  if (selectedTasks.size === 0) return;

  showConfirmModal(
    `選択した${selectedTasks.size}件のタスクを削除しますか？この操作は取り消せません。`,
    () => executeBulkAction('delete', {}),
    'danger'
  );
}

// 確認モーダル表示
function showConfirmModal(message, onConfirm, type = 'primary') {
  document.getElementById('confirmMessage').textContent = message;
  const confirmButton = document.getElementById('confirmButton');

  confirmButton.className = `btn btn-${type}`;
  confirmButton.onclick = () => {
    onConfirm();
    bootstrap.Modal.getInstance(document.getElementById('confirmModal')).hide();
  };

  new bootstrap.Modal(document.getElementById('confirmModal')).show();
}

// 一括操作の実行
function executeBulkAction(action, params) {
  const data = {
    action: action,
    task_ids: Array.from(selectedTasks),
    ...params
  };

  fetch('{{ url_for("task.bulk_action") }}', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': '{{ csrf_token() }}'
    },
    body: JSON.stringify(data)
  })
  .then(response => response.json())
  .then(result => {
    if (result.success) {
      // 成功時はページをリロード
      location.reload();
    } else {
      alert('操作に失敗しました: ' + result.message);
    }
  })
  .catch(error => {
    console.error('Error:', error);
    alert('操作中にエラーが発生しました');
  });
}

// 初期化
document.addEventListener('DOMContentLoaded', function() {
  updateSelection();
});
</script>
{% endblock %}
```
````

### 2. 一括操作ルートの実装

```python
# app/routes/task.py に追加

@task_bp.route("/bulk")
@login_required
def bulk_list():
    """
    一括操作用のタスク一覧
    """
    page = request.args.get('page', 1, type=int)
    per_page = 50  # 一括操作では多めに表示

    # フィルター条件
    project_id = request.args.get('project_id', type=int)
    status = request.args.get('status', '')

    # ベースクエリ（自分が関わるタスクのみ）
    query = Task.query.filter(
        or_(
            Task.assignee_id == current_user.id,
            Task.created_by == current_user.id
        )
    )

    # フィルター適用
    if project_id:
        query = query.filter(Task.project_id == project_id)

    if status:
        query = query.filter(Task.status == TaskStatus(status))

    # ソート（更新日降順）
    query = query.order_by(Task.updated_at.desc())

    # ページネーション
    pagination = query.paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )
    tasks = pagination.items

    # フォーム用データ
    user_projects = get_user_projects()
    team_members = get_team_members()

    return render_template(
        'task/bulk_list.html',
        tasks=tasks,
        pagination=pagination,
        user_projects=user_projects,
        team_members=team_members
    )


@task_bp.route("/bulk-action", methods=["POST"])
@login_required
def bulk_action():
    """
    一括操作の実行
    """
    try:
        data = request.get_json()
        action = data.get('action')
        task_ids = data.get('task_ids', [])

        if not action or not task_ids:
            return jsonify({'success': False, 'message': '無効なパラメータです'})

        # タスクの取得と権限確認
        tasks = Task.query.filter(
            and_(
                Task.id.in_(task_ids),
                or_(
                    Task.assignee_id == current_user.id,
                    Task.created_by == current_user.id
                )
            )
        ).all()

        if len(tasks) != len(task_ids):
            return jsonify({'success': False, 'message': '一部のタスクにアクセス権限がありません'})

        # アクション実行
        success_count = 0

        if action == 'change_status':
            new_status = data.get('new_status')
            success_count = bulk_change_status(tasks, new_status)

        elif action == 'change_assignee':
            assignee_id = data.get('assignee_id')
            success_count = bulk_change_assignee(tasks, assignee_id)

        elif action == 'delete':
            success_count = bulk_delete_tasks(tasks)

        else:
            return jsonify({'success': False, 'message': '無効なアクションです'})

        db.session.commit()

        return jsonify({
            'success': True,
            'message': f'{success_count}件のタスクを処理しました'
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': '処理中にエラーが発生しました'})


def bulk_change_status(tasks, new_status):
    """
    一括ステータス変更
    """
    if not new_status or new_status not in [s.value for s in TaskStatus]:
        raise ValueError('無効なステータスです')

    target_status = TaskStatus(new_status)
    success_count = 0

    for task in tasks:
        if task.can_edit(current_user) and task.can_change_status(target_status, current_user):
            old_status = task.status
            task.update_status(target_status, current_user)
            success_count += 1

            # 完了時の特別処理
            if target_status == TaskStatus.COMPLETED:
                task.completed_at = datetime.utcnow()

    return success_count


def bulk_change_assignee(tasks, assignee_id):
    """
    一括担当者変更
    """
    # 担当者の存在確認
    assignee = None
    if assignee_id:
        assignee = User.query.get(assignee_id)
        if not assignee:
            raise ValueError('指定された担当者が見つかりません')

    success_count = 0

    for task in tasks:
        if task.can_edit(current_user):
            # プロジェクトメンバーかチェック
            if assignee and not task.project.can_assign_user(assignee):
                continue

            task.assignee_id = assignee_id
            task.updated_at = datetime.utcnow()
            success_count += 1

    return success_count


def bulk_delete_tasks(tasks):
    """
    一括削除
    """
    success_count = 0

    for task in tasks:
        if task.can_delete(current_user):
            db.session.delete(task)
            success_count += 1

    return success_count


def get_team_members():
    """
    チームメンバー一覧を取得（一括操作用）
    """
    # 自分が参加しているプロジェクトのメンバー
    user_projects = get_user_projects()
    member_ids = set()
    members = []

    for project in user_projects:
        for member in project.members:
            if member.id not in member_ids:
                members.append(member)
                member_ids.add(member.id)

        # プロジェクト作成者も追加
        if project.created_by and project.created_by not in member_ids:
            creator = User.query.get(project.created_by)
            if creator:
                members.append(creator)
                member_ids.add(creator.id)

    return sorted(members, key=lambda u: u.name)
```

### 3. 一括操作専用スタイル

```css
/* app/static/css/bulk-operations.css */

/* 選択された行のスタイル */
.task-row:has(.task-checkbox:checked) {
  background-color: #e3f2fd !important;
  border-left: 4px solid #2196f3;
}

/* 一括操作パネルのアニメーション */
#bulkActionPanel {
  transition: all 0.3s ease;
  transform: translateY(-10px);
  opacity: 0;
}

#bulkActionPanel[style*="block"] {
  transform: translateY(0);
  opacity: 1;
}

/* チェックボックスのスタイル向上 */
.task-checkbox,
#selectAllCheckbox {
  transform: scale(1.2);
  margin: 0;
  cursor: pointer;
}

/* ホバー効果 */
.task-row:hover {
  background-color: #f8f9fa;
}

/* 選択カウンターのスタイル */
#selectedCount {
  font-weight: bold;
  font-size: 1.1em;
}

/* 一括操作ボタンの統一スタイル */
#bulkActionPanel .btn {
  transition: all 0.2s ease;
}

#bulkActionPanel .btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
}

/* レスポンシブ対応 */
@media (max-width: 768px) {
  #bulkActionPanel .col-md-3 {
    margin-bottom: 0.5rem;
  }

  .table-responsive {
    font-size: 0.9em;
  }
}
```

---

## ポイント解説

### 1. 直感的な選択インターフェース

**視覚的フィードバック**: 選択されたタスクの行が青くハイライトされ、選択状態が一目で分かります。

**全選択機能**: ヘッダーのチェックボックスで全選択/全解除が可能で、中間状態も表示されます。

### 2. 安全な一括操作

**権限チェック**: 各タスクで編集権限を確認し、権限のないタスクは処理対象から除外されます。

**確認ダイアログ**: 危険な操作（削除など）には必ず確認ダイアログを表示し、誤操作を防止します。

### 3. パフォーマンス最適化

**非同期処理**: JavaScript の Fetch API で非同期通信を行い、ページリロードなしで操作が可能。

**エラーハンドリング**: 処理失敗時の適切なエラーメッセージ表示と、ロールバック機能。

---

## 動作確認

### 1. 選択機能の確認

1. 個別チェックボックスで複数タスクを選択
2. 全選択ボタンで全タスクが選択されることを確認
3. 選択解除ボタンで全選択が解除されることを確認

### 2. 一括操作の確認

1. 複数タスクを選択してステータス一括変更
2. 担当者の一括変更機能をテスト
3. 確認ダイアログが正しく表示されることを確認

---

## 今日の成果

🎉 **効率的な一括操作機能が完成！**

**完成した機能**:

- 直感的な複数選択インターフェース
- ステータス・担当者・削除の一括操作
- 安全性を考慮した確認ダイアログ
- レスポンシブ対応の操作パネル

**実用性**: ★★★★☆ - 大量のタスクを効率的に管理可能

**Week 3 完了**: 見た目と機能が大幅に充実し、実用的なタスク管理システムに成長しました！

---

## まとめ

- 複数タスクの同時処理で作業効率が大幅向上
- 安全性を考慮した権限チェックとエラーハンドリング
- 直感的な UI で誰でも簡単に操作可能
- 大規模プロジェクトでも快適に使用できる設計

**効率性の革命**: 一括操作により、これまで時間のかかっていた管理作業が数秒で完了します！

**Week 4 への準備**: いよいよ最終週！機能の仕上げと世界デビューに向けた準備を始めましょう！

```

```
