"""
Day 13: コメント機能のルート

【解説】
このファイルでは、コメント機能のURL（ルート）を定義します。

ルート = ユーザーがアクセスするページのアドレス
例：/comments/add → コメント追加ページ
"""

import os
import uuid
from datetime import datetime, timedelta
from werkzeug.utils import secure_filename

from flask import Blueprint, current_app, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import and_

from app import db
from app.forms.comment import CommentEditForm, CommentForm
from app.models.attachment import Attachment
from app.models.comment import Comment
from app.models.task import Task

comment_bp = Blueprint("comment", __name__, url_prefix="/comments")


def save_attachment_file(file, comment_id):
    """添付ファイルを保存し、Attachmentレコードを作成"""
    if not file or file.filename == '':
        return None

    # ファイル名を安全化
    filename = secure_filename(file.filename)
    file_ext = os.path.splitext(filename)[1].lower()

    # 一意なファイル名を生成
    unique_filename = f"{uuid.uuid4().hex}{file_ext}"

    # アップロードディレクトリを確保
    upload_dir = os.path.join(current_app.static_folder, 'uploads', 'attachments')
    os.makedirs(upload_dir, exist_ok=True)

    # ファイルパス
    file_path = os.path.join(upload_dir, unique_filename)

    try:
        # ファイルを保存
        file.save(file_path)

        # Attachmentレコードを作成
        attachment = Attachment()
        attachment.filename = unique_filename
        attachment.original_filename = filename
        attachment.content_type = file.content_type
        attachment.file_size = os.path.getsize(file_path)
        attachment.file_path = file_path
        attachment.comment_id = comment_id
        attachment.user_id = current_user.id

        db.session.add(attachment)
        return attachment

    except Exception as e:
        # エラーの場合、保存したファイルを削除
        if os.path.exists(file_path):
            os.remove(file_path)
        raise e


@comment_bp.route("/add", methods=["POST"])
@login_required
def add_comment():
    """
    Day 13: コメントの追加

    タスクに新しいコメントを追加する機能
    """
    form = CommentForm()

    if form.validate_on_submit():
        # タスクの存在確認
        task = db.get_or_404(Task, form.task_id.data)

        # アクセス権限チェック（プロジェクトメンバーのみ）
        if not task.project.is_member(current_user):
            flash("このタスクにコメントする権限がありません", "error")
            return redirect(url_for("task.detail", task_id=task.id))

        # コメントの作成
        comment = Comment()
        comment.content = form.content.data
        comment.task_id = task.id
        comment.user_id = current_user.id

        db.session.add(comment)
        db.session.flush()  # IDを取得するためにflush

        try:
            # 添付ファイルがある場合は保存
            if form.attachment.data:
                save_attachment_file(form.attachment.data, comment.id)

            db.session.commit()
            flash("コメントを投稿しました！", "success")
            return redirect(url_for("task.detail", task_id=task.id))

        except Exception as e:
            db.session.rollback()
            flash(f"ファイルの保存に失敗しました: {str(e)}", "error")
            return redirect(url_for("task.detail", task_id=task.id))

    # バリデーションエラーの場合
    for field, errors in form.errors.items():
        for error in errors:
            flash(f"{error}", "error")

    # エラーがある場合はタスク詳細ページに戻る
    task_id = request.form.get("task_id", request.referrer)
    if task_id:
        return redirect(url_for("task.detail", task_id=task_id))

    return redirect(url_for("task.index"))


@comment_bp.route("/<int:comment_id>/edit", methods=["GET", "POST"])
@login_required
def edit_comment(comment_id):
    """
    Day 13: コメントの編集

    投稿済みのコメントを編集する機能
    """
    comment = db.get_or_404(Comment, comment_id)

    # 編集権限チェック
    if not comment.can_edit(current_user):
        flash("このコメントを編集する権限がありません", "error")
        return redirect(url_for("task.detail", task_id=comment.task_id))

    form = CommentEditForm(obj=comment)

    if form.validate_on_submit():
        try:
            comment.content = form.content.data
            db.session.commit()
            flash("コメントを更新しました！", "success")
        except Exception as e:
            db.session.rollback()
            flash("コメントの更新に失敗しました。もう一度お試しください。", "error")
            current_app.logger.error(f"Comment edit error: {str(e)}")

        return redirect(url_for("task.detail", task_id=comment.task_id))

    return render_template("comment/edit.html", form=form, comment=comment)


@comment_bp.route("/<int:comment_id>/delete", methods=["POST"])
@login_required
def delete_comment(comment_id):
    """
    Day 13: コメントの削除

    不要になったコメントを削除する機能
    """
    comment = db.get_or_404(Comment, comment_id)

    # 削除権限チェック
    if not comment.can_delete(current_user):
        flash("このコメントを削除する権限がありません", "error")
        return redirect(url_for("task.detail", task_id=comment.task_id))

    task_id = comment.task_id

    try:
        db.session.delete(comment)
        db.session.commit()
        flash("コメントを削除しました", "success")
    except Exception as e:
        db.session.rollback()
        flash("コメントの削除に失敗しました。もう一度お試しください。", "error")
        current_app.logger.error(f"Comment delete error: {str(e)}")

    return redirect(url_for("task.detail", task_id=task_id))


@comment_bp.route("/api/recent")
@login_required
def api_recent_comments():
    """
    Day 13: 最近のコメントAPI

    ダッシュボード用の最近のコメント取得
    """
    # 自分が参加しているプロジェクトのタスクのコメントのみ
    comments = (
        Comment.query.join(Task)
        .join(Task.project)
        .filter(
            and_(
                Task.project.has(lambda p: p.is_member(current_user)),
                Comment.created_at >= datetime.now() - timedelta(days=7),
            )
        )
        .order_by(Comment.created_at.desc())
        .limit(10)
        .all()
    )

    comment_data = []
    for comment in comments:
        comment_data.append(
            {
                "id": comment.id,
                "content": comment.content_preview,
                "user_name": comment.user.name,
                "task_title": comment.task.title,
                "task_id": comment.task_id,
                "created_at": comment.created_at.strftime("%Y-%m-%d %H:%M"),
                "is_recent": comment.is_recent,
            }
        )

    return jsonify({"comments": comment_data, "total": len(comment_data)})


@comment_bp.route("/<int:task_id>/quick", methods=["POST"])
@login_required
def quick_comment(task_id):
    """
    Day 13: クイックコメント

    タスク一覧からの簡易コメント投稿
    """
    task = db.get_or_404(Task, task_id)

    # アクセス権限チェック
    if not task.project.is_member(current_user):
        return jsonify({"error": "コメントする権限がありません"}), 403

    if not request.json:
        return jsonify({"error": "Invalid request"}), 400

    content = request.json.get("content", "").strip()

    if not content:
        return jsonify({"error": "コメント内容を入力してください"}), 400

    if len(content) > 500:
        return jsonify({"error": "コメントは500文字以内で入力してください"}), 400

    # コメントの作成
    comment = Comment()
    comment.content = content
    comment.task_id = task.id
    comment.user_id = current_user.id

    try:
        db.session.add(comment)
        db.session.commit()

        return jsonify(
            {
                "success": True,
                "message": "コメントを投稿しました",
                "comment": {
                    "id": comment.id,
                    "content": comment.content,
                    "user_name": comment.user.name,
                    "created_at": comment.created_at.strftime("%Y-%m-%d %H:%M"),
                },
            }
        )
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Quick comment error: {str(e)}")
        return jsonify({"error": "コメントの投稿に失敗しました。もう一度お試しください。"}), 500
