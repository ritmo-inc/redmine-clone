# Day 8: バルク操作機能の実装

## 今日のゴール

タスク管理システムにバルク操作（一括削除）機能を実装し、複数のタスクを効率的に管理できるようにします。

## なぜこれを学ぶのか？

実際の業務では、大量のタスクを効率的に管理する必要があります。一つずつ削除するのは非効率的で、ユーザビリティの観点からも問題です。バルク操作機能は、多くの Web アプリケーションで標準的な機能として実装されており、ユーザーの作業効率を大幅に向上させます。

## 実装内容

### 1. バルク削除ルートの実装

まず、複数のタスクを一括で削除する API エンドポイントを作成します。

**app/routes/task.py** にバルク削除ルートを追加：

```python
@task_bp.route("/bulk-delete", methods=["POST"])
@login_required
def bulk_delete() -> ResponseType:
    """複数のタスクを一括削除"""
    selected_tasks = request.form.getlist("selected_tasks[]")

    if not selected_tasks:
        flash("削除するタスクが選択されていません。", "warning")
        return redirect(url_for("task.list_tasks"))

    try:
        # 削除権限をチェック
        task_ids = [int(task_id) for task_id in selected_tasks]
        tasks_to_delete = Task.query.filter(Task.id.in_(task_ids)).all()

        # 権限チェック
        accessible_tasks = []
        for task in tasks_to_delete:
            if current_user.is_admin:
                accessible_tasks.append(task)
            else:
                # プロジェクトメンバーまたは担当者のみ削除可能
                if (task.project.created_by == current_user.id or
                    current_user in task.project.members or
                    task.user_id == current_user.id):
                    accessible_tasks.append(task)

        # 削除実行
        deleted_count = 0
        for task in accessible_tasks:
            # 関連するタイムログも削除
            TimeLog.query.filter_by(task_id=task.id).delete()
            db.session.delete(task)
            deleted_count += 1

        db.session.commit()

        if deleted_count > 0:
            flash(f"{deleted_count}件のタスクを削除しました。", "success")
        else:
            flash("削除権限のあるタスクがありませんでした。", "warning")

    except ValueError:
        flash("無効なタスクIDが含まれています。", "error")
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"バルク削除エラー: {e}")
        flash("削除に失敗しました。", "error")

    return redirect(url_for("task.list_tasks"))
```

### 2. フロントエンド実装

**app/templates/task/list.html** にバルク削除機能を追加：

```html
<!-- タスク一覧 -->
<form
  id="bulk-delete-form"
  action="{{ url_for('task.bulk_delete') }}"
  method="post"
>
  <input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />
  <div class="card shadow-sm">
    <div class="card-header bg-light">
      <div class="d-flex justify-content-between align-items-center">
        <div class="form-check">
          <input type="checkbox" class="form-check-input" id="select-all" />
          <label class="form-check-label" for="select-all">すべて選択</label>
        </div>
        <button
          type="submit"
          class="btn btn-danger btn-sm"
          id="bulk-delete-btn"
          disabled
        >
          <i class="fas fa-trash"></i> 選択したタスクを削除
        </button>
      </div>
    </div>
    <!-- テーブル内容 -->
  </div>
</form>
```

### 3. JavaScript 実装

バルク削除機能のインタラクション制御：

