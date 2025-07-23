# Day 13: 💬 コミュニケーション強化！コメント機能

---

## 今日のゴール

タスクにコメントを追加できる機能を完成させ、チームメンバー間でのコミュニケーションを可能にする

---

## なぜこれを学ぶのか？

チームで作業をしていると、「進捗はどう？」「ここで詰まってます」「完了しました！」といったやりとりが必要になります。コメント機能により、タスクごとに会話履歴が残り、情報共有が格段に向上します。

**例え話**: 学校の連絡帳のように、タスクごとに「メモ書き」や「やり取り」を残せる機能です。リアルタイムでチームメンバーと情報交換できる大切な機能です。

---

## 実装内容

### 1. コメントモデルの作成

```python
# app/models/comment.py
from datetime import datetime
from sqlalchemy import Integer, Text, DateTime, ForeignKey
from sqlalchemy.orm import mapped_column, relationship

from app import db

class Comment(db.Model):
    """タスクコメントモデル"""
    __tablename__ = 'comment'

    id = mapped_column(Integer, primary_key=True)
    content = mapped_column(Text, nullable=False)
    created_at = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 外部キー
    task_id = mapped_column(Integer, ForeignKey('task.id'), nullable=False)
    user_id = mapped_column(Integer, ForeignKey('user.id'), nullable=False)

    # リレーション
    task = relationship('Task', back_populates='comments')
    user = relationship('User', backref='comments')

    @property
    def created_at_formatted(self):
        """作成日時を日本語形式で返す"""
        return self.created_at.strftime('%Y年%m月%d日 %H:%M')

    @property
    def is_recent(self):
        """最近のコメントかどうか（24時間以内）"""
        from datetime import timedelta
        return datetime.utcnow() - self.created_at < timedelta(hours=24)

    @property
    def content_preview(self):
        """コメント内容のプレビュー（100文字まで）"""
        if len(self.content) <= 100:
            return self.content
        return self.content[:100] + '...'
```

### 2. Task モデルにコメントのリレーションを追加

```python
# app/models/task.py に追加
class Task(db.Model):
    # ... 既存のフィールド ...

    # リレーション（コメント機能用）
    comments = relationship('Comment', back_populates='task',
                          order_by='Comment.created_at.desc()',
                          cascade='all, delete-orphan')

    @property
    def comment_count(self):
        """コメント数を返す"""
        return len(self.comments)

    @property
    def latest_comment(self):
        """最新のコメントを返す"""
        return self.comments[0] if self.comments else None

    @property
    def has_recent_comments(self):
        """最近のコメントがあるかどうか"""
        if not self.comments:
            return False
        return self.latest_comment.is_recent
```

### 3. コメントフォームの作成

```python
# app/forms/comment.py
from flask_wtf import FlaskForm
from wtforms import TextAreaField, HiddenField, SubmitField
from wtforms.validators import DataRequired, Length

class CommentForm(FlaskForm):
    """コメント投稿フォーム"""
    content = TextAreaField(
        'コメント',
        validators=[
            DataRequired(message='コメントを入力してください'),
            Length(min=1, max=1000, message='コメントは1000文字以内で入力してください')
        ],
        render_kw={
            'placeholder': '進捗や質問、アイデアなどを書いてください...',
            'rows': 3,
            'class': 'form-control'
        }
    )

    task_id = HiddenField()
    submit = SubmitField('💬 コメント投稿', render_kw={'class': 'btn btn-primary'})

class QuickCommentForm(FlaskForm):
    """クイックコメントフォーム（よく使うフレーズ用）"""
    content = TextAreaField(
        'コメント',
        validators=[DataRequired()],
        render_kw={
            'rows': 2,
            'class': 'form-control',
            'placeholder': 'クイックコメント...'
        }
    )
    task_id = HiddenField()
    submit = SubmitField('投稿', render_kw={'class': 'btn btn-sm btn-outline-primary'})
```

### 4. コメント管理ルートの実装

