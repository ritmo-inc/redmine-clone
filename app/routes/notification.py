"""
通知機能 - Bootstrap完結版
ユーザーへの通知を表示・管理する機能（初心者向け）
すべてBootstrapの標準機能で実装
"""

from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app import db
from app.models.notification import Notification

# 通知機能用のBlueprint（Bootstrap標準パターン）
notification_bp = Blueprint("notification", __name__, url_prefix="/notifications")


@notification_bp.route("/")
@login_required
def index():
    """
    通知一覧ページ
    ユーザーに関連する通知を表示します
    """
    # URLパラメータから未読のみ表示するかどうかを取得
    unread_only = request.args.get("unread_only", False, type=bool)

    # データベースから通知を取得（シンプルなクエリ）
    if unread_only:
        # 未読通知のみを取得
        notifications = (
            Notification.query.filter_by(recipient_id=current_user.id, is_read=False)
            .order_by(Notification.created_at.desc())
            .limit(20)
            .all()
        )
    else:
        # 全ての通知を取得
        notifications = (
            Notification.query.filter_by(recipient_id=current_user.id)
            .order_by(Notification.created_at.desc())
            .limit(20)
            .all()
        )

    # 未読数を計算（シンプルなカウント）
    unread_count = Notification.query.filter_by(
        recipient_id=current_user.id, is_read=False
    ).count()

    return render_template(
        "notification/index.html",
        notifications=notifications,
        unread_count=unread_count,
        unread_only=unread_only,
    )


@notification_bp.route("/<int:notification_id>/mark_read", methods=["POST"])
@login_required
def mark_read(notification_id):
    """
    通知を既読にする
    指定された通知を既読状態に変更します
    """
    # データベースから通知を取得
    notification = Notification.query.filter_by(
        id=notification_id, recipient_id=current_user.id
    ).first()

    if notification:
        # 通知を既読にする
        notification.is_read = True
        notification.read_at = datetime.utcnow()
        db.session.commit()
        flash("通知を既読にしました", "success")
    else:
        flash("通知が見つかりませんでした", "error")

    return redirect(url_for("notification.index"))


@notification_bp.route("/mark_all_read", methods=["POST"])
@login_required
def mark_all_read():
    """
    全通知を既読にする
    ユーザーの未読通知をすべて既読状態に変更します
    """
    # 未読通知をすべて取得
    unread_notifications = Notification.query.filter_by(
        recipient_id=current_user.id, is_read=False
    ).all()

    # すべてを既読にする
    count = 0
    for notification in unread_notifications:
        notification.is_read = True
        notification.read_at = datetime.utcnow()
        count += 1

    db.session.commit()
    flash(f"{count}件の通知を既読にしました", "success")
    return redirect(url_for("notification.index"))