```javascript
// バルク削除機能のJavaScript
document.addEventListener("DOMContentLoaded", function () {
  const selectAllCheckbox = document.getElementById("select-all");
  const taskCheckboxes = document.querySelectorAll(".task-select");
  const bulkDeleteBtn = document.getElementById("bulk-delete-btn");
  const bulkDeleteForm = document.getElementById("bulk-delete-form");

  // 全選択チェックボックスの制御
  selectAllCheckbox.addEventListener("change", function () {
    taskCheckboxes.forEach((checkbox) => {
      checkbox.checked = this.checked;
    });
    updateBulkDeleteButton();
  });

  // 各タスクチェックボックスの制御
  taskCheckboxes.forEach((checkbox) => {
    checkbox.addEventListener("change", function () {
      // 全選択チェックボックスの状態を更新
      const checkedCount = document.querySelectorAll(
        ".task-select:checked"
      ).length;
      selectAllCheckbox.checked = checkedCount === taskCheckboxes.length;
      selectAllCheckbox.indeterminate =
        checkedCount > 0 && checkedCount < taskCheckboxes.length;

      updateBulkDeleteButton();
    });
  });

  // 一括削除ボタンの状態を更新
  function updateBulkDeleteButton() {
    const checkedCount = document.querySelectorAll(
      ".task-select:checked"
    ).length;
    bulkDeleteBtn.disabled = checkedCount === 0;

    if (checkedCount > 0) {
      bulkDeleteBtn.textContent = `選択した${checkedCount}件のタスクを削除`;
    } else {
      bulkDeleteBtn.textContent = "選択したタスクを削除";
    }
  }

  // 一括削除フォーム送信時の確認
  bulkDeleteForm.addEventListener("submit", function (e) {
    const checkedCount = document.querySelectorAll(
      ".task-select:checked"
    ).length;
    if (checkedCount === 0) {
      e.preventDefault();
      alert("削除するタスクを選択してください。");
      return false;
    }

    if (
      !confirm(
        `選択した${checkedCount}件のタスクを削除しますか？\\n\\n※この操作は元に戻すことができません。`
      )
    ) {
      e.preventDefault();
      return false;
    }
  });
});
```

### 4. CSS スタイル

**app/static/css/task.css** にバルク削除機能のスタイルを追加：

```css
/* バルク削除機能のスタイル */
.bulk-actions {
  background: #f8f9fa;
  border-bottom: 1px solid #dee2e6;
  padding: 12px 20px;
}

.bulk-delete-btn {
  transition: all 0.2s ease;
}

.bulk-delete-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* チェックボックス */
.form-check-input {
  cursor: pointer;
}

.form-check-input:checked {
  background-color: #007bff;
  border-color: #007bff;
}

/* 全選択チェックボックス */
.form-check-input:indeterminate {
  background-color: #6c757d;
  border-color: #6c757d;
}

/* 選択された行の強調 */
.table tbody tr:has(.task-select:checked) {
  background-color: #e7f3ff;
  border-left: 3px solid #007bff;
}
```

## ポイント解説

### 1. セキュリティ面の考慮

**権限チェック**：ユーザーが削除権限を持つタスクのみを削除対象とし、不正なアクセスを防ぎます。これは、**オフィスで自分の担当業務以外を操作できないよう制限する**安全装置のようなものです。

**CSRF トークン**：フォームに CSRF トークンを含めることで、クロスサイトリクエストフォージェリ攻撃を防ぎます。

### 2. ユーザビリティの向上

**全選択機能**：「すべて選択」チェックボックスで、一度に全てのタスクを選択できます。

**動的な状態表示**：選択されたタスクの数がボタンに表示され、ユーザーが操作を理解しやすくなります。

**確認ダイアログ**：削除実行前に確認ダイアログを表示し、誤操作を防ぎます。

### 3. フロントエンドの工夫

**インタラクティブな選択**：チェックボックスの状態に応じて、全選択チェックボックスが適切に反応します（完全選択、部分選択、未選択）。

**視覚的フィードバック**：選択された行が色で強調され、どのタスクが選択されているかが一目でわかります。

## 今日の成果

サーバーを起動（`poetry run python wsgi.py`）して、以下の機能を確認してください：

1. **タスク一覧画面**でチェックボックスが表示される
2. **個別選択**で各タスクを選択できる
3. **全選択**で全てのタスクを一度に選択できる
4. **部分選択**で全選択チェックボックスが中間状態になる
5. **削除ボタン**が選択状態に応じて有効/無効になる
6. **確認ダイアログ**が表示される
7. **削除実行**後に成功メッセージが表示される

## まとめ

- バルク操作機能により、複数のタスクを効率的に削除できるようになった
- セキュリティ面の配慮により、権限チェックを適切に実装
- ユーザビリティを重視したインタラクティブな UI 実装
- フロントエンドとバックエンドの連携により、スムーズな操作を実現

## 更新履歴

- Day 8: 初版作成 - バルク削除機能の実装
