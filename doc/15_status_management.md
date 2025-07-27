# Day 15: ✅ ステータス管理

---

marp: true
theme: default
class:

- lead
- invert

style: |
.concept-box {
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
color: white;
padding: 20px;
border-radius: 10px;
margin: 20px 0;
}
.example-box {
background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
color: white;
padding: 15px;
border-radius: 8px;
margin: 15px 0;
}
.checkpoint {
background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
color: white;
padding: 15px;
border-radius: 8px;
margin: 15px 0;
}

---

## 今日のゴール

**タスクの詳細なステータス管理機能を実装して、プロジェクトの進捗を正確に把握できるようにする**

---

## なぜこれを学ぶのか？

<div class="concept-box">

**📊 ステータス管理の重要性**

実用的なプロジェクト管理には**詳細なステータス管理**が必要！

- 作業の進捗状況を正確に把握
- チーム全体での状況共有
- ボトルネックの早期発見
- プロジェクト完了度の可視化

</div>

---

## 実装内容

### ステップ 1: ステータス定義の拡張

より詳細なステータス管理のための Enum 定義を作成します。

```python
# app/models/task_status.py
from enum import Enum

class TaskStatus(Enum):
    # 基本ステータス
    NOT_STARTED = "未着手"
    IN_PROGRESS = "進行中"
    COMPLETED = "完了"

    # 詳細ステータス
    ON_HOLD = "保留"
    BLOCKED = "ブロック"
    REVIEW = "レビュー待ち"
    TESTING = "テスト中"
    REJECTED = "差し戻し"

    @classmethod
    def get_all_choices(cls):
        """フォーム用の選択肢を返す"""
        return [(status.value, status.value) for status in cls]

    @classmethod
    def get_active_statuses(cls):
        """アクティブなステータス（完了以外）を返す"""
        return [status for status in cls if status != cls.COMPLETED]

    @classmethod
    def get_progress_statuses(cls):
        """進行中系のステータスを返す"""
        return [cls.IN_PROGRESS, cls.REVIEW, cls.TESTING]

    @property
    def color_class(self):
        """ステータスに応じたBootstrapカラークラスを返す"""
        color_map = {
            self.NOT_STARTED: "secondary",
            self.IN_PROGRESS: "primary",
            self.COMPLETED: "success",
            self.ON_HOLD: "warning",
            self.BLOCKED: "danger",
            self.REVIEW: "info",
            self.TESTING: "light",
            self.REJECTED: "danger"
        }
        return color_map.get(self, "secondary")

    @property
    def icon(self):
        """ステータスに応じたアイコンを返す"""
        icon_map = {
            self.NOT_STARTED: "fas fa-circle",
            self.IN_PROGRESS: "fas fa-play-circle",
            self.COMPLETED: "fas fa-check-circle",
            self.ON_HOLD: "fas fa-pause-circle",
            self.BLOCKED: "fas fa-stop-circle",
            self.REVIEW: "fas fa-eye",
            self.TESTING: "fas fa-flask",
            self.REJECTED: "fas fa-times-circle"
        }
        return icon_map.get(self, "fas fa-circle")
```

---

<div class="concept-box">

**🎯 ステータス設計の思想**

**実務に即したステータス管理**:

- 基本ステータス: どんなプロジェクトでも使える
- 詳細ステータス: 開発プロジェクト特有の状況
- 視覚的識別: 色とアイコンで直感的理解
- フィルタリング: ステータス別での絞り込み

</div>

---

### ステップ 2: Task モデルの更新

ステータス関連のメソッドを追加します。

