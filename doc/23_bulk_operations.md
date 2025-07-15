# Day 23: タスク一括操作機能と効率化ツール

## 今日のゴール

複数のタスクを一度に操作できる一括機能（一括ステータス変更、一括削除、一括担当者変更、一括優先度変更）と、タスク管理を効率化するツールを実装

## なぜこれを学ぶのか？

実際の業務では、複数のタスクに対して同じ操作を行うことが頻繁にあります。例えば、プロジェクト完了時に関連タスクを一括で「完了」ステータスに変更したり、チームメンバーの変更時に担当者を一括で変更する必要があります。一括操作機能は、こうした日常業務を効率化する重要な機能です。

## 実装内容

### 1. 一括操作用フォームの作成

タスクの一括操作に必要なフォームクラスを実装：

```python
class BulkTaskForm(FlaskForm):
    """タスク一括操作フォーム"""
    action = SelectField('操作', choices=[
        ('', '操作を選択'),
        ('status', 'ステータス変更'),
        ('assignee', '担当者変更'),
        ('priority', '優先度変更'),
        ('delete', '削除')
    ])

    status = SelectField('新しいステータス', choices=[...])
    assignee_id = SelectField('新しい担当者', choices=[])
    priority = SelectField('新しい優先度', choices=[...])
    delete_reason = TextAreaField('削除理由（任意）')
```

### 2. 一括操作ルートの実装

選択されたタスクに対して一括で操作を実行する機能：

```python
@task_bp.route("/bulk", methods=["POST"])
@login_required
def bulk_action():
    form = BulkTaskForm()

    if form.validate_on_submit():
        task_ids = request.form.getlist('task_ids')
        action = form.action.data

        # タスクの権限チェック
        for task_id in task_ids:
            task = Task.query.get_or_404(task_id)
            if not has_task_access(task, current_user):
                flash('操作権限がありません', 'danger')
                return redirect(url_for('task.list_tasks'))

        # 選択された操作を実行
        if action == 'status':
            # ステータス一括変更
        elif action == 'assignee':
            # 担当者一括変更
        # その他の操作...
```

### 3. UI 改善：動的一括操作パネル

タスクを選択すると表示される一括操作パネル：

```html
<!-- 一括操作パネル -->
<div class="card shadow-sm mb-4" id="bulk-actions-panel" style="display: none;">
  <div class="card-header bg-warning">
    <h6 class="mb-0">
      <i class="fas fa-tools"></i> 一括操作
      <span class="badge bg-primary ms-2" id="selected-count">0</span> 件選択中
    </h6>
  </div>
  <div class="card-body">
    <div class="row g-3">
      <div class="col-md-3">
        <select
          class="form-select"
          name="action"
          id="bulk-action-select"
          required
        >
          <option value="">操作を選択</option>
          <option value="status">ステータス変更</option>
          <option value="assignee">担当者変更</option>
          <option value="priority">優先度変更</option>
          <option value="delete">削除</option>
        </select>
      </div>
      <!-- 動的に表示されるオプション -->
    </div>
  </div>
</div>
```

### 4. JavaScript による動的 UI 制御

選択操作に応じてフォームが動的に変化：

```javascript
// 操作選択時の動的フォーム表示
bulkActionSelect.addEventListener("change", function () {
  const action = this.value;

  // 全てのオプションを非表示
  document.getElementById("status-options").style.display = "none";
  document.getElementById("assignee-options").style.display = "none";
  document.getElementById("priority-options").style.display = "none";

  // 選択された操作に応じてフォームを表示
  if (action === "status") {
    document.getElementById("status-options").style.display = "block";
  } else if (action === "assignee") {
    document.getElementById("assignee-options").style.display = "block";
  }
  // その他の操作...
});
```

## ポイント解説

### 1. 段階的な機能公開（Progressive Disclosure）

一括操作パネルは、タスクが選択されたときのみ表示されます。これは馬術で言えば、馬が準備できてから鞍を装着するように、必要な時に必要な機能だけを提示する UX 設計です。

### 2. 権限チェックの重要性

一括操作では複数のタスクを同時に操作するため、各タスクに対する操作権限を個別にチェックする必要があります。これは料理で言えば、複数の食材を同時に調理する際、それぞれの食材が使用可能かを確認するのと同じです。

### 3. ユーザーフィードバックの充実

操作前の確認ダイアログ、操作後の成功/失敗メッセージ、選択件数の表示など、ユーザーが安心して操作できるフィードバックを提供しています。これはゲームでいうところの「操作感」の向上にあたります。

## 今日の成果

`task run`でサーバーを起動し、以下を確認：

1. **タスク一覧画面**: http://localhost:5000/task/ にアクセス
2. **一括選択**: 複数のタスクのチェックボックスを選択
3. **一括操作パネル**: 選択すると自動的に表示される一括操作パネル
4. **動的フォーム**: 「ステータス変更」を選択すると、ステータス選択フィールドが表示
5. **一括実行**: 実際に一括でステータス変更やその他の操作を実行

複数のタスクを効率的に管理できる実用的な機能が完成しました。

## まとめ

- 一括操作フォームとルートを実装してタスク管理を効率化
- 動的 UI で必要な時に必要な機能だけを表示
- 権限チェックとエラーハンドリングでセキュリティを確保
- JavaScript によるリアルタイムフィードバックで UX 向上

## 更新履歴

- Day 23: 初版作成
