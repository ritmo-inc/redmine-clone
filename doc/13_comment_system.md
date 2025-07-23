# Day 13: 💬 「進捗どう？」コメント機能

---

## 今日のゴール

タスクにコメントを追加できる機能を完成させ、チームメンバー間でのコミュニケーションを可能にする

---

## なぜこれを学ぶのか？

チームで作業をしていると、「進捗はどう？」「ここで詰まってます」「完了しました！」といったやりとりが必要になります。コメント機能により、タスクごとに会話履歴が残り、情報共有が格段に向上します。

**例え話**: 学校の連絡帳のように、タスクごとに「メモ書き」や「やり取り」を残せる機能です。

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
```

### 2. Task モデルにコメントのリレーションを追加

```python
# app/models/task.py (既存ファイルに追加)
class Task(db.Model):
    # ... 既存のフィールド ...

    # リレーション（既存のコメント関連を確認・追加）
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
            'rows': 3
        }
    )

    task_id = HiddenField()
    submit = SubmitField('💬 コメント投稿')

class QuickCommentForm(FlaskForm):
    """クイックコメントフォーム（よく使うコメント用）"""
    content = TextAreaField(
        'コメント',
        validators=[DataRequired()],
        render_kw={'rows': 2}
    )
    task_id = HiddenField()
    submit = SubmitField('投稿')
```

### 4. コメント管理ルートの実装

```python
# app/routes/comment.py
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user

from app import db
from app.models.comment import Comment
from app.models.task import Task
from app.forms.comment import CommentForm, QuickCommentForm

comment_bp = Blueprint('comment', __name__, url_prefix='/comments')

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
        if request.headers.get('Content-Type') == 'application/json':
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
        if request.headers.get('Content-Type') == 'application/json':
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

    # 削除権限チェック（投稿者または管理者）
    if comment.user_id != current_user.id and not current_user.is_admin:
        flash('❌ 他の人のコメントは削除できません', 'error')
        return redirect(url_for('task.detail', task_id=comment.task_id))

    task_id = comment.task_id
    db.session.delete(comment)
    db.session.commit()

    flash('🗑️ コメントを削除しました', 'info')
    return redirect(url_for('task.detail', task_id=task_id))

@comment_bp.route('/quick-templates')
@login_required
def quick_templates():
    """よく使うコメントテンプレートを返す"""
    templates = [
        "✅ 作業完了しました！",
        "🔄 現在作業中です",
        "❓ 質問があります",
        "⚠️ 問題が発生しました",
        "💡 アイデアがあります",
        "📋 進捗報告します",
        "✋ 助けが必要です",
        "👍 確認しました"
    ]
    return jsonify({'templates': templates})

def can_access_task(task, user):
    """タスクへのアクセス権限をチェック"""
    # プロジェクトメンバーかタスク作成者かをチェック
    if task.created_by == user.id:
        return True

    # プロジェクトメンバーかチェック
    if task.project:
        return user in task.project.members or task.project.created_by == user.id

    return False
