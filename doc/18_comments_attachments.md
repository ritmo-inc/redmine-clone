# Day 18: コメント・添付ファイル機能

## 今日のゴール

タスクに対するコメント機能と添付ファイル機能を実装し、チームメンバー間のコミュニケーションとファイル共有を可能にします。

## なぜこれを学ぶのか？

コメント機能は、タスクの進捗共有、質問、議論の場として不可欠です。添付ファイル機能と組み合わせることで、ドキュメント、画像、設計資料などを簡単に共有できるようになります。

## 実装内容

### 1. コメント・添付ファイル機能の実装

```python
# app/routes/task.py に追加

@task_bp.route("/<int:task_id>/comments", methods=["POST"])
@login_required
@task_access_required
def add_comment(task_id: int) -> ResponseType:
    """タスクにコメントを追加"""
    task = db.session.get(Task, task_id)
    if not task:
        flash("タスクが見つかりません。", "danger")
        return redirect(url_for("task.list_tasks"))
    
    content = request.form.get("content", "").strip()
    if not content:
        flash("コメントを入力してください。", "danger")
        return redirect(url_for("task.detail", task_id=task_id))
    
    # コメント作成と添付ファイル処理
    # 通知の送信も含む
```

### 2. ファイルアップロード・ダウンロード機能

```python
@task_bp.route("/attachments/<int:attachment_id>/download")
@login_required
def download_attachment(attachment_id: int) -> ResponseType:
    """添付ファイルをダウンロード"""
    attachment = db.session.get(TaskAttachment, attachment_id)
    if not attachment:
        abort(404)
    
    # アクセス権限チェック後、ファイル送信
    return send_file(
        attachment.file_path,
        as_attachment=True,
        download_name=attachment.original_filename
    )
```

### 3. タスク詳細画面へのUI追加

タスク詳細画面にコメント投稿フォームと添付ファイル一覧を追加しました。

## ポイント解説

### セキュリティ対策

**ファイルアップロード制限**: 許可された拡張子のみアップロード可能にし、ファイルサイズ制限も設けています。これは、セキュリティリスクを軽減するための重要な対策です。

**アクセス権限管理**: 添付ファイルダウンロード時に、ユーザーがそのタスクにアクセス権限を持っているかを確認しています。

**ファイル名の安全化**: `secure_filename()`を使用してファイル名を安全にし、一意性を保つためにUUIDを使用しています。

### 通知システムとの連携

コメント投稿時に、タスクの担当者と作成者に自動で通知を送信します。これにより、リアルタイムでの情報共有が可能になります。

## 今日の成果

`task run`でサーバーを起動し、ブラウザで以下を確認してください：

1. タスク詳細画面でコメント投稿フォームが表示される
2. ファイル添付機能が動作する
3. 投稿されたコメントが時系列で表示される
4. 添付ファイルのダウンロードが正常に動作する

## まとめ

- コメント機能でタスクに関する議論と情報共有が可能になった
- 添付ファイル機能でドキュメントや画像の共有が簡単になった
- セキュリティを考慮したファイルアップロード機能を実装した

## 更新履歴

- Day 18: 初版作成