```python
# app/models/task.py の拡張
from app.models.task_status import TaskStatus
from datetime import datetime, timedelta

class Task(db.Model):
    # ... 既存のフィールド ...

    # ステータス関連
    status = db.Column(db.String(20), default=TaskStatus.NOT_STARTED.value)
    status_updated_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def status_enum(self):
        """ステータスをEnumオブジェクトとして返す"""
        try:
            return TaskStatus(self.status)
        except ValueError:
            return TaskStatus.NOT_STARTED

    @property
    def is_active(self):
        """アクティブなタスクかどうか"""
        return self.status_enum != TaskStatus.COMPLETED

    @property
    def is_overdue_and_active(self):
        """期限切れかつアクティブなタスクかどうか"""
        return self.is_overdue and self.is_active

    @property
    def days_in_current_status(self):
        """現在のステータスでの経過日数"""
        if self.status_updated_at:
            delta = datetime.utcnow() - self.status_updated_at
            return delta.days
        return 0

    @property
    def is_stale(self):
        """長期間ステータス変更がないかどうか（7日以上）"""
        return self.days_in_current_status > 7 and self.is_active

    def update_status(self, new_status, user_id=None):
        """ステータスを更新し、履歴を記録"""
        old_status = self.status
        self.status = new_status
        self.status_updated_at = datetime.utcnow()

        # ステータス変更履歴を記録（オプション）
        if hasattr(self, 'status_history'):
            from app.models.status_history import StatusHistory
            history = StatusHistory(
                task_id=self.id,
                old_status=old_status,
                new_status=new_status,
                changed_by=user_id,
                changed_at=datetime.utcnow()
            )
            db.session.add(history)
```

---

### ステップ 3: ステータス変更履歴モデル

ステータス変更の履歴を追跡するモデルを作成します。

```python
# app/models/status_history.py
from app import db
from datetime import datetime

class StatusHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    # 関連情報
    task_id = db.Column(db.Integer, db.ForeignKey('task.id'), nullable=False)
    changed_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)

    # ステータス変更情報
    old_status = db.Column(db.String(20), nullable=False)
    new_status = db.Column(db.String(20), nullable=False)
    changed_at = db.Column(db.DateTime, default=datetime.utcnow)

    # メモ（オプション）
    note = db.Column(db.Text)

    # リレーション
    task = db.relationship('Task', backref='status_history')
    user = db.relationship('User', backref='status_changes')

    @property
    def formatted_changed_at(self):
        """変更日時を読みやすい形式で返す"""
        return self.changed_at.strftime('%Y年%m月%d日 %H:%M')

    @property
    def status_change_description(self):
        """ステータス変更の説明文を返す"""
        return f"{self.old_status} → {self.new_status}"
```

---

### ステップ 4: データベースマイグレーション

```bash
# マイグレーションファイル作成
task db-migrate "Add status management features"
```

```python
# migrations/versions/xxx_add_status_management.py
def upgrade():
    # status_updated_at カラムを追加
    op.add_column('task', sa.Column('status_updated_at', sa.DateTime(), nullable=True))

    # 既存レコードのstatus_updated_atを現在時刻で初期化
    op.execute("UPDATE task SET status_updated_at = datetime('now') WHERE status_updated_at IS NULL")

    # status_historyテーブルを作成
    op.create_table('status_history',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('task_id', sa.Integer(), nullable=False),
        sa.Column('changed_by', sa.Integer(), nullable=True),
        sa.Column('old_status', sa.String(length=20), nullable=False),
        sa.Column('new_status', sa.String(length=20), nullable=False),
        sa.Column('changed_at', sa.DateTime(), nullable=True),
        sa.Column('note', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['changed_by'], ['user.id'], ),
        sa.ForeignKeyConstraint(['task_id'], ['task.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

def downgrade():
    op.drop_table('status_history')
    op.drop_column('task', 'status_updated_at')
```

---

<div class="example-box">

**🏇 磯貝さんなら理解しやすい例え**

ステータス管理は**馬の調教段階管理**と同じですな！

- 「未調教」= 未着手
- 「基礎調教中」= 進行中
- 「実戦調教中」= テスト中
- 「出走可能」= 完了

ルバーノの成長段階を詳細に追跡する感覚です！

</div>

---

### ステップ 5: 拡張されたタスクフォーム

