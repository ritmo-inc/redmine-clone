"""Notification routes for notification management and settings."""

from flask import Blueprint, flash, redirect, render_template, request, url_for, jsonify
from flask_login import current_user, login_required

from app import db
from app.models import Notification, NotificationSettings

notification_bp = Blueprint("notification", __name__, url_prefix="/notification")


@notification_bp.route("/")
@login_required
def index():
    """通知一覧表示"""
    page = request.args.get("page", 1, type=int)
    per_page = 20

    # 通知をページネーションで取得
    notifications_pagination = (
        db.session.query(Notification)
        .filter_by(user_id=current_user.id)
        .order_by(Notification.created_at.desc())
        .paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
    )

    # 未読通知数を取得
    unread_count = (
        db.session.query(Notification)
        .filter_by(user_id=current_user.id, is_read=False)
        .count()
    )

    return render_template(
        "notification/index.html",
        notifications=notifications_pagination.items,
        pagination=notifications_pagination,
        unread_count=unread_count,
    )


@notification_bp.route("/mark_read/<int:notification_id>", methods=["POST"])
@login_required
def mark_read(notification_id):
    """個別通知を既読にする"""
    notification = db.session.get(Notification, notification_id)

    if not notification or notification.user_id != current_user.id:
        flash("通知が見つかりません。", "error")
        return redirect(url_for("notification.index"))

    try:
        notification.mark_as_read()
    except Exception as e:
        db.session.rollback()
        flash("通知の既読処理に失敗しました。もう一度お試しください。", "error")
        from flask import current_app
        current_app.logger.error(f"Mark read error: {str(e)}")

    return redirect(url_for("notification.index"))


@notification_bp.route("/mark_all_read", methods=["POST"])
@login_required
def mark_all_read():
    """すべての通知を既読にする"""
    notifications = (
        db.session.query(Notification)
        .filter_by(user_id=current_user.id, is_read=False)
        .all()
    )

    try:
        for notification in notifications:
            notification.mark_as_read()
        flash(f"{len(notifications)}件の通知を既読にしました。", "success")
    except Exception as e:
        db.session.rollback()
        flash("通知の一括既読処理に失敗しました。もう一度お試しください。", "error")
        from flask import current_app
        current_app.logger.error(f"Mark all read error: {str(e)}")

    return redirect(url_for("notification.index"))


@notification_bp.route("/delete/<int:notification_id>", methods=["POST"])
@login_required
def delete(notification_id):
    """通知を削除する"""
    notification = db.session.get(Notification, notification_id)

    if not notification or notification.user_id != current_user.id:
        flash("通知が見つかりません。", "error")
        return redirect(url_for("notification.index"))

    try:
        db.session.delete(notification)
        db.session.commit()
        flash("通知を削除しました。", "success")
    except Exception as e:
        db.session.rollback()
        flash("通知の削除に失敗しました。もう一度お試しください。", "error")
        from flask import current_app
        current_app.logger.error(f"Notification delete error: {str(e)}")

    return redirect(url_for("notification.index"))


@notification_bp.route("/settings")
@login_required
def settings():
    """通知設定表示"""
    settings = NotificationSettings.get_or_create_for_user(current_user.id)
    return render_template("notification/settings.html", settings=settings)


@notification_bp.route("/settings", methods=["POST"])
@login_required
def update_settings():
    """通知設定更新"""
    settings = NotificationSettings.get_or_create_for_user(current_user.id)

    try:
        # フォームデータから設定を更新
        settings.task_assigned = bool(request.form.get("task_assigned"))
        settings.task_updated = bool(request.form.get("task_updated"))
        settings.task_deadline = bool(request.form.get("task_deadline"))
        settings.task_completed = bool(request.form.get("task_completed"))
        settings.comment_added = bool(request.form.get("comment_added"))
        settings.project_assigned = bool(request.form.get("project_assigned"))

        settings.browser_notifications = bool(request.form.get("browser_notifications"))
        settings.email_notifications = bool(request.form.get("email_notifications"))

        # 期限アラート日数
        deadline_days = request.form.get("deadline_alert_days", 1, type=int)
        if 0 <= deadline_days <= 30:  # 0-30日の範囲で制限
            settings.deadline_alert_days = deadline_days
        else:
            flash("期限アラート日数は0-30日の範囲で設定してください。", "warning")
            return redirect(url_for("notification.settings"))

        db.session.commit()
        flash("通知設定を更新しました。", "success")

    except Exception as e:
        db.session.rollback()
        flash("設定の更新中にエラーが発生しました。", "error")

    return redirect(url_for("notification.settings"))


