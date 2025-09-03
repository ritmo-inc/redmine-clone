---
marp: true
theme: default
class:
  - lead
  - invert

style: |
  .deadline-hero {
    background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin: 20px 0;
    text-align: center;
    box-shadow: 0 8px 32px rgba(239, 68, 68, 0.3);
  }
  .concept-box {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 20px;
    border-radius: 10px;
    margin: 20px 0;
  }
  .feature-card {
    background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
    border: 2px solid #ef4444;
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
  .urgent {
    background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
    color: white;
    padding: 15px;
    border-radius: 8px;
    margin: 15px 0;
  }
---

# Day 10: ⏰ 期限管理機能

<div class="deadline-hero">
  <h2>⏳ 時間の管理</h2>
  <p>期限を設定して効率的なタスク管理を実現しよう</p>
</div>

---

### 🎯 今日の学習目標

この1日の学習を完了すると、以下のスキルが身につきます：

| 学習目標 | 実務での活用場面 | 習得レベル |
|---------|---------------|----------|
| **日時データ操作** | 期限管理・スケジュール機能 | ✅ DateTimeField活用とタイムゾーン処理 |
| **期限アラート機能** | 締切通知システム | ✅ 期限切れ判定と警告表示機能 |
| **カレンダー連携** | スケジュール管理ツール | ✅ 日付ピッカーとカレンダーUI |
| **優先度自動調整** | 動的優先度管理 | ✅ 期限に基づく自動重要度設定 |
| **進捗追跡機能** | プロジェクト管理ダッシュボード | ✅ 期限に対する進捗率表示 |
| **期限統計分析** | 業績評価・改善提案 | ✅ 期限遵守率や遅延分析 |

### 💼 実務での価値

**なぜ期限管理を学ぶのか？**
- **プロジェクト成功**の鍵となる時間管理スキル
- **顧客満足度向上**（納期遵守）に直結する機能
- **チーム生産性向上**のための可視化・アラート機能
- **ビジネス分析**（遅延原因特定、改善提案）能力

---

<div class="deadline-hero">
  <h2>⏳ 時間の管理</h2>
  <p>期限を設定して効率的なタスク管理を実現しよう</p>
</div>

---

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

## 今日のゴール 🎯

**タスクに期限を設定して、期限切れタスクを視覚的に管理できるようにする**

<div class="highlight">
プロジェクト成功の鍵は時間管理！期限を可視化して効率的な作業を実現
</div>

---

## なぜこれを学ぶのか？ 🤔

<div class="concept-box">

**⏰ 時間管理の重要性**

プロジェクト成功の鍵は**時間管理**！

- 期限を可視化して優先順位を明確に
- 期限切れタスクを一目で把握
- チーム全体でスケジュール意識を共有

</div>

---

## 実装内容 🛠️

### 📊 Day 10 実装ステップ一覧

| カテゴリ | 内容 | 所要時間 |
|---------|------|----------|
| **データベース設計** | 期限日フィールドの追加 | 25分 |
| **日付処理** | 緊急度判定ロジック実装 | 40分 |
| **フォーム拡張** | 期限設定UI作成 | 30分 |
| **視覚化** | 期限バッジ・色分け表示 | 45分 |
| **フィルタリング** | 緊急度別絞り込み機能 | 35分 |
| **統計表示** | ダッシュボード期限統計 | 35分 |
| **アラート機能** | 期限切れ通知システム | 25分 |
| **合計** | - | **約235分** |

### 📅 期限管理機能概要

| 機能名 | 用途 | 実装方法 | 学習要素 |
|--------|------|----------|----------|
| **期限設定** | タスクに締切日を設定 | Date型フィールド | 日付型データベース設計 |
| **緊急度判定** | 期限までの日数で自動分類 | 計算プロパティ | ビジネスロジック実装 |
| **期限表示** | 視覚的な期限状態表示 | バッジ・色分けUI | 条件分岐表示ロジック |
| **期限フィルタ** | 緊急度別タスク絞り込み | クエリ条件分岐 | 複雑な検索条件 |
| **期限統計** | ダッシュボードでの集計表示 | 集計クエリ | データ分析・可視化 |
| **期限切れアラート** | 期限切れタスクの強調表示 | CSS・JavaScriptアラート | フロントエンド連携 |

### ⏳ 緊急度レベル分類

| 緊急度レベル | 期限までの日数 | 表示色 | 対応アクション |
|-------------|----------------|--------|----------------|
| **期限切れ** | 0日未満（過去） | 赤色（danger） | 即座に対応が必要 |
| **今日期限** | 0日（当日） | オレンジ（warning） | 本日中に完了 |
| **緊急** | 1-3日 | 黄色（warning） | 優先的に対応 |
| **注意** | 4-7日 | 青色（info） | 計画的に進行 |
| **通常** | 8日以上 | グレー（secondary） | 通常ペースで進行 |
| **期限なし** | 未設定 | ライトグレー（light） | 任意タイミング |

### 📊 期限統計・分析機能

| 統計項目 | 計算方法 | 表示形式 | 活用目的 |
|----------|----------|----------|----------|
| **期限切れ数** | due_date < today AND status != '完了' | 数値カード | 緊急対応必要数 |
| **今日期限** | due_date = today AND status != '完了' | 数値カード | 本日作業対象 |
| **今週期限** | due_date BETWEEN today AND +7days | リスト表示 | 週間計画立案 |
| **完了率推移** | 日別完了タスク数の推移 | 折れ線グラフ | 生産性分析 |
| **平均所要日数** | 作成から完了までの日数平均 | 統計値 | 見積もり精度向上 |
| **期限遵守率** | 期限内完了 ÷ 全完了タスク × 100 | パーセンテージ | パフォーマンス指標 |

### 🔍 フィルタリング・検索オプション

| フィルタ種別 | 条件 | SQL実装例 | 使用場面 |
|-------------|------|-----------|----------|
| **期限切れのみ** | due_date < today | WHERE due_date < CURDATE() | 緊急対応リスト |
| **今日期限** | due_date = today | WHERE due_date = CURDATE() | 本日作業予定 |
| **今週期限** | today <= due_date <= +7days | WHERE due_date BETWEEN CURDATE() AND DATE_ADD(CURDATE(), INTERVAL 7 DAY) | 週間計画 |
| **期限なし** | due_date IS NULL | WHERE due_date IS NULL | バックログ管理 |
| **完了済み除外** | status != '完了' | AND status != 'COMPLETED' | アクティブタスクのみ |

### ⚠️ エラーハンドリング・トラブルシューティング

| エラーケース | 原因 | 解決方法 | 予防策 |
|-------------|------|----------|--------|
| **過去日付設定エラー** | 過去の日付を期限に設定 | フォームバリデーション | 今日以降のみ選択可能 |
| **日付フォーマットエラー** | 不正な日付形式入力 | 型変換エラーハンドリング | HTML5 date input使用 |
| **緊急度計算エラー** | None値での計算処理 | None値チェック実装 | プロパティ内での条件分岐 |
| **タイムゾーン問題** | サーバーとクライアントの時差 | UTC統一・ローカル変換 | タイムゾーン設定明確化 |
| **パフォーマンス問題** | 大量データでの日付計算 | インデックス追加・クエリ最適化 | due_dateカラムにインデックス |
| **表示エラー** | 期限バッジが表示されない | テンプレート条件分岐修正 | デフォルト値設定 |

## 実装詳細

### ステップ 1: データベース設計の拡張

タスクテーブルに期限関連のフィールドを追加します。

```python
# app/models/task.py
from app import db
from datetime import datetime, date

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default='未着手')

    # 期限関連（新規追加）
    due_date = db.Column(db.Date, nullable=True)  # 期限日

    # 既存フィールド
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    assignee_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # リレーション
    creator = db.relationship('User', foreign_keys=[user_id], backref='created_tasks')
    assignee = db.relationship('User', foreign_keys=[assignee_id], backref='assigned_tasks')
    project = db.relationship('Project', backref='tasks')

    @property
    def is_overdue(self):
        """期限切れかどうかを判定"""
        if self.due_date and self.status != '完了':
            return date.today() > self.due_date
        return False

    @property
    def days_until_due(self):
        """期限までの日数を計算"""
        if self.due_date:
            delta = self.due_date - date.today()
            return delta.days
        return None

    @property
    def urgency_level(self):
        """緊急度レベルを返す"""
        days = self.days_until_due
        if days is None:
            return 'none'
        elif days < 0:
            return 'overdue'
        elif days == 0:
            return 'today'
        elif days <= 3:
            return 'urgent'
        elif days <= 7:
            return 'warning'
        else:
            return 'normal'
```

---

<div class="concept-box">

**📅 Python の日付処理**

**重要な概念**:

- `datetime`: 日時（時刻込み）
- `date`: 日付のみ
- `@property`: メソッドを属性のように使える

期限管理では「日付のみ」で十分なので`Date`型を使用！

</div>

---

### ステップ 2: データベースマイグレーション

```bash
# マイグレーションファイル作成
task db-migrate "Add due_date to tasks"
```

```python
# migrations/versions/xxx_add_due_date_to_tasks.py
def upgrade():
    # タスクテーブルにdue_dateカラムを追加
    op.add_column('task', sa.Column('due_date', sa.Date(), nullable=True))

def downgrade():
    # 元に戻す処理
    op.drop_column('task', 'due_date')
```

---

### ステップ 3: フォームの更新

期限設定フィールドを追加します。

```python
# app/forms/task.py
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, DateField, SubmitField
from wtforms.validators import DataRequired, Length, Optional
from datetime import date

class TaskForm(FlaskForm):
    title = StringField('タイトル', validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('説明')
    project_id = SelectField('プロジェクト', coerce=int, validators=[DataRequired()])
    assignee_id = SelectField('担当者', coerce=int, validators=[DataRequired()])

    # 期限設定（新規追加）
    due_date = DateField('期限日', validators=[Optional()], format='%Y-%m-%d')

    submit = SubmitField('保存')

    def __init__(self, *args, **kwargs):
        super(TaskForm, self).__init__(*args, **kwargs)

        # プロジェクト選択肢
        self.project_id.choices = [(0, '選択してください')] + [
            (p.id, p.name) for p in Project.query.all()
        ]

        # 担当者選択肢
        self.assignee_id.choices = [(0, '担当者未指定')] + [
            (u.id, u.username) for u in User.query.all()
        ]
```

---

<div class="example-box">

**💡 理解しやすい例え**

期限管理は**学校の課題提出期限**と同じです！

- 「提出日」= タスクの期限日
- 「準備期間」= 残り日数
- 「緊急度」= 提出までの切迫感

テストや宿題の締切を管理する感覚で理解できます！

</div>

---

### ステップ 4: ルートの更新

期限機能に対応したルートを実装します。

```python
# app/routes/task.py
from datetime import datetime

@task_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    form = TaskForm()

    if form.validate_on_submit():
        task = Task(
            title=form.title.data,
            description=form.description.data,
            project_id=form.project_id.data if form.project_id.data != 0 else None,
            assignee_id=form.assignee_id.data if form.assignee_id.data != 0 else None,
            due_date=form.due_date.data,  # 期限日を追加
            user_id=current_user.id
        )

        db.session.add(task)
        db.session.commit()

        flash('タスクが作成されました！', 'success')
        return redirect(url_for('task.list'))

    return render_template('task/create.html', form=form)

@task_bp.route('/list')
@login_required
def list():
    # フィルタリング
    assignee_filter = request.args.get('assignee', 'all')
    urgency_filter = request.args.get('urgency', 'all')

    query = Task.query

    # 担当者フィルタ
    if assignee_filter == 'me':
        query = query.filter(Task.assignee_id == current_user.id)
    elif assignee_filter == 'unassigned':
        query = query.filter(Task.assignee_id.is_(None))

    tasks = query.order_by(Task.due_date.asc()).all()

    # 緊急度フィルタ（Python側で処理）
    if urgency_filter == 'overdue':
        tasks = [t for t in tasks if t.is_overdue]
    elif urgency_filter == 'urgent':
        tasks = [t for t in tasks if t.urgency_level in ['urgent', 'today']]

    return render_template('task/list.html',
                         tasks=tasks,
                         current_filter=assignee_filter,
                         urgency_filter=urgency_filter)
```

---

### ステップ 5: テンプレートの更新

期限設定フィールドと期限表示を追加します。

```html
<!-- app/templates/task/create.html の一部 -->
<div class="row">
  <div class="col-md-4">
    <div class="mb-3">
      {{ form.project_id.label(class="form-label") }} {{
      form.project_id(class="form-select") }}
    </div>
  </div>
  <div class="col-md-4">
    <div class="mb-3">
      {{ form.assignee_id.label(class="form-label") }} {{
      form.assignee_id(class="form-select") }}
    </div>
  </div>
  <div class="col-md-4">
    <div class="mb-3">
      {{ form.due_date.label(class="form-label") }} {{
      form.due_date(class="form-control", type="date") }}
      <div class="form-text">期限を設定しない場合は空白にしてください</div>
    </div>
  </div>
</div>
```

---

### ステップ 6: タスク一覧での期限表示

期限情報を視覚的に表示します。

```html
<!-- app/templates/task/list.html の一部 -->
<table class="table table-hover">
    <thead class="table-dark">
        <tr>
            <th>タイトル</th>
            <th>プロジェクト</th>
            <th>担当者</th>
            <th>期限</th>
            <th>ステータス</th>
            <th>作成者</th>
            <th>操作</th>
        </tr>
    </thead>
    <tbody>
        {% for task in tasks %}
        <tr {% if task.is_overdue %}class="table-danger"{% elif task.urgency_level == 'urgent' %}class="table-warning"{% endif %}>
            <td>
                <a href="{{ url_for('task.detail', id=task.id) }}" class="text-decoration-none">
                    {{ task.title }}
                </a>
            </td>
            <td>
                {% if task.project %}
                    <span class="badge bg-info">{{ task.project.name }}</span>
                {% else %}
                    <span class="text-muted">未分類</span>
                {% endif %}
            </td>
            <td>
                {% if task.assignee %}
                    <span class="badge bg-success">
                        <i class="fas fa-user"></i> {{ task.assignee.username }}
                    </span>
                {% else %}
                    <span class="badge bg-secondary">未割り当て</span>
                {% endif %}
            </td>
            <td>
                {% if task.due_date %}
                    <div class="d-flex align-items-center">
                        <span class="me-2">{{ task.due_date.strftime('%Y-%m-%d') }}</span>
                        {% if task.is_overdue %}
                            <span class="badge bg-danger">
                                <i class="fas fa-exclamation-triangle"></i> 期限切れ
                            </span>
                        {% elif task.urgency_level == 'today' %}
                            <span class="badge bg-warning text-dark">
                                <i class="fas fa-clock"></i> 今日
                            </span>
                        {% elif task.urgency_level == 'urgent' %}
                            <span class="badge bg-warning text-dark">
                                <i class="fas fa-clock"></i> {{ task.days_until_due }}日
                            </span>
                        {% elif task.days_until_due is not none %}
                            <span class="badge bg-light text-dark">
                                <i class="fas fa-calendar"></i> {{ task.days_until_due }}日
                            </span>
                        {% endif %}
                    </div>
                {% else %}
                    <span class="text-muted">期限なし</span>
                {% endif %}
            </td>
            <td>
                <span class="badge bg-primary">{{ task.status }}</span>
            </td>
            <td>{{ task.creator.username }}</td>
            <td>
                <a href="{{ url_for('task.edit', id=task.id) }}" class="btn btn-sm btn-outline-primary">編集</a>
            </td>
        </tr>
        {% endfor %}
    </tbody>
</table>
```

---

### ステップ 7: 緊急度フィルタの追加

```html
<!-- app/templates/task/list.html のフィルタ部分 -->
<div class="row mb-3">
  <div class="col-md-8">
    <h2>タスク一覧</h2>
  </div>
  <div class="col-md-4">
    <!-- 担当者フィルタ -->
    <div class="btn-group mb-2" role="group">
      <a
        href="{{ url_for('task.list', assignee='all', urgency=urgency_filter) }}"
        class="btn btn-sm {% if current_filter == 'all' %}btn-primary{% else %}btn-outline-primary{% endif %}"
      >
        すべて
      </a>
      <a
        href="{{ url_for('task.list', assignee='me', urgency=urgency_filter) }}"
        class="btn btn-sm {% if current_filter == 'me' %}btn-primary{% else %}btn-outline-primary{% endif %}"
      >
        自分の担当
      </a>
      <a
        href="{{ url_for('task.list', assignee='unassigned', urgency=urgency_filter) }}"
        class="btn btn-sm {% if current_filter == 'unassigned' %}btn-primary{% else %}btn-outline-primary{% endif %}"
      >
        未割り当て
      </a>
    </div>

    <!-- 緊急度フィルタ -->
    <div class="btn-group" role="group">
      <a
        href="{{ url_for('task.list', assignee=current_filter, urgency='all') }}"
        class="btn btn-sm {% if urgency_filter == 'all' %}btn-success{% else %}btn-outline-success{% endif %}"
      >
        全期限
      </a>
      <a
        href="{{ url_for('task.list', assignee=current_filter, urgency='overdue') }}"
        class="btn btn-sm {% if urgency_filter == 'overdue' %}btn-danger{% else %}btn-outline-danger{% endif %}"
      >
        期限切れ
      </a>
      <a
        href="{{ url_for('task.list', assignee=current_filter, urgency='urgent') }}"
        class="btn btn-sm {% if urgency_filter == 'urgent' %}btn-warning{% else %}btn-outline-warning{% endif %}"
      >
        緊急
      </a>
    </div>
  </div>
</div>
```

---

### ステップ 8: ダッシュボードでの期限統計

ダッシュボードに期限関連の統計を表示します。

```python
# app/routes/dashboard.py
from datetime import date, timedelta

@dashboard_bp.route('/')
@login_required
def index():
    # 基本統計
    total_tasks = Task.query.count()
    completed_tasks = Task.query.filter_by(status='完了').count()
    my_tasks = Task.query.filter_by(assignee_id=current_user.id).count()

    # 期限関連統計
    today = date.today()

    # 期限切れタスク
    overdue_tasks = Task.query.filter(
        Task.due_date < today,
        Task.status != '完了'
    ).count()

    # 今日期限のタスク
    today_due_tasks = Task.query.filter(
        Task.due_date == today,
        Task.status != '完了'
    ).count()

    # 3日以内の緊急タスク
    urgent_deadline = today + timedelta(days=3)
    urgent_tasks = Task.query.filter(
        Task.due_date <= urgent_deadline,
        Task.due_date >= today,
        Task.status != '完了'
    ).count()

    return render_template('dashboard/index.html',
                         total_tasks=total_tasks,
                         completed_tasks=completed_tasks,
                         my_tasks=my_tasks,
                         overdue_tasks=overdue_tasks,
                         today_due_tasks=today_due_tasks,
                         urgent_tasks=urgent_tasks)
```

---

### ステップ 9: ダッシュボードテンプレートの更新

```html
<!-- app/templates/dashboard/index.html の一部 -->
<div class="row">
  <!-- 既存の統計カード -->
  <div class="col-md-3">
    <div class="card text-white bg-primary mb-3">
      <div class="card-body">
        <h5 class="card-title">総タスク数</h5>
        <h2>{{ total_tasks }}</h2>
      </div>
    </div>
  </div>

  <!-- 期限関連の統計カード -->
  <div class="col-md-3">
    <div class="card text-white bg-danger mb-3">
      <div class="card-body">
        <h5 class="card-title">期限切れ</h5>
        <h2>{{ overdue_tasks }}</h2>
        <small>対応が必要です</small>
      </div>
    </div>
  </div>

  <div class="col-md-3">
    <div class="card text-white bg-warning mb-3">
      <div class="card-body">
        <h5 class="card-title">今日期限</h5>
        <h2>{{ today_due_tasks }}</h2>
        <small>本日中に完了</small>
      </div>
    </div>
  </div>

  <div class="col-md-3">
    <div class="card text-white bg-info mb-3">
      <div class="card-body">
        <h5 class="card-title">緊急(3日以内)</h5>
        <h2>{{ urgent_tasks }}</h2>
        <small>優先的に対応</small>
      </div>
    </div>
  </div>
</div>
```

---

## ポイント解説

<div class="concept-box">

**📅 日付処理の重要ポイント**

1. **型の使い分け**: `Date`型で日付のみ管理
2. **@property**: 計算結果を属性のように使用
3. **条件分岐**: 緊急度に応じた UI 表示
4. **SQL クエリ**: 日付条件での絞り込み

</div>

---

<div class="checkpoint">

**✅ 動作確認のチェックポイント**

1. タスク作成時に期限日を設定できるか
2. 期限切れタスクが赤色で表示されるか
3. 緊急度フィルタが動作するか
4. ダッシュボードで期限統計が表示されるか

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

1. http://localhost:5000/task/create で期限設定ができる
2. タスク一覧で期限バッジが表示される
3. 期限切れタスクが赤色で表示される
4. ダッシュボードで期限統計が確認できる

---

## まとめ

- **データベース設計**: Date 型での期限管理
- **ビジネスロジック**: @property で緊急度判定
- **UI 改善**: 色分けとバッジで視覚的な情報提供
- **統計機能**: ダッシュボードでの期限状況把握

**明日**: 時間計測機能でさらに詳細な作業管理を実現！

---

### 🧠 理解度チェック（5分）

以下の質問に答えて、今日の学習内容を確認しましょう：

| 質問 | 回答欄 | 解答例 |
|------|--------|--------|
| 日時データを扱うSQLAlchemyのフィールドタイプは？ | _____________ | DateTime |
| 期限切れかどうかを判定するPythonの仕組みは？ | _____________ | @property |
| 日付入力を便利にするフォームフィールドは？ | _____________ | DateField |
| 期限が近いタスクを絞り込むクエリ条件は？ | _____________ | due_date <= datetime.now() |
| 期限の緊急度を色で表現するUI手法は？ | _____________ | CSSクラス・バッジ |

### ✅ セルフチェックリスト

今日の学習で以下ができるようになったかチェック：
- [ ] 期限設定機能を実装できる
- [ ] DateTimeFieldで日時データを扱える
- [ ] 期限切れ判定のロジックが作れる
- [ ] 緊急度による色分け表示ができる
- [ ] 期限別のタスクフィルタリングができる
- [ ] ダッシュボードに期限統計を表示できる
- [ ] 日付ピッカーでユーザビリティを向上できる
- [ ] 期限アラート機能の重要性が理解できた
- [ ] 時間管理の可視化効果が分かった
- [ ] 明日の時間計測機能が楽しみになった

**実務レベル到達度**: 今日の内容で、時間を意識したプロジェクト管理ツールが作れるレベルに到達しました！

**⏰ 期限管理機能完成！時間を意識したタスク管理ができるようになりました！**
