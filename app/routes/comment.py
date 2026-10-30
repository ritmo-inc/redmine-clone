"""
Day 13: コメント機能のルート

【解説】
このファイルでは、コメント機能のURL（ルート）を定義します。

ルート = ユーザーがアクセスするページのアドレス
例：/comments/add → コメント追加ページ
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app import db
from app.forms.comment import CommentEditForm, CommentForm
from app.models.comment import Comment
from app.models.task import Task

comment_bp = Blueprint("comment", __name__, url_prefix="/comments")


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

        # アクセス権限チェック（タスク詳細と同じく、管理者かプロジェクトメンバー）
        if not (current_user.is_admin or task.project.is_member(current_user)):
            flash("❌ このタスクにコメントする権限がありません", "error")
            return redirect(url_for("task.detail", task_id=task.id))

        # コメントの作成
        comment = Comment()
        comment.content = form.content.data
        comment.task_id = task.id
        comment.user_id = current_user.id

        db.session.add(comment)
        db.session.commit()

        flash("💬 コメントを投稿しました！", "success")
        return redirect(url_for("task.detail", task_id=task.id))

    # バリデーションエラーの場合
    for field, errors in form.errors.items():
        for error in errors:
            flash(f"❌ {error}", "error")

    # エラーがある場合はタスク詳細ページに戻る
    task_id = request.form.get("task_id", type=int)
    if task_id:
        return redirect(url_for("task.detail", task_id=task_id))

    return redirect(url_for("task.list_tasks"))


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
        flash("❌ このコメントを編集する権限がありません", "error")
        return redirect(url_for("task.detail", task_id=comment.task_id))

    form = CommentEditForm(obj=comment)

    if form.validate_on_submit():
        comment.content = form.content.data
        db.session.commit()

        flash("✅ コメントを更新しました！", "success")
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
        flash("❌ このコメントを削除する権限がありません", "error")
        return redirect(url_for("task.detail", task_id=comment.task_id))

    task_id = comment.task_id

    db.session.delete(comment)
    db.session.commit()

    flash("🗑️ コメントを削除しました", "success")
    return redirect(url_for("task.detail", task_id=task_id))
