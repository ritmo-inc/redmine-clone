"""通知サービス - 通知の作成と管理を行います"""

from typing import List, Optional

from flask import current_app

from app import db
from app.models.notification import Notification
from app.models.task import Task
from app.models.user import User


class NotificationService:
    """通知サービスクラス"""

    @staticmethod
    def create_notification(
        recipient_id: int,
        notification_type: str,
        title: str,
        message: str = "",
        sender_id: Optional[int] = None,
        task_id: Optional[int] = None,
    ) -> Notification:
        """通知を作成する"""
        notification = Notification(
            recipient_id=recipient_id,
            sender_id=sender_id,
            task_id=task_id,
            type=notification_type,
            title=title,
            message=message,
        )

        db.session.add(notification)
        db.session.commit()

        current_app.logger.info(
            f"通知作成: {notification_type} - "
            f"受信者ID:{recipient_id}, 送信者ID:{sender_id}"
        )

        return notification

    @staticmethod
    def notify_task_created(task: Task, sender_id: int) -> None:
        """タスク作成時の通知"""
        # プロジェクトメンバーに通知（担当者以外）
        if task.user_id and task.user_id != sender_id:
            NotificationService.create_notification(
                recipient_id=task.user_id,
                notification_type="task_created",
                title=f"新しいタスクが作成されました: {task.title}",
                message=f'プロジェクト: {task.project.title if task.project else "未設定"}',
                sender_id=sender_id,
                task_id=task.id,
            )

    @staticmethod
    def notify_task_updated(task: Task, sender_id: int) -> None:
        """タスク更新時の通知"""
        # 担当者とプロジェクトメンバーに通知（更新者以外）
        recipients = set()

        if task.user_id and task.user_id != sender_id:
            recipients.add(task.user_id)

        # プロジェクトの作成者にも通知
        if task.project and task.project.user_id != sender_id:
            recipients.add(task.project.user_id)

        for recipient_id in recipients:
            NotificationService.create_notification(
                recipient_id=recipient_id,
                notification_type="task_updated",
                title=f"タスクが更新されました: {task.title}",
                message=f"ステータス: {task.get_status_display()}",
                sender_id=sender_id,
                task_id=task.id,
            )

    @staticmethod
    def notify_comment_added(task: Task, sender_id: int, comment_text: str) -> None:
        """コメント追加時の通知"""
        # タスクの担当者とプロジェクトメンバーに通知（コメント者以外）
        recipients = set()

        if task.user_id and task.user_id != sender_id:
            recipients.add(task.user_id)

        if task.project and task.project.user_id != sender_id:
            recipients.add(task.project.user_id)

        # 過去のコメント者にも通知
        for comment in task.comments:
            if comment.user_id != sender_id:
                recipients.add(comment.user_id)

        preview = comment_text[:50] + "..." if len(comment_text) > 50 else comment_text

        for recipient_id in recipients:
            NotificationService.create_notification(
                recipient_id=recipient_id,
                notification_type="comment_added",
                title=f"タスクにコメントが追加されました: {task.title}",
                message=f"コメント: {preview}",
                sender_id=sender_id,
                task_id=task.id,
            )

    @staticmethod
    def get_user_notifications(
        user_id: int, unread_only: bool = False, limit: int = 50
    ) -> List[Notification]:
        """ユーザーの通知を取得"""
        query = Notification.query.filter_by(recipient_id=user_id)

        if unread_only:
            query = query.filter_by(is_read=False)

        return query.order_by(Notification.created_at.desc()).limit(limit).all()

    @staticmethod
    def mark_as_read(notification_id: int, user_id: int) -> bool:
        """通知を既読にする"""
        notification = Notification.query.filter_by(
            id=notification_id, recipient_id=user_id
        ).first()

        if notification and not notification.is_read:
            notification.mark_as_read()
            return True

        return False

    @staticmethod
    def mark_all_as_read(user_id: int) -> int:
        """ユーザーの全通知を既読にする"""
        count = Notification.query.filter_by(
            recipient_id=user_id, is_read=False
        ).count()

        Notification.query.filter_by(recipient_id=user_id, is_read=False).update(
            {"is_read": True}
        )

        db.session.commit()

        return count

    @staticmethod
    def get_unread_count(user_id: int) -> int:
        """未読通知数を取得"""
        return Notification.query.filter_by(recipient_id=user_id, is_read=False).count()
