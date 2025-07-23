# Day 13: 💬 「メモを残そう！」コメント機能

---

## 今日のゴール

タスクにコメント機能を追加し、チームメンバー間で情報共有ができるコミュニケーション機能を実現する

---

## なぜこれを学ぶのか？

チーム作業では「このタスクの進捗はどう？」「ここでつまづいてます」「完了しました！」といったコミュニケーションが重要です。コメント機能により、タスクごとに情報を記録・共有でき、効率的なチームワークが実現できます。

**例え話**: 学校の課題で「連絡ノート」を使うように、タスクに関する情報をメンバー全員で共有できる仕組みを作ります。

---

## 実装内容

### 1. コメントモデルの作成

```python
# app/models/comment.py
"""
Day 13: コメントモデル

【初心者向け解説】
このファイルでは、タスクに対するコメント機能を定義します。

コメント = タスクに対する「一言メモ」や「進捗報告」
例：「このタスク、明日までに完了予定です！」
"""

from datetime import datetime
from sqlalchemy import Integer, Text, DateTime, ForeignKey
from sqlalchemy.orm import mapped_column, relationship

from app import db


class Comment(db.Model):
    """コメントモデル - タスクに対するコメント"""
    
    # テーブル名
    __tablename__ = 'comments'
    
    # === 基本情報 ===
    id = mapped_column(Integer, primary_key=True)
    content = mapped_column(Text, nullable=False, comment='コメント内容')
    
    # === 関連情報 ===
    task_id = mapped_column(
        Integer, ForeignKey('task.id'), nullable=False, comment='タスクID'
    )
    user_id = mapped_column(
        Integer, ForeignKey('user.id'), nullable=False, comment='投稿者ID'
    )
    
    # === 日時情報 ===
    created_at = mapped_column(
        DateTime, default=datetime.now, nullable=False, comment='作成日時'
    )
    updated_at = mapped_column(
        DateTime, default=datetime.now, onupdate=datetime.now,
        nullable=False, comment='更新日時'
    )
    
    # === リレーション ===
    task = relationship('Task', back_populates='comments')
    user = relationship('User', backref='comments')
    
    def __repr__(self):
        return f'<Comment {self.id}: {self.content[:30]}...>'
    
    @property
    def content_preview(self):
        """コメント内容のプレビュー（50文字まで）"""
        if len(self.content) <= 50:
            return self.content
        return self.content[:50] + '...'
    
    @property
    def is_recent(self):
        """最近のコメントかどうか（24時間以内）"""
        from datetime import timedelta
        return datetime.now() - self.created_at <= timedelta(hours=24)
    
    def can_edit(self, user):
        """編集権限があるかチェック"""
        # 投稿者本人または管理者のみ編集可能
        return self.user_id == user.id or user.is_admin
    
    def can_delete(self, user):
        """削除権限があるかチェック"""
        # 投稿者本人、タスク作成者、または管理者のみ削除可能
        return (
            self.user_id == user.id or
            self.task.created_by == user.id or
            user.is_admin
        )
```

### 2. コメント用フォームの作成

```python
# app/forms/comment.py
"""
コメント機能用のフォーム

【初心者向け解説】
このファイルでは、コメントを投稿するためのフォームを定義します。

フォーム = ユーザーが情報を入力するための「入力欄」
例：コメント内容を入力するテキストエリア
"""

from flask_wtf import FlaskForm
from wtforms import TextAreaField, SubmitField, HiddenField
from wtforms.validators import DataRequired, Length


class CommentForm(FlaskForm):
    """コメント投稿フォーム"""
    
    task_id = HiddenField('タスクID')
    
    content = TextAreaField(
        'コメント',
        validators=[
            DataRequired(message='コメントを入力してください'),
            Length(min=1, max=1000, message='コメントは1000文字以内で入力してください')
        ],
        render_kw={
            'rows': 4,
            'placeholder': 'コメントを入力してください...\n\n例：\n・進捗報告\n・質問や相談\n・完了報告\n・参考情報'
        }
    )
    
    submit = SubmitField('💬 コメント投稿')


class CommentEditForm(FlaskForm):
    """コメント編集フォーム"""
    
    content = TextAreaField(
        'コメント',
        validators=[
            DataRequired(message='コメントを入力してください'),
            Length(min=1, max=1000, message='コメントは1000文字以内で入力してください')
        ],
        render_kw={'rows': 4}
    )
    
    submit = SubmitField('✅ 更新')
```

### 3. コメント機能のルート実装

```python
# app/routes/comment.py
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
```

### 4. タスク詳細ページのコメント表示