```python
# app/routes/comment.py
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user

from app import db
from app.models.comment import Comment
from app.models.task import Task
from app.forms.comment import CommentForm

comment_bp = Blueprint('comment', __name__, url_prefix='/comments')

def can_access_task(task, user):
    """タスクにアクセスできるかチェック"""
    # タスクの作成者、担当者、プロジェクトメンバーかチェック
    if task.created_by == user.id:
        return True
    if task.assigned_to == user.id:
        return True
    if task.project and user in task.project.members:
        return True
    return False

@comment_bp.route('/task/<int:task_id>/add', methods=['POST'])
@login_required
def add_comment(task_id):
    """タスクにコメントを追加"""
    task = Task.query.get_or_404(task_id)

    # アクセス権限チェック
    if not can_access_task(task, current_user):
        flash('❌ このタスクにアクセスする権限がありません', 'error')
        return redirect(url_for('main.home'))

    form = CommentForm()

    if form.validate_on_submit():
        comment = Comment()
        comment.content = form.content.data
        comment.task_id = task_id
        comment.user_id = current_user.id

        db.session.add(comment)
        db.session.commit()

        flash(f'💬 コメントを投稿しました', 'success')

        # AJAX リクエストの場合は JSON を返す
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({
                'success': True,
                'comment': {
                    'id': comment.id,
                    'content': comment.content,
                    'user_name': comment.user.display_name,
                    'created_at': comment.created_at_formatted,
                    'is_recent': comment.is_recent
                }
            })
    else:
        # エラーがある場合
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({
                'success': False,
                'errors': form.errors
            })

        for field, errors in form.errors.items():
            for error in errors:
                flash(f'❌ {error}', 'error')

    return redirect(url_for('task.detail', task_id=task_id))

@comment_bp.route('/<int:comment_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_comment(comment_id):
    """コメントを編集"""
    comment = Comment.query.get_or_404(comment_id)

    # 編集権限チェック（投稿者のみ）
    if comment.user_id != current_user.id:
        flash('❌ 他の人のコメントは編集できません', 'error')
        return redirect(url_for('task.detail', task_id=comment.task_id))

    form = CommentForm(obj=comment)

    if form.validate_on_submit():
        comment.content = form.content.data
        db.session.commit()

        flash('✏️ コメントを更新しました', 'success')
        return redirect(url_for('task.detail', task_id=comment.task_id))

    return render_template('comment/edit.html', form=form, comment=comment)

@comment_bp.route('/<int:comment_id>/delete', methods=['POST'])
@login_required
def delete_comment(comment_id):
    """コメントを削除"""
    comment = Comment.query.get_or_404(comment_id)

    # 削除権限チェック（投稿者のみ）
    if comment.user_id != current_user.id:
        flash('❌ 他の人のコメントは削除できません', 'error')
        return redirect(url_for('task.detail', task_id=comment.task_id))

    task_id = comment.task_id
    db.session.delete(comment)
    db.session.commit()

    flash('🗑️ コメントを削除しました', 'success')
    return redirect(url_for('task.detail', task_id=task_id))
```

### 5. タスク詳細ページにコメント表示を追加

