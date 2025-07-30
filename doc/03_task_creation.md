---
marp: true
theme: default
class:
  - lead
  - invert

style: |
  .task-hero {
    background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin: 20px 0;
    text-align: center;
    box-shadow: 0 8px 32px rgba(6, 182, 212, 0.3);
  }
  .feature-card {
    background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
    border: 2px solid #06b6d4;
    border-radius: 12px;
    padding: 20px;
    margin: 15px 0;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
  }
  .code-block {
    background: #0f172a;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 20px;
    margin: 15px 0;
    font-family: 'JetBrains Mono', monospace;
  }
  .workflow {
    background: linear-gradient(135deg, #8b5cf6 0%, #a855f7 100%);
    color: white;
    padding: 20px;
    border-radius: 10px;
    margin: 15px 0;
  }
  .tip {
    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    color: white;
    padding: 15px;
    border-radius: 8px;
    margin: 15px 0;
  }
---

# Day 3: 📝 タスク作成機能

<div class="task-hero">
  <h2>✨ タスク管理の始まり</h2>
  <p>アイデアを形にする最初のステップ</p>
</div>

---

## 今日のゴール 🎯

基本的なタスク作成機能を完成させ、ログインユーザーが自分専用のタスクを作成・保存できるシステムを作る

---

## なぜこれを学ぶのか？

タスク管理アプリの中核となる「タスクの作成」機能です。ユーザーが「やりたいこと」「やるべきこと」をアプリに記録できることで、初めて実用的なアプリとして機能し始めます。

**例え話**: メモ帳に「買い物リスト」を書くように、デジタルのメモ帳（アプリ）に「やることリスト」を記録する機能です。頭の中にあることを外に出すことで、忘れずに管理できます。

---

## 実装内容

### 1. タスクモデルの作成

```python
# app/models/task.py
from datetime import datetime
from enum import Enum
from sqlalchemy import Integer, String, Text, DateTime, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import mapped_column, relationship

from app import db

class TaskStatus(Enum):
    """タスクステータス"""
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"

    @property
    def label(self):
        labels = {
            self.TODO: "未着手",
            self.IN_PROGRESS: "進行中",
            self.COMPLETED: "完了"
        }
        return labels.get(self, "不明")

    @property
    def badge_color(self):
        colors = {
            self.TODO: "secondary",
            self.IN_PROGRESS: "primary",
            self.COMPLETED: "success"
        }
        return colors.get(self, "secondary")

class TaskPriority(Enum):
    """タスク優先度"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

    @property
    def label(self):
        labels = {
            self.LOW: "低",
            self.MEDIUM: "中",
            self.HIGH: "高"
        }
        return labels.get(self, "不明")

    @property
    def badge_color(self):
        colors = {
            self.LOW: "success",
            self.MEDIUM: "warning",
            self.HIGH: "danger"
        }
        return colors.get(self, "secondary")

class Task(db.Model):
    """タスクモデル"""
    __tablename__ = 'tasks'

    id = mapped_column(Integer, primary_key=True)
    title = mapped_column(String(200), nullable=False)
    description = mapped_column(Text)
    status = mapped_column(SQLEnum(TaskStatus), default=TaskStatus.TODO, nullable=False)
    priority = mapped_column(SQLEnum(TaskPriority), default=TaskPriority.MEDIUM, nullable=False)

    # 日時管理
    created_at = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = mapped_column(DateTime)

    # 作成者（必須）
    created_by = mapped_column(Integer, ForeignKey('users.id'), nullable=False)
    creator = relationship('User', foreign_keys=[created_by], backref='created_tasks')

    def __repr__(self):
        return f'<Task {self.title}>'

    @property
    def created_at_formatted(self):
        """作成日時を日本語形式で返す"""
        return self.created_at.strftime('%Y年%m月%d日 %H:%M')

    @property
    def is_completed(self):
        """完了済みかどうか"""
        return self.status == TaskStatus.COMPLETED

    def complete(self):
        """タスクを完了状態にする"""
        self.status = TaskStatus.COMPLETED
        self.completed_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()

    def can_edit(self, user):
        """指定されたユーザーが編集可能かチェック"""
        return self.created_by == user.id
```

### 2. タスク作成フォームの作成

```python
# app/forms/task.py
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length
from app.models.task import TaskStatus, TaskPriority

class TaskForm(FlaskForm):
    """タスク作成・編集フォーム"""
    title = StringField('タスク名', validators=[
        DataRequired(message='タスク名は必須です'),
        Length(min=1, max=200, message='タスク名は200文字以下で入力してください')
    ])

    description = TextAreaField('詳細説明', validators=[
        Length(max=1000, message='詳細説明は1000文字以下で入力してください')
    ])

    priority = SelectField('優先度',
        choices=[
            (TaskPriority.LOW.value, TaskPriority.LOW.label),
            (TaskPriority.MEDIUM.value, TaskPriority.MEDIUM.label),
            (TaskPriority.HIGH.value, TaskPriority.HIGH.label)
        ],
        default=TaskPriority.MEDIUM.value,
        validators=[DataRequired()]
    )

    submit = SubmitField('タスクを作成')

class TaskEditForm(TaskForm):
    """タスク編集専用フォーム"""
    status = SelectField('ステータス',
        choices=[
            (TaskStatus.TODO.value, TaskStatus.TODO.label),
            (TaskStatus.IN_PROGRESS.value, TaskStatus.IN_PROGRESS.label),
            (TaskStatus.COMPLETED.value, TaskStatus.COMPLETED.label)
        ],
        validators=[DataRequired()]
    )

    submit = SubmitField('タスクを更新')
```

### 3. タスクルートの作成

```python
# app/routes/task.py
from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app import db
from app.models.task import Task, TaskStatus, TaskPriority
from app.forms.task import TaskForm, TaskEditForm

task_bp = Blueprint('task', __name__)

@task_bp.route('/tasks')
@login_required
def index():
    """タスク一覧表示"""
    tasks = Task.query.filter_by(created_by=current_user.id).order_by(Task.created_at.desc()).all()
    return render_template('task/index.html', title='タスク一覧', tasks=tasks)

@task_bp.route('/tasks/create', methods=['GET', 'POST'])
@login_required
def create():
    """タスク作成"""
    form = TaskForm()
    if form.validate_on_submit():
        task = Task(
            title=form.title.data,
            description=form.description.data,
            priority=TaskPriority(form.priority.data),
            created_by=current_user.id
        )

        db.session.add(task)
        db.session.commit()

        flash(f'タスク「{task.title}」を作成しました！', 'success')
        return redirect(url_for('task.index'))

    return render_template('task/create.html', title='タスク作成', form=form)

@task_bp.route('/tasks/<int:task_id>')
@login_required
def detail(task_id):
    """タスク詳細表示"""
    task = Task.query.get_or_404(task_id)

    # 作成者のみ閲覧可能（基本的な権限チェック）
    if not task.can_edit(current_user):
        abort(403)

    return render_template('task/detail.html', title=f'タスク詳細 - {task.title}', task=task)

@task_bp.route('/tasks/<int:task_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(task_id):
    """タスク編集"""
    task = Task.query.get_or_404(task_id)

    # 作成者のみ編集可能
    if not task.can_edit(current_user):
        abort(403)

    form = TaskEditForm(obj=task)
    if form.validate_on_submit():
        task.title = form.title.data
        task.description = form.description.data
        task.priority = TaskPriority(form.priority.data)
        task.status = TaskStatus(form.status.data)

        # 完了状態の更新
        if task.status == TaskStatus.COMPLETED and not task.completed_at:
            task.complete()
        elif task.status != TaskStatus.COMPLETED:
            task.completed_at = None

        db.session.commit()

        flash(f'タスク「{task.title}」を更新しました！', 'success')
        return redirect(url_for('task.detail', task_id=task.id))

    return render_template('task/edit.html', title=f'タスク編集 - {task.title}', form=form, task=task)

@task_bp.route('/tasks/<int:task_id>/delete', methods=['POST'])
@login_required
def delete(task_id):
    """タスク削除"""
    task = Task.query.get_or_404(task_id)

    # 作成者のみ削除可能
    if not task.can_edit(current_user):
        abort(403)

    task_title = task.title
    db.session.delete(task)
    db.session.commit()

    flash(f'タスク「{task_title}」を削除しました', 'info')
    return redirect(url_for('task.index'))

@task_bp.route('/tasks/<int:task_id>/toggle-complete', methods=['POST'])
@login_required
def toggle_complete(task_id):
    """タスクの完了状態切り替え"""
    task = Task.query.get_or_404(task_id)

    if not task.can_edit(current_user):
        abort(403)

    if task.is_completed:
        task.status = TaskStatus.TODO
        task.completed_at = None
        message = f'タスク「{task.title}」を未完了に戻しました'
    else:
        task.complete()
        message = f'タスク「{task.title}」を完了しました！ お疲れさまでした。'

    db.session.commit()
    flash(message, 'success')

    return redirect(url_for('task.index'))
```

### 4. タスク作成テンプレート

```html
<!-- app/templates/task/create.html -->
{% extends "base.html" %} {% block content %}
<div class="row justify-content-center">
  <div class="col-md-8">
    <div class="card">
      <div class="card-header">
        <h4 class="mb-0">📝 新しいタスクを作成</h4>
      </div>
      <div class="card-body">
        <form method="POST">
          {{ form.hidden_tag() }}

          <div class="mb-3">
            {{ form.title.label(class="form-label") }} {{
            form.title(class="form-control",
            placeholder="例：プレゼン資料を作成する") }} {% if form.title.errors
            %}
            <div class="text-danger">
              {% for error in form.title.errors %}
              <small>{{ error }}</small>
              {% endfor %}
            </div>
            {% endif %}
          </div>

          <div class="mb-3">
            {{ form.description.label(class="form-label") }} {{
            form.description(class="form-control", rows="4",
            placeholder="タスクの詳細内容や注意点を記入してください（任意）") }}
            {% if form.description.errors %}
            <div class="text-danger">
              {% for error in form.description.errors %}
              <small>{{ error }}</small>
              {% endfor %}
            </div>
            {% endif %}
          </div>

          <div class="mb-3">
            {{ form.priority.label(class="form-label") }} {{
            form.priority(class="form-select") }} {% if form.priority.errors %}
            <div class="text-danger">
              {% for error in form.priority.errors %}
              <small>{{ error }}</small>
              {% endfor %}
            </div>
            {% endif %}
            <div class="form-text">💡 優先度は後から変更できます</div>
          </div>

          <div class="d-flex justify-content-between">
            <a
              href="{{ url_for('task.index') }}"
              class="btn btn-outline-secondary"
            >
              ← キャンセル
            </a>
            {{ form.submit(class="btn btn-primary") }}
          </div>
        </form>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

### 5. タスク一覧テンプレート

```html
<!-- app/templates/task/index.html -->
{% extends "base.html" %} {% block content %}
<div class="d-flex justify-content-between align-items-center mb-4">
  <h1>📋 タスク一覧</h1>
  <a href="{{ url_for('task.create') }}" class="btn btn-primary">
    ➕ 新しいタスクを作成
  </a>
</div>

{% if tasks %}
<div class="row">
  {% for task in tasks %}
  <div class="col-md-6 col-lg-4 mb-4">
    <div class="card h-100 {% if task.is_completed %}border-success{% endif %}">
      <div
        class="card-header d-flex justify-content-between align-items-center"
      >
        <span class="badge bg-{{ task.priority.badge_color }}">
          {% if task.priority.value == 'high' %}🔥{% elif task.priority.value ==
          'medium' %}⚡{% else %}📋{% endif %} {{ task.priority.label }}
        </span>
        <span class="badge bg-{{ task.status.badge_color }}">
          {% if task.is_completed %}✅{% elif task.status.value == 'in_progress'
          %}🔄{% else %}📝{% endif %} {{ task.status.label }}
        </span>
      </div>
      <div class="card-body">
        <h5
          class="card-title {% if task.is_completed %}text-decoration-line-through text-muted{% endif %}"
        >
          {{ task.title }}
        </h5>
        {% if task.description %}
        <p class="card-text text-muted">
          {{ task.description[:100] }}{% if task.description|length > 100
          %}...{% endif %}
        </p>
        {% endif %}
        <small class="text-muted">
          作成日：{{ task.created_at_formatted }}
        </small>
      </div>
      <div class="card-footer">
        <div class="btn-group w-100" role="group">
          <a
            href="{{ url_for('task.detail', task_id=task.id) }}"
            class="btn btn-outline-info btn-sm"
          >
            👁️ 詳細
          </a>
          {% if not task.is_completed %}
          <form
            method="POST"
            action="{{ url_for('task.toggle_complete', task_id=task.id) }}"
            class="d-inline"
          >
            <button type="submit" class="btn btn-outline-success btn-sm">
              ✅ 完了
            </button>
          </form>
          {% else %}
          <form
            method="POST"
            action="{{ url_for('task.toggle_complete', task_id=task.id) }}"
            class="d-inline"
          >
            <button type="submit" class="btn btn-outline-warning btn-sm">
              🔄 未完了に戻す
            </button>
          </form>
          {% endif %}
        </div>
      </div>
    </div>
  </div>
  {% endfor %}
</div>
{% else %}
<div class="text-center py-5">
  <div class="mb-4">
    <div class="display-1">📝</div>
    <h3 class="text-muted">まだタスクがありません</h3>
    <p class="text-muted">最初のタスクを作成してみましょう！</p>
  </div>
  <a href="{{ url_for('task.create') }}" class="btn btn-primary btn-lg">
    ➕ 最初のタスクを作成
  </a>
</div>
{% endif %} {% endblock %}
```

### 6. タスク詳細テンプレート

```html
<!-- app/templates/task/detail.html -->
{% extends "base.html" %} {% block content %}
<div class="row">
  <div class="col-md-8">
    <div class="card">
      <div
        class="card-header d-flex justify-content-between align-items-center"
      >
        <h4
          class="mb-0 {% if task.is_completed %}text-decoration-line-through text-muted{% endif %}"
        >
          {{ task.title }}
        </h4>
        <div>
          <span class="badge bg-{{ task.priority.badge_color }} me-2">
            {% if task.priority.value == 'high' %}🔥{% elif task.priority.value
            == 'medium' %}⚡{% else %}📋{% endif %} {{ task.priority.label }}
          </span>
          <span class="badge bg-{{ task.status.badge_color }}">
            {% if task.is_completed %}✅{% elif task.status.value ==
            'in_progress' %}🔄{% else %}📝{% endif %} {{ task.status.label }}
          </span>
        </div>
      </div>
      <div class="card-body">
        {% if task.description %}
        <h6>詳細説明</h6>
        <p class="text-muted">{{ task.description|nl2br|safe }}</p>
        {% endif %}

        <hr />

        <div class="row">
          <div class="col-md-6">
            <h6>作成日時</h6>
            <p>{{ task.created_at_formatted }}</p>
          </div>
          {% if task.completed_at %}
          <div class="col-md-6">
            <h6>完了日時</h6>
            <p>{{ task.completed_at.strftime('%Y年%m月%d日 %H:%M') }}</p>
          </div>
          {% endif %}
        </div>
      </div>
      <div class="card-footer">
        <div class="btn-group" role="group">
          <a
            href="{{ url_for('task.edit', task_id=task.id) }}"
            class="btn btn-outline-primary"
          >
            ✏️ 編集
          </a>
          {% if not task.is_completed %}
          <form
            method="POST"
            action="{{ url_for('task.toggle_complete', task_id=task.id) }}"
            class="d-inline"
          >
            <button type="submit" class="btn btn-outline-success">
              ✅ 完了
            </button>
          </form>
          {% else %}
          <form
            method="POST"
            action="{{ url_for('task.toggle_complete', task_id=task.id) }}"
            class="d-inline"
          >
            <button type="submit" class="btn btn-outline-warning">
              🔄 未完了に戻す
            </button>
          </form>
          {% endif %}
          <form
            method="POST"
            action="{{ url_for('task.delete', task_id=task.id) }}"
            class="d-inline"
            onsubmit="return confirm('本当に削除しますか？')"
          >
            <button type="submit" class="btn btn-outline-danger">
              🗑️ 削除
            </button>
          </form>
        </div>
        <a
          href="{{ url_for('task.index') }}"
          class="btn btn-outline-secondary ms-3"
        >
          ← タスク一覧に戻る
        </a>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

### 7. アプリケーション初期化の更新

```python
# app/__init__.py を更新
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'dev-secret-key-change-later'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'user.login'
    login_manager.login_message = 'このページにアクセスするにはログインが必要です'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        from app.models.user import User
        return User.query.get(int(user_id))

    # カスタムフィルターの追加
    @app.template_filter('nl2br')
    def nl2br_filter(text):
        """改行文字をHTMLの<br>タグに変換"""
        return text.replace('\n', '<br>')

    # ブループリントの登録
    from app.routes.main import main_bp
    from app.routes.user import user_bp
    from app.routes.task import task_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(task_bp)

    return app
```

---

## ポイント解説

### 1. Enum（列挙型）の活用

**Enum**は、決まった選択肢を定義するのに便利です。タスクのステータス（未着手、進行中、完了）のように、固定の値を扱う時に使います。

### 2. モデルのメソッド

**モデルのメソッド**（`can_edit`、`complete` など）を定義することで、ビジネスロジックをモデルに集約できます。馬で例えるなら、「この馬は今日調教できるか？」を馬自身が判断する感じです。

### 3. 権限チェック

**権限チェック**により、他人のタスクを勝手に編集できないようにしています。基本的なセキュリティ対策です。

---

## 今日の成果

以下の手順で動作確認をしてください：

1. データベースを更新

   ```bash
   python init_db.py
   ```

2. アプリケーションを起動

   ```bash
   python run.py
   ```

3. ブラウザで以下を確認：

   - タスク作成: `http://localhost:5000/tasks/create`
   - タスク一覧: `http://localhost:5000/tasks`
   - 各タスクの詳細・編集・削除機能

4. いくつかテストタスクを作成して、完了・未完了の切り替えを試す

---

## まとめ

- タスクモデルと Enum（ステータス、優先度）
- タスクの作成・一覧・詳細・編集・削除機能
- 権限チェックによるセキュリティ対策
- 直感的で使いやすい UI 設計
- 明日はタスク一覧・詳細表示の改善を行います

**お疲れさまでした！**
ついにタスク管理の基本機能が完成しました。明日はより使いやすい一覧表示と詳細ページを作りましょう！
