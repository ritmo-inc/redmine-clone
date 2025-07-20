# Day 18: コメント・添付ファイル強化

---

## 今日のゴール

タスクのコメント機能とファイル添付機能を強化し、より実用的なチームコミュニケーション環境を構築します。

---

## なぜこれを学ぶのか？

実際のプロジェクト管理では、タスクに関する詳細な議論や資料共有が不可欠です。これは、**会議の議事録や関連資料を一箇所に整理する作業**と同じで、チーム全体の効率性に直結します。

---

## 実装内容

### 1. コメント編集・削除機能の追加

```python
# app/routes/task.py に追加
@task_bp.route('/<int:task_id>/comments/<int:comment_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_comment(task_id: int, comment_id: int):
    """コメント編集"""
    task = Task.query.get_or_404(task_id)
    comment = TaskComment.query.get_or_404(comment_id)
    
    # 権限チェック（作成者のみ編集可能）
    if comment.user_id != current_user.id:
        flash('コメントの編集権限がありません。', 'error')
        return redirect(url_for('task.detail', id=task_id))
    
    if request.method == 'POST':
        content = request.form.get('content', '').strip()
        if content:
            comment.content = content
            comment.updated_at = datetime.utcnow()
            db.session.commit()
            flash('コメントを更新しました。', 'success')
        return redirect(url_for('task.detail', id=task_id))
    
    return render_template('task/edit_comment.html', task=task, comment=comment)

@task_bp.route('/<int:task_id>/comments/<int:comment_id>/delete', methods=['POST'])
@login_required
def delete_comment(task_id: int, comment_id: int):
    """コメント削除"""
    comment = TaskComment.query.get_or_404(comment_id)
    
    # 権限チェック
    if comment.user_id != current_user.id:
        flash('コメントの削除権限がありません。', 'error')
        return redirect(url_for('task.detail', id=task_id))
    
    db.session.delete(comment)
    db.session.commit()
    flash('コメントを削除しました。', 'success')
    return redirect(url_for('task.detail', id=task_id))
```

---

## ポイント解説

### 権限管理の重要性
コメントの編集・削除は作成者のみに制限します。これは**日記帳に他人が勝手に書き込みできない**のと同じセキュリティ原則です。

### ユーザビリティの向上
編集・削除ボタンは作成者にのみ表示し、直感的な操作を実現します。

---

## 今日の成果

`task run`でサーバーを起動し、以下を確認してください：

1. コメント作成後、自分のコメントに「編集」「削除」ボタンが表示される
2. 他人のコメントには表示されない
3. 編集機能が正常に動作する
4. 削除機能が正常に動作する

---

## まとめ

- コメント編集・削除機能により柔軟な情報管理を実現
- 適切な権限管理でセキュリティを確保
- 直感的なUIでユーザビリティを向上

## 更新履歴

- Day 18: 初版作成
