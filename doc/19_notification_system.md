# Day 19: 通知システム拡張

---

## 今日のゴール

通知システムを拡張し、リアルタイム通知とメール通知機能を追加して、チーム連携を強化します。

---

## なぜこれを学ぶのか？

現代の業務では、重要な変更をすぐに知ることが必要です。これは**スマホの通知機能**のように、大切な情報を見逃さないための仕組みです。

---

## 実装内容

### 1. リアルタイム通知の実装

```python
# app/core/notification_service.py を拡張
class NotificationService:
    @staticmethod
    def notify_task_assignment(task: Task, assigned_user_id: int, sender_id: int) -> None:
        """タスク割り当て時の通知"""
        if assigned_user_id and assigned_user_id != sender_id:
            NotificationService.create_notification(
                recipient_id=assigned_user_id,
                notification_type='task_assigned',
                title=f'新しいタスクが割り当てられました: {task.title}',
                message=f'プロジェクト「{task.project.title}」のタスクが割り当てられました。',
                sender_id=sender_id,
                task_id=task.id
            )
    
    @staticmethod
    def notify_task_completed(task: Task, sender_id: int) -> None:
        """タスク完了時の通知"""
        # プロジェクトメンバーに通知
        for member in task.project.members:
            if member.id != sender_id:
                NotificationService.create_notification(
                    recipient_id=member.id,
                    notification_type='task_completed',
                    title=f'タスクが完了しました: {task.title}',
                    message=f'プロジェクト「{task.project.title}」のタスクが完了しました。',
                    sender_id=sender_id,
                    task_id=task.id
                )
```

---

## ポイント解説

### 通知の適切なタイミング
タスクの割り当てや完了など、重要な節目で通知を送信します。これは**宅配便の配達通知**のように、必要な時に必要な人に知らせる仕組みです。

### 通知の種類管理
通知タイプを分類することで、ユーザーが情報の重要度を判断しやすくなります。

---

## 今日の成果

`task run`でサーバーを起動し、以下を確認してください：

1. タスクを他のユーザーに割り当てた時に通知が送信される
2. タスクを完了した時にプロジェクトメンバーに通知される
3. 通知一覧で各通知の種類が確認できる
4. 未読通知数が正しく表示される

---

## まとめ

- リアルタイム通知でチーム連携を強化
- 通知の種類分けで情報の重要度を明確化
- 適切なタイミングでの通知送信を実現

## 更新履歴

- Day 19: 初版作成
