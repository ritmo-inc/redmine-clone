"""通知機能のルート定義"""

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.core.notification_service import NotificationService

# Blueprintの作成
notification_bp = Blueprint("notification", __name__, url_prefix="/notifications")


@notification_bp.route("/")
@login_required
def index():
    """通知一覧ページ"""
    page = request.args.get("page", 1, type=int)
    unread_only = request.args.get("unread_only", False, type=bool)

    # 通知を取得
    notifications = NotificationService.get_user_notifications(
        user_id=current_user.id, unread_only=unread_only, limit=20
    )

    # 未読数を取得
    unread_count = NotificationService.get_unread_count(current_user.id)

    return render_template(
        "notification/index.html",
        notifications=notifications,
        unread_count=unread_count,
        unread_only=unread_only,
    )


@notification_bp.route("/mark_read/<int:notification_id>", methods=["POST"])
@login_required
def mark_read(notification_id):
    """通知を既読にする"""
    success = NotificationService.mark_as_read(notification_id, current_user.id)

    if request.is_json:
        return jsonify({"success": success})

    if success:
        flash("通知を既読にしました", "success")
    else:
        flash("通知が見つかりませんでした", "error")

    return redirect(url_for("notification.index"))


@notification_bp.route("/mark_all_read", methods=["POST"])
@login_required
def mark_all_read():
    """全通知を既読にする"""
    count = NotificationService.mark_all_as_read(current_user.id)

    if request.is_json:
        return jsonify({"success": True, "count": count})

    flash(f"{count}件の通知を既読にしました", "success")
    return redirect(url_for("notification.index"))


@notification_bp.route("/api/unread_count")
@login_required
def api_unread_count():
    """未読通知数をAPI形式で取得"""
    count = NotificationService.get_unread_count(current_user.id)
    return jsonify({"unread_count": count})


@notification_bp.route("/api/recent")
@login_required
def api_recent():
    """最新の通知をAPI形式で取得"""
    notifications = NotificationService.get_user_notifications(
        user_id=current_user.id, limit=10
    )

    return jsonify(
        {
            "notifications": [n.to_dict() for n in notifications],
            "unread_count": NotificationService.get_unread_count(current_user.id),
        }
    )