```html
<!-- app/templates/task/detail.html に追加 -->
{% extends "base.html" %} {% block title %}{{ task.title }} - タスク詳細{%
endblock %} {% block content %}
<div class="container">
  <!-- 既存のタスク詳細情報 -->
  <div class="row">
    <div class="col-md-8">
      <!-- タスク基本情報 -->
      <div class="card mb-4">
        <div class="card-header">
          <h3>{{ task.title }}</h3>
        </div>
        <div class="card-body">
          <p>{{ task.description or 'タスクの説明がありません' }}</p>

          <div class="row">
            <div class="col-md-6">
              <strong>ステータス:</strong>
              <span
                class="badge
                                {% if task.status == 'completed' %}bg-success
                                {% elif task.status == 'in_progress' %}bg-warning
                                {% else %}bg-secondary{% endif %}"
              >
                {{ task.status_display }}
              </span>
            </div>
            <div class="col-md-6">
              <strong>優先度:</strong>
              <span
                class="badge
                                {% if task.priority == 'urgent' %}bg-danger
                                {% elif task.priority == 'high' %}bg-warning
                                {% elif task.priority == 'medium' %}bg-info
                                {% else %}bg-success{% endif %}"
              >
                {{ task.priority_display }}
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- コメント一覧 -->
      <div class="card">
        <div class="card-header">
          <h4>💬 コメント ({{ task.comment_count }}件)</h4>
        </div>
        <div class="card-body">
          {% if task.comments %}
          <div id="comments-list">
            {% for comment in task.comments %}
            <div
              class="comment mb-3 p-3 border rounded
                                {% if comment.is_recent %}border-primary bg-light{% endif %}"
            >
              <div class="d-flex justify-content-between align-items-start">
                <div class="flex-grow-1">
                  <div class="comment-header mb-2">
                    <strong>{{ comment.user.display_name }}</strong>
                    <small class="text-muted">
                      {{ comment.created_at_formatted }} {% if comment.is_recent
                      %}
                      <span class="badge bg-primary ms-1">新着</span>
                      {% endif %}
                    </small>
                  </div>
                  <div class="comment-content">
                    {{ comment.content | nl2br | safe }}
                  </div>
                </div>

                {% if comment.user_id == current_user.id %}
                <div class="dropdown">
                  <button
                    class="btn btn-sm btn-outline-secondary dropdown-toggle"
                    data-bs-toggle="dropdown"
                  >
                    ⚙️
                  </button>
                  <ul class="dropdown-menu">
                    <li>
                      <a
                        class="dropdown-item"
                        href="{{ url_for('comment.edit_comment', comment_id=comment.id) }}"
                      >
                        ✏️ 編集
                      </a>
                    </li>
                    <li>
                      <form
                        method="POST"
                        action="{{ url_for('comment.delete_comment', comment_id=comment.id) }}"
                        style="display: inline;"
                      >
                        <button
                          type="submit"
                          class="dropdown-item text-danger"
                          onclick="return confirm('このコメントを削除しますか？')"
                        >
                          🗑️ 削除
                        </button>
                      </form>
                    </li>
                  </ul>
                </div>
                {% endif %}
              </div>
            </div>
            {% endfor %}
          </div>
          {% else %}
          <p class="text-muted text-center">
            まだコメントがありません。最初のコメントを投稿してみましょう！
          </p>
          {% endif %}
        </div>
      </div>

      <!-- コメント投稿フォーム -->
      <div class="card mt-3">
        <div class="card-header">
          <h5>💬 新しいコメントを投稿</h5>
        </div>
        <div class="card-body">
          <form
            method="POST"
            action="{{ url_for('comment.add_comment', task_id=task.id) }}"
            id="comment-form"
          >
            {{ comment_form.hidden_tag() }} {{
            comment_form.task_id(value=task.id) }}

            <div class="mb-3">
              {{ comment_form.content.label(class="form-label") }} {{
              comment_form.content }} {% if comment_form.content.errors %}
              <div class="text-danger">
                {% for error in comment_form.content.errors %}
                <small>{{ error }}</small>
                {% endfor %}
              </div>
              {% endif %}
            </div>

            <!-- よく使うフレーズボタン -->
            <div class="mb-3">
              <small class="text-muted">よく使うフレーズ:</small><br />
              <div class="btn-group-vertical btn-group-sm" role="group">
                <button
                  type="button"
                  class="btn btn-outline-info mb-1"
                  onclick="insertQuickComment('作業を開始しました！')"
                >
                  🚀 作業開始
                </button>
                <button
                  type="button"
                  class="btn btn-outline-warning mb-1"
                  onclick="insertQuickComment('進捗報告: 順調に進んでいます')"
                >
                  📈 進捗報告
                </button>
                <button
                  type="button"
                  class="btn btn-outline-danger mb-1"
                  onclick="insertQuickComment('質問があります。確認をお願いします。')"
                >
                  ❓ 質問
                </button>
                <button
                  type="button"
                  class="btn btn-outline-success mb-1"
                  onclick="insertQuickComment('タスクが完了しました！')"
                >
                  ✅ 完了報告
                </button>
              </div>
            </div>

            <div class="d-grid">
              {{ comment_form.submit(class="btn btn-primary") }}
            </div>
          </form>
        </div>
      </div>
    </div>

    <!-- サイドバー（タスクアクション） -->
    <div class="col-md-4">
      <div class="card">
        <div class="card-header">
          <h5>📝 タスクアクション</h5>
        </div>
        <div class="card-body">
          <div class="d-grid gap-2">
            <a
              href="{{ url_for('task.edit', task_id=task.id) }}"
              class="btn btn-outline-primary"
            >
              ✏️ タスク編集
            </a>

            {% if task.status != 'completed' %}
            <form
              method="POST"
              action="{{ url_for('task.complete', task_id=task.id) }}"
            >
              <button type="submit" class="btn btn-success w-100">
                ✅ 完了にする
              </button>
            </form>
            {% endif %}

            <a
              href="{{ url_for('task.index') }}"
              class="btn btn-outline-secondary"
            >
              ⬅️ タスク一覧に戻る
            </a>
          </div>
        </div>
      </div>

      <!-- タスク統計 -->
      <div class="card mt-3">
        <div class="card-header">
          <h6>📊 このタスクの統計</h6>
        </div>
        <div class="card-body">
          <ul class="list-unstyled">
            <li>💬 コメント数: {{ task.comment_count }}件</li>
            <li>📅 作成日: {{ task.created_at.strftime('%Y年%m月%d日') }}</li>
            {% if task.deadline %}
            <li>⏰ 期限: {{ task.deadline.strftime('%Y年%m月%d日') }}</li>
            {% endif %} {% if task.assigned_to %}
            <li>👤 担当者: {{ task.assignee.display_name }}</li>
            {% endif %}
          </ul>
        </div>
      </div>
    </div>
  </div>
</div>

<script>
  // よく使うフレーズをコメント欄に挿入
  function insertQuickComment(text) {
    const commentTextarea = document.getElementById("content");
    const currentValue = commentTextarea.value;

    if (currentValue.trim() === "") {
      commentTextarea.value = text;
    } else {
      commentTextarea.value = currentValue + "\n\n" + text;
    }

    commentTextarea.focus();
  }

  // フォーム送信時の処理
  document
    .getElementById("comment-form")
    .addEventListener("submit", function (e) {
      const submitBtn = this.querySelector('button[type="submit"]');
      submitBtn.disabled = true;
      submitBtn.innerHTML = "投稿中...";
    });
</script>
{% endblock %}
```

