"""Task comment and attachment handling."""

import os
import uuid

from flask import current_app, flash, redirect, request, url_for
from flask_login import current_user
from werkzeug.utils import secure_filename

from app import db
from app.core.security import sanitize_input
from app.core.types import ResponseType
from app.models.task_comment import TaskAttachment, TaskComment


def handle_task_comment(task_id: int) -> ResponseType:
    """タスクにコメントを追加"""
    comment_text = request.form.get("comment", "").strip()
    if not comment_text:
        flash("コメントを入力してください。", "warning")
        return redirect(url_for("task.detail", task_id=task_id))

    comment = TaskComment()
    comment.content = sanitize_input(comment_text)
    comment.task_id = task_id
    comment.user_id = current_user.id
    
    db.session.add(comment)
    
    # ファイルアップロード処理
    files = request.files.getlist('attachments')
    for file in files:
        if file and file.filename:
            filename = secure_filename(file.filename)
            if filename:
                # ユニークなファイル名を生成
                unique_filename = f"{uuid.uuid4()}_{filename}"
                upload_path = os.path.join(
                    current_app.config.get('UPLOAD_FOLDER', 'uploads'),
                    unique_filename
                )
                
                try:
                    file.save(upload_path)
                    
                    attachment = TaskAttachment()
                    attachment.filename = unique_filename
                    attachment.original_filename = filename
                    attachment.file_path = unique_filename
                    attachment.file_size = os.path.getsize(upload_path)
                    attachment.task_id = task_id
                    attachment.user_id = current_user.id
                    
                    db.session.add(attachment)
                    
                except Exception as e:
                    current_app.logger.error(f"File upload error: {e}")
                    flash(f"ファイル '{filename}' のアップロードに失敗しました。", "warning")
    
    try:
        db.session.commit()
        flash("コメントを追加しました。", "success")
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Comment save error: {e}")
        flash("コメントの保存に失敗しました。", "danger")
    
    return redirect(url_for("task.detail", task_id=task_id))