```html
<!-- app/templates/task/detail.html にコメント表示部分を追加 -->

<!-- 既存のコメント一覧 -->
{% if task.comments %}
<div class="comment-list mb-4">
  {% for comment in task.comments %}
  <div class="comment-item border-bottom pb-3 mb-3">
    <div class="d-flex justify-content-between align-items-start mb-2">
      <div class="d-flex align-items-center">
        <i class="fas fa-user-circle me-2 text-muted"></i>
        <strong>{{ comment.user.name }}</strong>
        <small class="text-muted ms-2">
          {{ comment.created_at.strftime('%Y-%m-%d %H:%M') }}
        </small>
      </div>
      
      <!-- コメント編集・削除ボタン -->
      {% if comment.user_id == current_user.id or current_user.is_admin %}
      <div class="btn-group btn-group-sm" role="group">
        <a href="{{ url_for('comment.edit_comment', comment_id=comment.id) }}" 
           class="btn btn-outline-secondary btn-sm" title="編集">
          <i class="fas fa-edit"></i>
        </a>
        <form method="post" action="{{ url_for('comment.delete_comment', comment_id=comment.id) }}" 
              class="d-inline" 
              onsubmit="return confirm('本当にこのコメントを削除しますか？')">
          <input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />
          <button type="submit" class="btn btn-outline-danger btn-sm" title="削除">
            <i class="fas fa-trash"></i>
          </button>
        </form>
      </div>
      {% endif %}
    </div>
    <div class="comment-content">
      {{ comment.content|nl2br|safe }}
    </div>
  </div>
  {% endfor %}
</div>
{% else %}
<p class="text-muted mb-4">まだコメントはありません。</p>
{% endif %}

<!-- コメント投稿フォーム -->
<form action="{{ url_for('comment.add_comment') }}" method="post" class="comment-form">
  <input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />
  <input type="hidden" name="task_id" value="{{ task.id }}" />
  
  <div class="mb-3">
    <label for="content" class="form-label">コメント</label>
    <textarea name="content" id="content" class="form-control" rows="4" 
              placeholder="コメントを入力..."></textarea>
  </div>
  
  <button type="submit" class="btn btn-primary">
    <i class="fas fa-comment"></i> コメント投稿
  </button>
</form>
```

---

## ポイント解説

### 1. コメント機能の設計思想

**例え話**: LINEグループのメッセージのように、タスクごとにメンバーが自由にコメントできる

```python
# コメントの権限管理
def can_edit(self, user):
    # 投稿者本人または管理者のみ編集可能
    return self.user_id == user.id or user.is_admin

def can_delete(self, user):
    # 投稿者本人、タスク作成者、または管理者のみ削除可能
    return (
        self.user_id == user.id or
        self.task.created_by == user.id or
        user.is_admin
    )
```

### 2. リアルタイム性の考慮

- **タイムスタンプ表示**: いつコメントされたかが一目でわかる
- **最新順表示**: 新しいコメントが上に表示される
- **編集履歴**: 編集日時も記録される

### 3. ユーザビリティの工夫

- **プレースホルダー**: 何を書けばいいかヒントを表示
- **確認ダイアログ**: 削除時に確認メッセージ
- **権限別表示**: 編集・削除ボタンは権限がある人にのみ表示

---

## 確認とテスト

### 1. 基本機能の確認

1. タスク詳細ページでコメント投稿
2. コメント一覧の表示
3. コメントの編集
4. コメントの削除

### 2. 権限管理の確認

- 投稿者のみが編集・削除ボタンを表示
- プロジェクトメンバーのみがコメント投稿可能
- 権限のないユーザーはエラーメッセージ表示

---

## 今日の達成感

🎉 **チームコミュニケーション機能が完成！**

今日あなたが身につけたスキル：

- データベースリレーションシップの実装
- 権限管理システムの設計
- フォームバリデーションの活用
- ユーザビリティを考慮したUI設計

**実用性**: ★★★★☆ - 実際のチーム作業で欠かせない機能！

**明日への期待**: 明日はスマホ対応機能を追加して、どこでも使えるアプリにパワーアップします！

---

## 活用のアイデア

### 初級者向け
1. **絵文字の活用**: コメントに絵文字を使って親しみやすく
2. **定型文の準備**: よく使うコメントをテンプレート化
3. **コメント数の表示**: タスク一覧でコメント数を表示

### 中級者向け
1. **メンション機能**: @ユーザー名で特定の人に通知
2. **コメント検索**: コメント内容も検索対象に
3. **ファイル添付**: コメントにファイルを添付

### 上級者向け
1. **リアルタイム更新**: WebSocketでリアルタイムコメント
2. **コメント通知**: 新しいコメントの通知機能
3. **コメント分析**: よく使われる単語の分析

---

## 次のステップ

**Day 14**: 📱 「どこでも使える！」スマホ対応

- レスポンシブデザインの実装
- タッチ操作の最適化
- モバイルファーストUI
- PWA（Progressive Web App）の基礎