### 6. コメント編集ページの作成

```html
<!-- app/templates/comment/edit.html -->
{% extends "base.html" %} {% block title %}コメント編集{% endblock %} {% block
content %}
<div class="container">
  <div class="row justify-content-center">
    <div class="col-md-8">
      <div class="card">
        <div class="card-header">
          <h3>✏️ コメント編集</h3>
        </div>
        <div class="card-body">
          <form method="POST">
            {{ form.hidden_tag() }}

            <div class="mb-3">
              {{ form.content.label(class="form-label") }} {{ form.content }} {%
              if form.content.errors %}
              <div class="text-danger">
                {% for error in form.content.errors %}
                <small>{{ error }}</small>
                {% endfor %}
              </div>
              {% endif %}
            </div>

            <div class="d-flex gap-2">
              <button type="submit" class="btn btn-primary">✅ 更新</button>
              <a
                href="{{ url_for('task.detail', task_id=comment.task_id) }}"
                class="btn btn-secondary"
              >
                ❌ キャンセル
              </a>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

### 7. Blueprint の登録とフィルターの追加

```python
# app/__init__.py に追加
def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # 拡張機能の初期化
    db.init_app(app)
    migrate.init_app(app, db)
    login.init_app(app)

    # Blueprint の登録
    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.task import task_bp
    from app.routes.project import project_bp
    from app.routes.statistics import statistics_bp
    from app.routes.comment import comment_bp  # 新規追加

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(task_bp)
    app.register_blueprint(project_bp)
    app.register_blueprint(statistics_bp)
    app.register_blueprint(comment_bp)  # 新規追加

    # テンプレートフィルターの追加
    @app.template_filter('nl2br')
    def nl2br(text):
        """改行を<br>タグに変換"""
        if text:
            return text.replace('\n', '<br>')
        return text

    return app
```

---

## ポイント解説

### 1. コメントシステムの設計

タスクに対して複数のコメントが紐づく「1 対多」のリレーション：

```python
# Task : Comment = 1 : 多
comments = relationship('Comment', back_populates='task',
                      order_by='Comment.created_at.desc()')
```

**例え話**: 1 つの記事に対して複数のコメントが付く、ブログのコメント機能と同じです。

### 2. アクセス権限の管理

コメントを投稿・編集・削除できるユーザーを制限：

```python
def can_access_task(task, user):
    # タスクの作成者、担当者、プロジェクトメンバーのみ
    return (task.created_by == user.id or
            task.assigned_to == user.id or
            user in task.project.members)
```

**例え話**: 会員制クラブのように、関係者以外は入れないセキュリティシステムです。

### 3. よく使うフレーズ機能

チームでよく使われるコメントをボタン一つで入力：

```javascript
function insertQuickComment(text) {
  const commentTextarea = document.getElementById("content");
  commentTextarea.value = text;
}
```

**例え話**: LINE の「定型文」や「スタンプ」のように、よく使う言葉を簡単に送れる機能です。

---

## 今日の成果

以下の手順で動作確認をしてください：

### 動作確認手順

1. **データベースマイグレーション**

   ```bash
   flask db migrate -m "Add comment model"
   flask db upgrade
   ```

2. **サーバーを起動**

   ```bash
   task run
   ```

3. **コメント機能を試す**

   - タスク詳細ページにアクセス
   - コメント投稿フォームからコメントを投稿
   - よく使うフレーズボタンを試す
   - 投稿したコメントの編集・削除を試す

4. **チームメンバーとしてテスト**
   - 別のユーザーでログイン
   - 同じタスクにコメント投稿
   - コメントの表示・編集権限を確認

### 期待される結果

- ✅ コメントが正常に投稿される
- ✅ コメント一覧が時系列で表示される
- ✅ 最近のコメントに「新着」バッジが表示される
- ✅ 自分のコメントのみ編集・削除できる
- ✅ よく使うフレーズボタンが機能する
- ✅ 権限のないユーザーはコメントできない

---

## 発展アイデア

### 今後実装できる機能

1. **リアルタイム更新**: WebSocket で新しいコメントを自動表示
2. **メンション機能**: @ユーザー名 で特定の人に通知
3. **ファイル添付**: コメントに画像やファイルを添付
4. **絵文字リアクション**: いいね！やサムズアップでクイック反応

---

## まとめ

- コメントシステムによるチーム内コミュニケーション機能を実装した
- アクセス権限管理でセキュリティを確保した
- よく使うフレーズでユーザビリティを向上させた
- リアルタイムな情報共有の基盤を構築した

**明日予告**: モバイル対応を実装して、スマホからも快適にタスク管理できるようにします！
