---
marp: true
theme: default
class:
  - lead
  - invert

style: |
  .comment-hero {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin: 20px 0;
    text-align: center;
    box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
  }
  .concept-box {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    color: white;
    padding: 20px;
    border-radius: 12px;
    margin: 20px 0;
    box-shadow: 0 8px 25px rgba(240, 147, 251, 0.25);
  }
  .example-box {
    background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
    color: white;
    padding: 15px;
    border-radius: 8px;
    margin: 15px 0;
    box-shadow: 0 6px 20px rgba(67, 233, 123, 0.2);
  }
  .checkpoint {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
    color: white;
    padding: 15px;
    border-radius: 8px;
    margin: 15px 0;
    box-shadow: 0 6px 20px rgba(79, 172, 254, 0.2);
  }
  .code-elegant {
    background: linear-gradient(135deg, #2d3748 0%, #1a1a1a 100%);
    color: #f7fafc;
    padding: 20px;
    border-radius: 10px;
    margin: 15px 0;
    border-left: 4px solid #667eea;
  }
---

# Day 13: 💬 コメント機能

<div class="comment-hero">

## 今日学ぶこと 🎯

**タスクにコメント機能を追加して、チームでの情報共有と進捗報告ができるようにする**

リアルタイムなコミュニケーションで、チーム協業を次のレベルへ！

---

### 📊 実装ステップ一覧

| パート | 内容 | ステップ数 | 所要時間 |
|--------|------|-----------|----------|
| **Part 1** | コメントモデル設計 | 2ステップ | 20分 |
| **Part 2** | データベース設定 | 2ステップ | 15分 |
| **Part 3** | コメントフォーム作成 | 2ステップ | 20分 |
| **Part 4** | コメント表示機能 | 3ステップ | 25分 |
| **Part 5** | 編集・削除機能 | 3ステップ | 30分 |
| **Part 6** | 権限制御 | 2ステップ | 15分 |
| **合計** | - | **14ステップ** | **約125分** |

---

### 💬 コメント機能概要

| 機能名 | 用途 | 実装方法 | 権限制御 |
|--------|------|----------|----------|
| **コメント投稿** | 情報共有・進捗報告 | フォーム投稿 | ログインユーザー |
| **コメント表示** | 履歴確認 | 時系列表示 | 全ユーザー閲覧可 |
| **コメント編集** | 内容修正 | インライン編集 | 投稿者のみ |
| **コメント削除** | 不要コメント除去 | 削除確認付き | 投稿者のみ |

---

### 🔗 データベース設計

| テーブル項目 | データ型 | 用途 | 備考 |
|-------------|----------|------|------|
| **id** | Integer (PK) | 一意識別子 | 自動採番 |
| **content** | Text | コメント内容 | 1000文字制限 |
| **task_id** | Integer (FK) | 対象タスク | taskテーブル参照 |
| **user_id** | Integer (FK) | 投稿者 | userテーブル参照 |
| **created_at** | DateTime | 作成日時 | 自動設定 |
| **updated_at** | DateTime | 更新日時 | 編集時更新 |

---

### 🛡️ セキュリティ・権限管理

| セキュリティ項目 | 実装方法 | 対象機能 |
|-----------------|----------|----------|
| **投稿者チェック** | current_user.id == comment.user_id | 編集・削除 |
| **入力検証** | WTForms validation | フォーム投稿 |
| **CSRF保護** | Flask-WTF | 全フォーム |
| **XSS対策** | HTMLエスケープ | 表示処理 |

</div>

---

## なぜこれを学ぶのか？ 🤔

<div class="concept-box">

**💬 コミュニケーションの重要性**

チーム開発では**情報共有**が成功の鍵！

- 📝 作業状況の報告と共有
- ❓ 質問や相談の記録
- 📋 意思決定の履歴保存
- ⚡ 非同期コミュニケーションの実現

**例え話**: まるでタスクの「連絡ノート」！
チームメンバーが気軽にメッセージを残して、情報を共有できる仕組みです。

</div>

---

## 実装内容 🛠️

### ステップ 1: コメントモデルの設計

<div class="code-elegant">

タスクに紐づくコメントシステムを構築します。

```python
# app/models/comment.py
from app import db
from datetime import datetime

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    # コメント内容
    content = db.Column(db.Text, nullable=False)

    # 関連情報
    task_id = db.Column(db.Integer, db.ForeignKey('task.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    # メタ情報
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # リレーション
    task = db.relationship('Task', backref=db.backref('comments', lazy='dynamic', order_by='Comment.created_at'))
    user = db.relationship('User', backref='comments')

    @property
    def formatted_created_at(self):
        """作成日時を読みやすい形式で返す"""
        return self.created_at.strftime('%Y年%m月%d日 %H:%M')

    @property
    def is_recent(self):
        """最近（24時間以内）の投稿かどうか"""
        return (datetime.utcnow() - self.created_at).total_seconds() < 86400

    def __repr__(self):
        return f'<Comment {self.id}: {self.content[:50]}...>'
```

---

<div class="concept-box">

**🔗 一対多のリレーション設計**

**コメントシステムの設計ポイント**:

- 1 つのタスクに複数のコメント（一対多）
- 1 人のユーザーが複数のコメント投稿
- 時系列順でのコメント表示
- 編集・削除権限の管理

</div>

---

### ステップ 2: Task モデルの拡張

タスクにコメント関連の機能を追加します。

```python
# app/models/task.py に追加

class Task(db.Model):
    # ... 既存のフィールド ...

    @property
    def comments_count(self):
        """コメント数を返す"""
        return self.comments.count()

    @property
    def latest_comment(self):
        """最新のコメントを返す"""
        return self.comments.order_by(Comment.created_at.desc()).first()

    @property
    def recent_activity(self):
        """最近の活動（コメント含む）があるかどうか"""
        if self.latest_comment:
            return self.latest_comment.is_recent
        return False
```

---

### ステップ 3: データベースマイグレーション

```bash
# マイグレーションファイル作成
task db-migrate "Add comment model"
```

```python
# migrations/versions/xxx_add_comment_model.py
def upgrade():
    # commentテーブルを作成
    op.create_table('comment',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('task_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['task_id'], ['task.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

def downgrade():
    op.drop_table('comment')
```

---

### ステップ 4: コメントフォーム

```python
# app/forms/comment.py
from flask_wtf import FlaskForm
from wtforms import TextAreaField, HiddenField, SubmitField
from wtforms.validators import DataRequired, Length

class CommentForm(FlaskForm):
    task_id = HiddenField('タスクID', validators=[DataRequired()])
    content = TextAreaField('コメント',
                          validators=[DataRequired(message='コメントを入力してください'),
                                    Length(max=1000, message='コメントは1000文字以内で入力してください')])
    submit = SubmitField('コメントを投稿')

class EditCommentForm(FlaskForm):
    content = TextAreaField('コメント',
                          validators=[DataRequired(message='コメントを入力してください'),
                                    Length(max=1000, message='コメントは1000文字以内で入力してください')])
    submit = SubmitField('コメントを更新')
```

---

<div class="example-box">

**💡 理解しやすい例え**

コメント機能は**学校の連絡帳**と同じです！

- 「活動記録」= タスクの進捗コメント
- 「引き継ぎ事項」= 次の人への情報共有
- 「相談事項」= 問題や懸念事項の報告

チームメンバー間で情報共有する感覚です！

</div>

---

### ステップ 5: コメントルートの実装

```python
# app/routes/comment.py
from flask import Blueprint, render_template, flash, redirect, url_for, request, abort
from flask_login import login_required, current_user
from app import db
from app.models.comment import Comment
from app.models.task import Task
from app.forms.comment import CommentForm, EditCommentForm

comment_bp = Blueprint('comment', __name__, url_prefix='/comment')

@comment_bp.route('/add/<int:task_id>', methods=['POST'])
@login_required
def add(task_id):
    """コメントを追加"""
    task = Task.query.get_or_404(task_id)
    form = CommentForm()

    if form.validate_on_submit():
        comment = Comment(
            content=form.content.data,
            task_id=task_id,
            user_id=current_user.id
        )

        db.session.add(comment)
        db.session.commit()

        flash('コメントを投稿しました！', 'success')
        return redirect(url_for('task.detail', id=task_id))

    # フォームエラーがある場合
    for field, errors in form.errors.items():
        for error in errors:
            flash(f'エラー: {error}', 'danger')

    return redirect(url_for('task.detail', id=task_id))

@comment_bp.route('/edit/<int:comment_id>', methods=['GET', 'POST'])
@login_required
def edit(comment_id):
    """コメントを編集"""
    comment = Comment.query.get_or_404(comment_id)

    # 投稿者本人または管理者のみ編集可能
    if comment.user_id != current_user.id:
        flash('他のユーザーのコメントは編集できません', 'danger')
        return redirect(url_for('task.detail', id=comment.task_id))

    form = EditCommentForm(obj=comment)

    if form.validate_on_submit():
        comment.content = form.content.data
        comment.updated_at = datetime.utcnow()

        db.session.commit()

        flash('コメントを更新しました！', 'success')
        return redirect(url_for('task.detail', id=comment.task_id))

    return render_template('comment/edit.html', form=form, comment=comment)

@comment_bp.route('/delete/<int:comment_id>', methods=['POST'])
@login_required
def delete(comment_id):
    """コメントを削除"""
    comment = Comment.query.get_or_404(comment_id)

    # 投稿者本人または管理者のみ削除可能
    if comment.user_id != current_user.id:
        flash('他のユーザーのコメントは削除できません', 'danger')
        return redirect(url_for('task.detail', id=comment.task_id))

    task_id = comment.task_id
    db.session.delete(comment)
    db.session.commit()

    flash('コメントを削除しました', 'info')
    return redirect(url_for('task.detail', id=task_id))
```

---

### ステップ 6: タスク詳細でのコメント表示

タスク詳細ページにコメントセクションを追加します。

```html
<!-- app/templates/task/detail.html の末尾に追加 -->
<div class="row mt-4">
  <div class="col-12">
    <div class="card">
      <div class="card-header">
        <h5 class="mb-0">
          <i class="fas fa-comments"></i> コメント {% if task.comments_count > 0
          %}
          <span class="badge bg-primary ms-2">{{ task.comments_count }}</span>
          {% endif %}
        </h5>
      </div>
      <div class="card-body">
        <!-- コメント投稿フォーム -->
        <form
          method="POST"
          action="{{ url_for('comment.add', task_id=task.id) }}"
          class="mb-4"
        >
          {{ comment_form.hidden_tag() }}
          <div class="mb-3">
            {{ comment_form.content.label(class="form-label") }} {{
            comment_form.content(class="form-control", rows="3",
            placeholder="コメントを入力してください...") }}
          </div>
          <div class="text-end">
            {{ comment_form.submit(class="btn btn-primary") }}
          </div>
        </form>

        <!-- コメント一覧 -->
        {% if task.comments.count() > 0 %}
        <hr />
        <div class="comments-list">
          {% for comment in task.comments.order_by(Comment.created_at.desc()) %}
          <div
            class="comment-item mb-3 p-3 {% if comment.is_recent %}bg-light{% endif %} rounded"
          >
            <div class="d-flex justify-content-between align-items-start mb-2">
              <div class="d-flex align-items-center">
                <strong class="me-2">{{ comment.user.username }}</strong>
                {% if comment.is_recent %}
                <span class="badge bg-success me-2">NEW</span>
                {% endif %}
                <small class="text-muted"
                  >{{ comment.formatted_created_at }}</small
                >
                {% if comment.updated_at > comment.created_at %}
                <small class="text-muted ms-2">(編集済み)</small>
                {% endif %}
              </div>

              {% if comment.user_id == current_user.id %}
              <div class="dropdown">
                <button
                  class="btn btn-sm btn-outline-secondary dropdown-toggle"
                  type="button"
                  data-bs-toggle="dropdown"
                >
                  <i class="fas fa-ellipsis-h"></i>
                </button>
                <ul class="dropdown-menu">
                  <li>
                    <a
                      class="dropdown-item"
                      href="{{ url_for('comment.edit', comment_id=comment.id) }}"
                    >
                      <i class="fas fa-edit me-2"></i>編集
                    </a>
                  </li>
                  <li>
                    <form
                      method="POST"
                      action="{{ url_for('comment.delete', comment_id=comment.id) }}"
                      class="d-inline"
                    >
                      <button
                        type="submit"
                        class="dropdown-item text-danger"
                        onclick="return confirm('このコメントを削除しますか？')"
                      >
                        <i class="fas fa-trash me-2"></i>削除
                      </button>
                    </form>
                  </li>
                </ul>
              </div>
              {% endif %}
            </div>
            <div class="comment-content">
              {{ comment.content | nl2br | safe }}
            </div>
          </div>
          {% endfor %}
        </div>
        {% else %}
        <div class="text-center text-muted py-4">
          <i class="fas fa-comment-slash fa-2x mb-2"></i>
          <p>まだコメントがありません</p>
          <small>最初のコメントを投稿してみましょう！</small>
        </div>
        {% endif %}
      </div>
    </div>
  </div>
</div>
```

---

### ステップ 7: コメント編集テンプレート

```html
<!-- app/templates/comment/edit.html -->
{% extends "base.html" %} {% block content %}
<div class="container mt-4">
  <div class="row justify-content-center">
    <div class="col-md-8">
      <div class="card">
        <div class="card-header">
          <h4>コメントの編集</h4>
          <p class="mb-0 text-muted">{{ comment.task.title }}</p>
        </div>
        <div class="card-body">
          <form method="POST">
            {{ form.hidden_tag() }}

            <div class="mb-3">
              {{ form.content.label(class="form-label") }} {{
              form.content(class="form-control", rows="5") }} {% if
              form.content.errors %}
              <div class="text-danger mt-1">
                {% for error in form.content.errors %} {{ error }} {% endfor %}
              </div>
              {% endif %}
            </div>

            <div class="d-flex gap-2">
              {{ form.submit(class="btn btn-primary") }}
              <a
                href="{{ url_for('task.detail', id=comment.task_id) }}"
                class="btn btn-outline-secondary"
                >キャンセル</a
              >
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

---

### ステップ 8: タスク一覧でのコメント表示

タスク一覧でコメント数を表示します。

```html
<!-- app/templates/task/list.html のタスクカードに追加 -->
<div class="card-footer bg-light">
  <div class="d-flex justify-content-between align-items-center">
    <div class="btn-group" role="group">
      <a
        href="{{ url_for('task.detail', id=task.id) }}"
        class="btn btn-sm btn-outline-info"
        >詳細</a
      >
      <a
        href="{{ url_for('task.edit', id=task.id) }}"
        class="btn btn-sm btn-outline-primary"
        >編集</a
      >
    </div>

    <div class="d-flex align-items-center text-muted small">
      {% if task.comments_count > 0 %}
      <span class="me-3">
        <i class="fas fa-comments"></i> {{ task.comments_count }} {% if
        task.recent_activity %}
        <span class="badge bg-success ms-1">NEW</span>
        {% endif %}
      </span>
      {% endif %} {% if task.total_work_minutes > 0 %}
      <span>
        <i class="fas fa-clock"></i> {{ task.formatted_total_work_time }}
      </span>
      {% endif %}
    </div>
  </div>
</div>
```

---

### ステップ 9: Jinja2 フィルターの追加

改行を正しく表示するためのフィルターを追加します。

```python
# app/__init__.py に追加
from markupsafe import Markup
import re

def create_app():
    # ... 既存のコード ...

    @app.template_filter('nl2br')
    def nl2br_filter(text):
        """改行文字を<br>タグに変換"""
        if not text:
            return text
        # HTMLエスケープしてから改行を<br>に変換
        escaped = str(text).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        return Markup(escaped.replace('\n', '<br>'))

    return app
```

---

### ステップ 10: ルートの更新（タスク詳細）

タスク詳細ページでコメントフォームを渡すようにします。

```python
# app/routes/task.py のdetail関数を更新
from app.forms.comment import CommentForm

@task_bp.route('/detail/<int:id>')
@login_required
def detail(id):
    task = Task.query.get_or_404(id)

    # コメント投稿フォーム
    comment_form = CommentForm()
    comment_form.task_id.data = id

    return render_template('task/detail.html',
                         task=task,
                         comment_form=comment_form)
```

---

## ポイント解説

<div class="concept-box">

**💬 コメントシステムの設計ポイント**

1. **時系列管理**: created_at, updated_at で履歴管理
2. **権限制御**: 投稿者のみ編集・削除可能
3. **リアルタイム感**: 最新コメントの NEW バッジ
4. **使いやすさ**: ドロップダウンメニューで操作簡素化

</div>

---

<div class="checkpoint">

**✅ 動作確認のチェックポイント**

1. タスク詳細でコメントを投稿できるか
2. コメントの編集・削除が正しく動作するか
3. 他のユーザーのコメントを編集できないか
4. タスク一覧でコメント数が表示されるか

</div>

---

## 今日の成果確認

このステップで学んだ機能の動作確認：

| 確認項目 | URL | 期待する動作 |
|---------|-----|-------------|
| **コメント投稿** | http://localhost:5000/task/detail/1 | コメント投稿ができる |
| **コメント表示** | タスク詳細ページ | 投稿したコメントが時系列で表示される |
| **編集・削除** | 自分のコメント | 編集・削除ボタンが表示され正常動作する |
| **コメント数表示** | タスク一覧ページ | コメント数バッジが表示される |
| **権限制御** | 他人のコメント | 編集・削除ボタンが表示されない |

**実行コマンド:**
```bash
# データベースマイグレーション実行
task db-upgrade

# サーバー起動
task run
```

---

## まとめ

- **データモデル**: コメントの一対多リレーション設計
- **権限管理**: 投稿者のみの編集・削除権限
- **UI/UX**: 直感的なコメント投稿と管理インターフェース
- **情報共有**: チームでの非同期コミュニケーション基盤

**明日**: 一括操作機能で複数タスクを効率的に管理！

---

**💬 コメント機能完成！チームでの情報共有がスムーズになりました！**
