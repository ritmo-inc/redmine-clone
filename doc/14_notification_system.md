# Day 14: 通知機能の実装

## 今日のゴール

タスクの作成・更新・コメント追加時に関係者に通知を送る機能と、通知一覧を表示する機能を実装します。これにより、チームメンバー間でのタスクの変更を効率的に把握できるようになります。

## なぜこれを学ぶのか？

現代のプロジェクト管理ツールにおいて、通知機能は欠かせない要素です。チームメンバーが多くなればなるほど、タスクの変更を手動で追跡するのは困難になります。通知機能により：

- タスクの変更を即座に関係者に伝えられる
- 重要な更新を見逃すリスクを減らせる
- チーム全体のコミュニケーションが向上する
- プロジェクトの透明性が高まる

## 実装内容

### 1. 通知モデルの作成

通知を管理するためのデータベースモデルを作成しました。

```python
# app/models/notification.py
class Notification(db.Model):
    __tablename__ = 'notifications'

    id = db.Column(Integer, primary_key=True)
    recipient_id = db.Column(Integer, ForeignKey('user.id'), nullable=False, index=True)
    sender_id = db.Column(Integer, ForeignKey('user.id'), nullable=True)
    task_id = db.Column(Integer, ForeignKey('task.id'), nullable=True)
    type = db.Column(String(50), nullable=False)  # task_created, task_updated, comment_added
    title = db.Column(String(200), nullable=False)
    message = db.Column(Text, nullable=True)
    is_read = db.Column(Boolean, default=False, nullable=False)
    created_at = db.Column(DateTime, default=datetime.utcnow, nullable=False)
    read_at = db.Column(DateTime, nullable=True)
```

### 2. 通知サービスの実装

```python
# app/core/notification_service.py
class NotificationService:
    @staticmethod
    def notify_task_created(task: Task, sender_id: int) -> None:
        """タスク作成時の通知"""
        if task.user_id and task.user_id != sender_id:
            NotificationService.create_notification(
                recipient_id=task.user_id,
                notification_type='task_created',
                title=f'新しいタスクが作成されました: {task.title}',
                sender_id=sender_id,
                task_id=task.id
            )
```

### 3. 通知一覧画面と API

- 通知一覧ページ (`/notifications`)
- 未読通知数 API (`/notifications/api/unread_count`)
- ナビゲーションバーのベルアイコンでリアルタイム表示

## ポイント解説

通知機能は、**オフィスでの情報共有システム**のように、重要な変更があれば関係者全員が即座に把握できる仕組みです。プロジェクトの透明性と効率的なコミュニケーションを実現します。

## 今日の成果

- タスク作成・更新・コメント時の自動通知
- 通知一覧表示と既読管理
- ナビゲーションバーでのリアルタイム通知数表示
- API 経由での通知情報取得

## まとめ

- 通知機能により、チームメンバー間のコミュニケーションが大幅に向上しました
- データベース設計とパフォーマンスを考慮した実装を学びました
- フロントエンドとバックエンドの連携によるリアルタイム機能を実現しました

## 更新履歴

- Day 14: 初版作成（通知機能の実装）