@notification_bp.route("/api/unread_count")
@login_required
def api_unread_count():
    """未読通知数のAPI"""
    unread_count = (
        db.session.query(Notification)
        .filter_by(user_id=current_user.id, is_read=False)
        .count()
    )
    return jsonify({"unread_count": unread_count})


@notification_bp.route("/api/recent")
@login_required
def api_recent():
    """最新通知のAPI（ドロップダウン用）"""
    notifications = (
        db.session.query(Notification)
        .filter_by(user_id=current_user.id)
        .order_by(Notification.created_at.desc())
        .limit(5)
        .all()
    )

    notification_data = []
    for notification in notifications:
        notification_data.append({
            "id": notification.id,
            "title": notification.title,
            "message": notification.message[:100] + ("..." if len(notification.message) > 100 else ""),
            "is_read": notification.is_read,
            "created_at": notification.created_at.strftime("%m/%d %H:%M"),
            "icon": notification.get_icon_class(),
            "color": notification.get_color_class(),
            "url": notification.task_id and f"/task/detail/{notification.task_id}" or None
        })

    return jsonify({
        "notifications": notification_data,
        "unread_count": sum(1 for n in notifications if not n.is_read)
    })


def create_notification(user_id, title, message, notification_type, **kwargs):
    """通知作成のヘルパー関数"""
    notification = Notification(
        user_id=user_id,
        title=title,
        message=message,
        notification_type=notification_type,
        task_id=kwargs.get("task_id"),
        project_id=kwargs.get("project_id"),
        comment_id=kwargs.get("comment_id"),
        priority=kwargs.get("priority", "normal")
    )

    try:
        db.session.add(notification)
        db.session.commit()
        return notification
    except Exception as e:
        db.session.rollback()
        from flask import current_app
        current_app.logger.error(f"Create notification error: {str(e)}")
        return None


def notify_task_assigned(task, assigned_user):
    """タスク割り当て通知"""
    if assigned_user and assigned_user.notification_settings and assigned_user.notification_settings.task_assigned:
        create_notification(
            user_id=assigned_user.id,
            title="新しいタスクが割り当てられました",
            message=f"タスク「{task.title}」があなたに割り当てられました。",
            notification_type="task_assigned",
            task_id=task.id,
            priority="normal"
        )


def notify_task_updated(task, updated_by_user):
    """タスク更新通知（担当者に通知）"""
    if (task.assignee and
        task.assignee_id != updated_by_user.id and
        task.assignee.notification_settings and
        task.assignee.notification_settings.task_updated):

        create_notification(
            user_id=task.assignee_id,
            title="担当タスクが更新されました",
            message=f"タスク「{task.title}」が{updated_by_user.display_name_or_name}によって更新されました。",
            notification_type="task_updated",
            task_id=task.id,
            priority="normal"
        )


def notify_task_deadline(task):
    """期限通知"""
    if (task.assignee and
        task.assignee.notification_settings and
        task.assignee.notification_settings.task_deadline):

        create_notification(
            user_id=task.assignee_id,
            title="タスクの期限が近づいています",
            message=f"タスク「{task.title}」の期限が近づいています。期限: {task.due_date.strftime('%Y/%m/%d')}",
            notification_type="task_deadline",
            task_id=task.id,
            priority="high"
        )


def notify_comment_added(comment, task):
    """コメント追加通知"""
    # タスク作成者に通知
    if (task.user_id != comment.user_id and
        task.user.notification_settings and
        task.user.notification_settings.comment_added):

        create_notification(
            user_id=task.user_id,
            title="タスクにコメントが追加されました",
            message=f"タスク「{task.title}」に{comment.user.display_name_or_name}がコメントしました。",
            notification_type="comment_added",
            task_id=task.id,
            comment_id=comment.id,
            priority="normal"
        )

    # 担当者に通知（作成者と異なる場合）
    if (task.assignee and
        task.assignee_id != comment.user_id and
        task.assignee_id != task.user_id and
        task.assignee.notification_settings and
        task.assignee.notification_settings.comment_added):

        create_notification(
            user_id=task.assignee_id,
            title="担当タスクにコメントが追加されました",
            message=f"担当タスク「{task.title}」に{comment.user.display_name_or_name}がコメントしました。",
            notification_type="comment_added",
            task_id=task.id,
            comment_id=comment.id,
            priority="normal"
        )