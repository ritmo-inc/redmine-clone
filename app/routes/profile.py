"""ユーザープロファイル関連のルート"""

import os
from datetime import datetime

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required
from werkzeug.utils import secure_filename

from app import db
from app.forms.profile import ChangePasswordForm, UserProfileForm, UserSettingsForm
from app.models.user import User

# Blueprintを作成
profile_bp = Blueprint("profile", __name__, url_prefix="/profile")


@profile_bp.route("/")
@login_required
def index():
    """プロファイル表示"""
    return render_template("profile/index.html", user=current_user)


@profile_bp.route("/edit", methods=["GET", "POST"])
@login_required
def edit():
    """プロファイル編集"""
    form = UserProfileForm()

    if form.validate_on_submit():
        try:
            # 基本情報更新
            current_user.display_name = form.display_name.data
            current_user.email = form.email.data
            current_user.department = form.department.data
            current_user.profile_bio = form.profile_bio.data

            # スキル情報の処理
            if form.profile_skills.data:
                skills_list = [
                    skill.strip()
                    for skill in form.profile_skills.data.split(",")
                    if skill.strip()
                ]
                current_user.set_skills_list(skills_list)
            else:
                current_user.profile_skills = None

            # 通知設定更新
            current_user.email_notifications = form.email_notifications.data
            current_user.task_notifications = form.task_notifications.data
            current_user.comment_notifications = form.comment_notifications.data

            # アバター画像の処理
            if form.profile_avatar.data:
                avatar_file = form.profile_avatar.data
                if avatar_file.filename:
                    filename = secure_filename(avatar_file.filename)
                    # タイムスタンプを追加してユニークにする
                    name, ext = os.path.splitext(filename)
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    unique_filename = f"{current_user.id}_{timestamp}{ext}"

                    # uploadsディレクトリのavatar内に保存
                    avatar_dir = os.path.join(
                        current_app.config.get("UPLOAD_FOLDER", "uploads"), "avatars"
                    )
                    os.makedirs(avatar_dir, exist_ok=True)

                    avatar_path = os.path.join(avatar_dir, unique_filename)
                    avatar_file.save(avatar_path)

                    # 古いアバターファイルを削除
                    if current_user.profile_avatar_filename:
                        old_path = os.path.join(
                            avatar_dir, current_user.profile_avatar_filename
                        )
                        if os.path.exists(old_path):
                            os.remove(old_path)

                    current_user.profile_avatar_filename = unique_filename

            current_user.updated_at = datetime.utcnow()
            db.session.commit()

            flash("プロファイルを更新しました", "success")
            return redirect(url_for("profile.index"))

        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Profile update error: {str(e)}")
            flash("プロファイルの更新に失敗しました", "error")

    # フォームに現在の値を設定
    if request.method == "GET":
        form.display_name.data = current_user.display_name
        form.email.data = current_user.email
        form.department.data = current_user.department
        form.profile_bio.data = current_user.profile_bio
        form.email_notifications.data = current_user.email_notifications
        form.task_notifications.data = current_user.task_notifications
        form.comment_notifications.data = current_user.comment_notifications

        # スキル情報の設定
        skills_list = current_user.get_skills_list()
        if skills_list:
            form.profile_skills.data = ", ".join(skills_list)

    return render_template("profile/edit.html", form=form)


@profile_bp.route("/password", methods=["GET", "POST"])
@login_required
def change_password():
    """パスワード変更"""
    form = ChangePasswordForm()

    if form.validate_on_submit():
        # 現在のパスワードをチェック
        if not current_user.check_password(form.current_password.data):
            flash("現在のパスワードが正しくありません", "error")
            return render_template("profile/password.html", form=form)

        try:
            # 新しいパスワードを設定
            current_user.set_password(form.new_password.data)
            current_user.updated_at = datetime.utcnow()
            db.session.commit()

            flash("パスワードを変更しました", "success")
            return redirect(url_for("profile.index"))

        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Password change error: {str(e)}")
            flash("パスワードの変更に失敗しました", "error")

    return render_template("profile/password.html", form=form)


@profile_bp.route("/activity")
@login_required
def activity():
    """ユーザーアクティビティ表示"""
    # 最近のタスク履歴
    recent_tasks = current_user.tasks[:10]  # 最新10件

    # 最近のコメント履歴
    from app.models.task_comment import TaskComment

    recent_comments = (
        TaskComment.query.filter_by(user_id=current_user.id)
        .order_by(TaskComment.created_at.desc())
        .limit(10)
        .all()
    )

    # アクティビティサマリー
    activity_summary = current_user.activity_summary

    return render_template(
        "profile/activity.html",
        recent_tasks=recent_tasks,
        recent_comments=recent_comments,
        activity_summary=activity_summary,
    )


@profile_bp.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    """ユーザー設定"""
    form = UserSettingsForm()

    if form.validate_on_submit():
        try:
            current_user.email_notifications = form.email_notifications.data
            current_user.task_notifications = form.task_notifications.data
            current_user.comment_notifications = form.comment_notifications.data
            current_user.updated_at = datetime.utcnow()

            db.session.commit()
            flash("設定を保存しました", "success")
            return redirect(url_for("profile.settings"))

        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Settings update error: {str(e)}")
            flash("設定の保存に失敗しました", "error")

    # フォームに現在の値を設定
    if request.method == "GET":
        form.email_notifications.data = current_user.email_notifications
        form.task_notifications.data = current_user.task_notifications
        form.comment_notifications.data = current_user.comment_notifications

    return render_template("profile/settings.html", form=form)


@profile_bp.route("/user/<int:user_id>")
@login_required
def view_user(user_id):
    """他のユーザーのプロファイル表示"""
    user = User.query.get_or_404(user_id)

    # プライベートな情報は表示しない
    public_data = {
        "user": user,
        "activity_summary": user.activity_summary,
        "skills": user.get_skills_list(),
    }

    return render_template("profile/view.html", **public_data)