```python
# app/forms/task.py の更新
from app.models.task_status import TaskStatus

class TaskForm(FlaskForm):
    title = StringField('タイトル', validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('説明')
    project_id = SelectField('プロジェクト', coerce=int, validators=[DataRequired()])
    assignee_id = SelectField('担当者', coerce=int, validators=[DataRequired()])
    due_date = DateField('期限日', validators=[Optional()], format='%Y-%m-%d')

    # 拡張されたステータス選択
    status = SelectField('ステータス',
                        choices=TaskStatus.get_all_choices(),
                        validators=[DataRequired()])

    submit = SubmitField('保存')

class StatusChangeForm(FlaskForm):
    """ステータス変更専用フォーム"""
    new_status = SelectField('新しいステータス',
                           choices=TaskStatus.get_all_choices(),
                           validators=[DataRequired()])
    note = TextAreaField('変更理由・メモ')
    submit = SubmitField('ステータスを変更')
```

---

### ステップ 6: ステータス管理ルート

```python
# app/routes/status.py
from flask import Blueprint, render_template, flash, redirect, url_for, request
from flask_login import login_required, current_user
from app import db
from app.models.task import Task
from app.models.status_history import StatusHistory
from app.forms.task import StatusChangeForm

status_bp = Blueprint('status', __name__, url_prefix='/status')

@status_bp.route('/change/<int:task_id>', methods=['GET', 'POST'])
@login_required
def change(task_id):
    """ステータス変更"""
    task = Task.query.get_or_404(task_id)

    # 権限チェック（作成者または担当者のみ）
    if task.user_id != current_user.id and task.assignee_id != current_user.id:
        flash('このタスクのステータスを変更する権限がありません', 'danger')
        return redirect(url_for('task.detail', id=task_id))

    form = StatusChangeForm()

    if form.validate_on_submit():
        old_status = task.status
        new_status = form.new_status.data

        if old_status != new_status:
            # ステータス更新
            task.update_status(new_status, current_user.id)

            # 履歴記録
            history = StatusHistory(
                task_id=task_id,
                old_status=old_status,
                new_status=new_status,
                changed_by=current_user.id,
                note=form.note.data
            )
            db.session.add(history)
            db.session.commit()

            flash(f'ステータスを「{new_status}」に変更しました', 'success')
        else:
            flash('ステータスに変更がありません', 'info')

        return redirect(url_for('task.detail', id=task_id))

    # 現在のステータスをデフォルトに設定
    form.new_status.data = task.status

    return render_template('status/change.html', form=form, task=task)

@status_bp.route('/history/<int:task_id>')
@login_required
def history(task_id):
    """ステータス変更履歴"""
    task = Task.query.get_or_404(task_id)
    history = StatusHistory.query.filter_by(task_id=task_id)\
                                 .order_by(StatusHistory.changed_at.desc())\
                                 .all()

    return render_template('status/history.html', task=task, history=history)
```

---

### ステップ 7: ステータス変更テンプレート

```html
<!-- app/templates/status/change.html -->
{% extends "base.html" %} {% block content %}
<div class="container mt-4">
  <div class="row justify-content-center">
    <div class="col-md-6">
      <div class="card">
        <div class="card-header">
          <h4>ステータス変更</h4>
          <p class="mb-0 text-muted">{{ task.title }}</p>
        </div>
        <div class="card-body">
          <!-- 現在のステータス表示 -->
          <div class="alert alert-info">
            <strong>現在のステータス:</strong>
            <span class="badge bg-{{ task.status_enum.color_class }} ms-2">
              <i class="{{ task.status_enum.icon }} me-1"></i>
              {{ task.status }}
            </span>
            <br />
            <small class="text-muted">
              {{ task.days_in_current_status }}日間このステータスです
            </small>
          </div>

          <form method="POST">
            {{ form.hidden_tag() }}

            <div class="mb-3">
              {{ form.new_status.label(class="form-label") }} {{
              form.new_status(class="form-select") }}
            </div>

            <div class="mb-3">
              {{ form.note.label(class="form-label") }} {{
              form.note(class="form-control", rows="3",
              placeholder="変更理由やメモを入力してください（任意）") }}
            </div>

            <div class="d-flex gap-2">
              {{ form.submit(class="btn btn-primary") }}
              <a
                href="{{ url_for('task.detail', id=task.id) }}"
                class="btn btn-outline-secondary"
                >キャンセル</a
              >
            </div>
          </form>
        </div>
      </div>

      <!-- 最近の変更履歴 -->
      {% if task.status_history %}
      <div class="card mt-3">
        <div class="card-header">
          <h6 class="mb-0">最近のステータス変更</h6>
        </div>
        <div class="card-body">
          {% for item in task.status_history[:3] %}
          <div class="d-flex justify-content-between align-items-center mb-2">
            <div>
              <span class="badge bg-secondary">{{ item.old_status }}</span>
              <i class="fas fa-arrow-right mx-2"></i>
              <span class="badge bg-primary">{{ item.new_status }}</span>
            </div>
            <small class="text-muted">{{ item.formatted_changed_at }}</small>
          </div>
          {% endfor %} {% if task.status_history|length > 3 %}
          <a
            href="{{ url_for('status.history', task_id=task.id) }}"
            class="btn btn-sm btn-outline-info"
          >
            すべての履歴を見る
          </a>
          {% endif %}
        </div>
      </div>
      {% endif %}
    </div>
  </div>
</div>
{% endblock %}
```

