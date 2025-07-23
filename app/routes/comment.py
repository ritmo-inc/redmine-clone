"""
Day 13: コメント機能のルート

【初心者向け解説】
このファイルでは、コメント機能のURL（ルート）を定義します。

ルート = ユーザーがアクセスするページのアドレス
例：/comments/add → コメント追加ページ
"""

from datetime import datetime, timedelta
from flask import (
    Blueprint, render_template, redirect, url_for, flash,
    request, jsonify
)
from flask_login import login_required, current_user
from sqlalchemy import and_

from app import db
from app.models.comment import Comment
from app.models.task import Task
from app.forms.comment import CommentForm, CommentEditForm

comment_bp = Blueprint('comment', __name__, url_prefix='/comments')


@comment_bp.route('/add', methods=['POST'])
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
            flash('❌ このタスクにコメントする権限がありません', 'error')
            return redirect(url_for('task.detail', task_id=task.id))
        
        # コメントの作成
        comment = Comment()
        comment.content = form.content.data
        comment.task_id = task.id
        comment.user_id = current_user.id
        
        db.session.add(comment)
        db.session.commit()
        
        flash('💬 コメントを投稿しました！', 'success')
        return redirect(url_for('task.detail', task_id=task.id))
    
    # バリデーションエラーの場合
    for field, errors in form.errors.items():
        for error in errors:
            flash(f'❌ {error}', 'error')
    
    # エラーがある場合はタスク詳細ページに戻る
    task_id = request.form.get('task_id', request.referrer)
    if task_id:
        return redirect(url_for('task.detail', task_id=task_id))
    
    return redirect(url_for('task.index'))


@comment_bp.route('/<int:comment_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_comment(comment_id):
    """
    Day 13: コメントの編集
    
    投稿済みのコメントを編集する機能
    """
    comment = db.get_or_404(Comment, comment_id)
    
    # 編集権限チェック
    if not comment.can_edit(current_user):
        flash('❌ このコメントを編集する権限がありません', 'error')
        return redirect(url_for('task.detail', task_id=comment.task_id))
    
    form = CommentEditForm(obj=comment)
    
    if form.validate_on_submit():
        comment.content = form.content.data
        db.session.commit()
        
        flash('✅ コメントを更新しました！', 'success')
        return redirect(url_for('task.detail', task_id=comment.task_id))
    
    return render_template(
        'comment/edit.html',
        form=form,
        comment=comment
    )


@comment_bp.route('/<int:comment_id>/delete', methods=['POST'])
@login_required
def delete_comment(comment_id):
    """
    Day 13: コメントの削除
    
    不要になったコメントを削除する機能
    """
    comment = db.get_or_404(Comment, comment_id)
    
    # 削除権限チェック
    if not comment.can_delete(current_user):
        flash('❌ このコメントを削除する権限がありません', 'error')
        return redirect(url_for('task.detail', task_id=comment.task_id))
    
    task_id = comment.task_id
    
    db.session.delete(comment)
    db.session.commit()
    
    flash('🗑️ コメントを削除しました', 'success')
    return redirect(url_for('task.detail', task_id=task_id))


@comment_bp.route('/api/recent')
@login_required
def api_recent_comments():
    """
    Day 13: 最近のコメントAPI
    
    ダッシュボード用の最近のコメント取得
    """
    # 自分が参加しているプロジェクトのタスクのコメントのみ
    comments = Comment.query.join(Task).join(
        Task.project
    ).filter(
        and_(
            Task.project.has(lambda p: p.is_member(current_user)),
            Comment.created_at >= datetime.now() - timedelta(days=7)
        )
    ).order_by(Comment.created_at.desc()).limit(10).all()
    
    comment_data = []
    for comment in comments:
        comment_data.append({
            'id': comment.id,
            'content': comment.content_preview,
            'user_name': comment.user.name,
            'task_title': comment.task.title,
            'task_id': comment.task_id,
            'created_at': comment.created_at.strftime('%Y-%m-%d %H:%M'),
            'is_recent': comment.is_recent
        })
    
    return jsonify({
        'comments': comment_data,
        'total': len(comment_data)
    })


@comment_bp.route('/<int:task_id>/quick', methods=['POST'])
@login_required
def quick_comment(task_id):
    """
    Day 13: クイックコメント
    
    タスク一覧からの簡易コメント投稿
    """
    task = db.get_or_404(Task, task_id)
    
    # アクセス権限チェック
    if not task.project.is_member(current_user):
        return jsonify({'error': 'コメントする権限がありません'}), 403
    
    if not request.json:
        return jsonify({'error': 'Invalid request'}), 400
        
    content = request.json.get('content', '').strip()
    
    if not content:
        return jsonify({'error': 'コメント内容を入力してください'}), 400
    
    if len(content) > 500:
        return jsonify({'error': 'コメントは500文字以内で入力してください'}), 400
    
    # コメントの作成
    comment = Comment()
    comment.content = content
    comment.task_id = task.id
    comment.user_id = current_user.id
    
    db.session.add(comment)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'コメントを投稿しました',
        'comment': {
            'id': comment.id,
            'content': comment.content,
            'user_name': comment.user.name,
            'created_at': comment.created_at.strftime('%Y-%m-%d %H:%M')
        }
    })