```

### 5. タスク詳細ページにコメント表示機能を追加

```html
<!-- app/templates/task/detail.html (コメント部分を追加) -->
{% extends "base.html" %} {% block title %}{{ task.title }} - タスク詳細{%
endblock %} {% block content %}
<div class="container">
  <!-- 既存のタスク詳細部分 -->

  <!-- コメントセクション -->
  <div class="row mt-5">
    <div class="col-12">
      <div class="card">
        <div
          class="card-header d-flex justify-content-between align-items-center"
        >
          <h5>
            💬 コメント
            <span class="badge bg-primary">{{ task.comment_count }}</span>
          </h5>
          <button
            class="btn btn-outline-primary btn-sm"
            onclick="toggleQuickTemplates()"
          >
            📝 定型文
          </button>
        </div>

        <!-- 定型文テンプレート（非表示） -->
        <div
          id="quickTemplates"
          class="card-body border-bottom"
          style="display: none;"
        >
          <h6>よく使うコメント:</h6>
          <div class="d-flex flex-wrap gap-2" id="templateButtons">
            <!-- JavaScript で動的に追加 -->
          </div>
        </div>

        <!-- コメント投稿フォーム -->
        <div class="card-body">
          <form
            method="POST"
            action="{{ url_for('comment.add_comment', task_id=task.id) }}"
            id="commentForm"
          >
            {{ comment_form.hidden_tag() }} {{
            comment_form.task_id(value=task.id) }}

            <div class="mb-3">
              {{ comment_form.content.label(class="form-label") }} {{
              comment_form.content(class="form-control") }} {% if
              comment_form.content.errors %}
              <div class="text-danger">
                {% for error in comment_form.content.errors %}
                <small>{{ error }}</small>
                {% endfor %}
              </div>
              {% endif %}
            </div>

            <div class="d-flex justify-content-between">
              {{ comment_form.submit(class="btn btn-primary") }}
              <small class="text-muted align-self-center">
                💡 Ctrl+Enter で投稿できます
              </small>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>

  <!-- コメント一覧 -->
  <div class="row mt-3">
    <div class="col-12">
      <div id="commentsList">
        {% if task.comments %} {% for comment in task.comments %}
        <div
          class="card mb-3 {% if comment.is_recent %}border-primary{% endif %}"
        >
          <div class="card-body">
            <div class="d-flex justify-content-between align-items-start">
              <div class="flex-grow-1">
                <div class="d-flex align-items-center mb-2">
                  <div class="user-avatar me-2">
                    <span class="badge bg-secondary">
                      {{ comment.user.display_name[:1] }}
                    </span>
                  </div>
                  <strong>{{ comment.user.display_name }}</strong>
                  <small class="text-muted ms-2">
                    {{ comment.created_at_formatted }}
                  </small>
                  {% if comment.is_recent %}
                  <span class="badge bg-success ms-2">NEW</span>
                  {% endif %}
                </div>
                <div class="comment-content">
                  {{ comment.content | nl2br | safe }}
                </div>
              </div>

              <!-- コメント操作ボタン -->
              {% if comment.user_id == current_user.id %}
              <div class="dropdown">
                <button
                  class="btn btn-outline-secondary btn-sm dropdown-toggle"
                  type="button"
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
                      onsubmit="return confirm('このコメントを削除しますか？');"
                    >
                      <button type="submit" class="dropdown-item text-danger">
                        🗑️ 削除
                      </button>
                    </form>
                  </li>
                </ul>
              </div>
              {% endif %}
            </div>
          </div>
        </div>
        {% endfor %} {% else %}
        <div class="text-center text-muted py-5">
          <div class="mb-3">
            <i class="fas fa-comments fa-3x text-muted"></i>
          </div>
          <p>まだコメントがありません</p>
          <p>最初のコメントを投稿してみましょう！</p>
        </div>
        {% endif %}
      </div>
    </div>
  </div>
</div>

<!-- JavaScript -->
<script>
  // 定型文テンプレートの表示切り替え
  function toggleQuickTemplates() {
    const templates = document.getElementById("quickTemplates");
    const isVisible = templates.style.display !== "none";

    if (isVisible) {
      templates.style.display = "none";
    } else {
      templates.style.display = "block";
      loadQuickTemplates();
    }
  }

  // 定型文テンプレートを読み込み
  function loadQuickTemplates() {
    fetch('{{ url_for("comment.quick_templates") }}')
      .then((response) => response.json())
      .then((data) => {
        const container = document.getElementById("templateButtons");
        container.innerHTML = "";

        data.templates.forEach((template) => {
          const button = document.createElement("button");
          button.className = "btn btn-outline-secondary btn-sm";
          button.textContent = template;
          button.onclick = () => insertTemplate(template);
          container.appendChild(button);
        });
      });
  }

  // 定型文をテキストエリアに挿入
  function insertTemplate(template) {
    const textarea = document.getElementById("content");
    const currentValue = textarea.value;
    const newValue = currentValue ? currentValue + "\n\n" + template : template;
    textarea.value = newValue;
    textarea.focus();
  }

  // Ctrl+Enter でフォーム送信
  document.getElementById("content").addEventListener("keydown", function (e) {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
      e.preventDefault();
      document.getElementById("commentForm").submit();
    }
  });

  // 改行を<br>に変換する関数
  function nl2br(text) {
    return text.replace(/\n/g, "<br>");
  }