---

### ステップ 8: タスク詳細でのステータス表示強化

```html
<!-- app/templates/task/detail.html のステータス部分を更新 -->
<div class="card mb-4">
  <div class="card-header">
    <div class="d-flex justify-content-between align-items-center">
      <h3>{{ task.title }}</h3>
      <div class="d-flex align-items-center gap-2">
        <span class="badge bg-{{ task.status_enum.color_class }} fs-6">
          <i class="{{ task.status_enum.icon }} me-1"></i>
          {{ task.status }}
        </span>
        <a
          href="{{ url_for('status.change', task_id=task.id) }}"
          class="btn btn-sm btn-outline-primary"
        >
          <i class="fas fa-edit"></i> ステータス変更
        </a>
      </div>
    </div>
  </div>
  <div class="card-body">
    <div class="row">
      <div class="col-md-8">
        <!-- タスク詳細 -->
        <p class="card-text">{{ task.description or "説明がありません" }}</p>

        <!-- ステータス情報 -->
        <div class="alert alert-light">
          <div class="row">
            <div class="col-md-6">
              <strong>ステータス詳細:</strong><br />
              <small class="text-muted">
                {{ task.days_in_current_status }}日間「{{ task.status }}」状態
                {% if task.is_stale %}
                <span class="badge bg-warning ms-1">要確認</span>
                {% endif %}
              </small>
            </div>
            <div class="col-md-6">
              <strong>最終更新:</strong><br />
              <small class="text-muted">
                {{ task.status_updated_at.strftime('%Y年%m月%d日 %H:%M') }}
              </small>
            </div>
          </div>
        </div>
      </div>

      <div class="col-md-4">
        <!-- サイドバー情報 -->
        <div class="list-group">
          <div class="list-group-item">
            <strong>担当者</strong><br />
            {% if task.assignee %} {{ task.assignee.username }} {% else %}
            <span class="text-muted">未指定</span>
            {% endif %}
          </div>

          <div class="list-group-item">
            <strong>期限</strong><br />
            {% if task.due_date %} {{ task.due_date.strftime('%Y年%m月%d日') }}
            {% if task.is_overdue_and_active %}
            <span class="badge bg-danger ms-1">期限切れ</span>
            {% endif %} {% else %}
            <span class="text-muted">設定なし</span>
            {% endif %}
          </div>

          <div class="list-group-item">
            <strong>プロジェクト</strong><br />
            {% if task.project %} {{ task.project.name }} {% else %}
            <span class="text-muted">未分類</span>
            {% endif %}
          </div>
        </div>
      </div>
    </div>
  </div>
</div>
```

---

### ステップ 9: ダッシュボードでのステータス統計

```python
# app/routes/dashboard.py にステータス統計を追加
from app.models.task_status import TaskStatus
from collections import Counter

@dashboard_bp.route('/')
@login_required
def index():
    # 既存の統計...

    # ステータス別統計
    user_tasks = Task.query.filter_by(assignee_id=current_user.id).all()
    status_counts = Counter(task.status for task in user_tasks)

    # 長期間変更のないタスク
    stale_tasks = [task for task in user_tasks if task.is_stale]

    # 期限切れのアクティブタスク
    overdue_active_tasks = [task for task in user_tasks if task.is_overdue_and_active]

    return render_template('dashboard/index.html',
                         # 既存の変数...
                         status_counts=status_counts,
                         stale_tasks=stale_tasks,
                         overdue_active_tasks=overdue_active_tasks)
```