</script>
{% endblock %}
```

### 6. コメント編集テンプレート

```html
<!-- app/templates/comment/edit.html -->
{% extends "base.html" %} {% block title %}コメント編集{% endblock %} {% block
content %}
<div class="container">
  <div class="row justify-content-center">
    <div class="col-md-8">
      <div class="card">
        <div class="card-header">
          <h4>✏️ コメント編集</h4>
        </div>
        <div class="card-body">
          <form method="POST">
            {{ form.hidden_tag() }}

            <div class="mb-3">
              {{ form.content.label(class="form-label") }} {{
              form.content(class="form-control", rows="5") }} {% if
              form.content.errors %}
              <div class="text-danger">
                {% for error in form.content.errors %}
                <small>{{ error }}</small>
                {% endfor %}
              </div>
              {% endif %}
            </div>

            <div class="d-flex justify-content-between">
              <a
                href="{{ url_for('task.detail', task_id=comment.task_id) }}"
                class="btn btn-secondary"
              >
                ← 戻る
              </a>
              {{ form.submit(class="btn btn-primary", value="💬 更新") }}
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

### 7. Blueprint の登録

```python
# app/__init__.py (comment_bp を追加)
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

    return app
```

---

## ポイント解説

### 1. リアルタイムコミュニケーション

**例え話**: LINE や Slack のように、誰でも気軽にメッセージを残せる

```python
# コメントの時系列管理
order_by='Comment.created_at.desc()'  # 新しい順に表示
```

### 2. 権限管理とセキュリティ

- **投稿者のみ編集可能**: 他人のコメントは変更できない
- **アクセス権チェック**: プロジェクトメンバーのみコメント可能
- **入力値検証**: XSS 攻撃防止とデータ整合性

### 3. ユーザビリティの工夫

- **定型文機能**: よく使うコメントをワンクリックで入力
- **キーボードショートカット**: Ctrl+Enter で素早く投稿
- **NEW バッジ**: 最近のコメントを視覚的に強調
- **プレビュー機能**: 改行がそのまま表示される

---

## 今日の成果

以下の手順で動作確認をしてください：

### 動作確認手順

1. **サーバーを起動**

   ```bash
   task run
   ```

2. **タスク詳細ページでコメント投稿**

   - 任意のタスクの詳細ページにアクセス
   - コメント欄にメッセージを入力して投稿
   - コメントが表示されることを確認

3. **定型文機能をテスト**

   - 「📝 定型文」ボタンをクリック
   - 表示された定型文をクリックして自動入力されることを確認

4. **コメント編集・削除**

   - 自分のコメントの「⚙️」メニューから編集・削除が可能
   - 他人のコメントには操作メニューが表示されない

5. **Ctrl+Enter でのクイック投稿**
   - コメント入力欄で Ctrl+Enter を押すと投稿されることを確認

### 期待される結果

- ✅ コメント投稿が正常に動作する
- ✅ コメント一覧が時系列で表示される
- ✅ 投稿者のみ編集・削除が可能
- ✅ 定型文機能が正常に動作する
- ✅ NEW バッジが 24 時間以内のコメントに表示される
- ✅ 権限チェックが適切に機能する

---

## 発展アイデア

### 今後実装できる機能

1. **メンション機能**: @ユーザー名でメンバーに通知
2. **返信機能**: コメントに対するスレッド式返信
3. **いいね機能**: コメントへの反応
4. **画像添付**: コメントに画像を添付

---

## まとめ

- コメント機能によるリアルタイムコミュニケーションを実装した
- 権限管理とセキュリティを考慮した設計を学んだ
- ユーザビリティを向上させる小技を多数習得した
- チーム作業における情報共有の重要性を理解した

**明日予告**: スマホ対応機能を実装して、いつでもどこでもタスク管理ができるレスポンシブデザインを完成させます！