---

### ステップ 10: ダッシュボードテンプレートの更新

```html
<!-- app/templates/dashboard/index.html にステータス統計を追加 -->
<div class="row mb-4">
  <div class="col-md-12">
    <h4>ステータス別タスク分布</h4>
  </div>
</div>

<div class="row">
  {% for status in status_counts %}
  <div class="col-md-3 mb-3">
    <div class="card text-white bg-{{ TaskStatus(status).color_class }}">
      <div class="card-body text-center">
        <i class="{{ TaskStatus(status).icon }} fa-2x mb-2"></i>
        <h5 class="card-title">{{ status }}</h5>
        <h2>{{ status_counts[status] }}</h2>
      </div>
    </div>
  </div>
  {% endfor %}
</div>

<!-- 注意が必要なタスク -->
{% if stale_tasks or overdue_active_tasks %}
<div class="row mt-4">
  <div class="col-md-12">
    <h4>注意が必要なタスク</h4>
  </div>
</div>

<div class="row">
  {% if stale_tasks %}
  <div class="col-md-6">
    <div class="card border-warning">
      <div class="card-header bg-warning text-dark">
        <h6 class="mb-0">
          <i class="fas fa-clock"></i> 長期間未更新（7日以上）
        </h6>
      </div>
      <div class="list-group list-group-flush">
        {% for task in stale_tasks[:5] %}
        <div class="list-group-item">
          <a
            href="{{ url_for('task.detail', id=task.id) }}"
            class="text-decoration-none"
          >
            {{ task.title }}
          </a>
          <small class="text-muted d-block">
            {{ task.days_in_current_status }}日間「{{ task.status }}」
          </small>
        </div>
        {% endfor %}
      </div>
    </div>
  </div>
  {% endif %} {% if overdue_active_tasks %}
  <div class="col-md-6">
    <div class="card border-danger">
      <div class="card-header bg-danger text-white">
        <h6 class="mb-0">
          <i class="fas fa-exclamation-triangle"></i> 期限切れ（未完了）
        </h6>
      </div>
      <div class="list-group list-group-flush">
        {% for task in overdue_active_tasks[:5] %}
        <div class="list-group-item">
          <a
            href="{{ url_for('task.detail', id=task.id) }}"
            class="text-decoration-none"
          >
            {{ task.title }}
          </a>
          <small class="text-muted d-block">
            期限: {{ task.due_date.strftime('%Y-%m-%d') }}
          </small>
        </div>
        {% endfor %}
      </div>
    </div>
  </div>
  {% endif %}
</div>
{% endif %}
```

---

## ポイント解説

<div class="concept-box">

**📊 ステータス管理システムの設計**

1. **詳細ステータス**: 実務に即した詳細な状態管理
2. **履歴追跡**: 変更履歴で透明性確保
3. **視覚的識別**: 色とアイコンでの直感的理解
4. **アラート機能**: 長期未更新タスクの検出

</div>

---

<div class="checkpoint">

**✅ 動作確認のチェックポイント**

1. ステータス変更が正常に動作するか
2. ステータス履歴が記録されるか
3. ダッシュボードでステータス統計が表示されるか
4. 長期未更新タスクが正しく検出されるか

</div>

---

## 今日の成果

```bash
# データベースマイグレーション実行
task db-upgrade

# サーバー起動
task run
```

**確認すること:**

1. http://localhost:5000/status/change/1 でステータス変更ができる
2. ダッシュボードでステータス統計が表示される
3. 長期未更新タスクが警告表示される
4. ステータス変更履歴が記録・表示される

---

## まとめ

- **詳細管理**: 実務に即したステータス種別の実装
- **履歴管理**: 変更履歴による透明性の確保
- **可視化**: ダッシュボードでの統計とアラート
- **ユーザビリティ**: 直感的なステータス変更インターフェース

**明日**: ユーザー管理機能でチームメンバーの管理を強化！

---

**✅ ステータス管理機能完成！プロジェクトの進捗が詳細に把握できるようになりました！**
