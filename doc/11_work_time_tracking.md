---
marp: true
theme: default
class:
  - lead
  - invert

style: |
  .time-hero {
    background: linear-gradient(135deg, #8b5cf6 0%, #a855f7 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin: 20px 0;
    text-align: center;
    box-shadow: 0 8px 32px rgba(139, 92, 246, 0.3);
  }
  .feature-card {
    background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
    border: 2px solid #8b5cf6;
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
  .productivity {
    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    color: white;
    padding: 20px;
    border-radius: 10px;
    margin: 15px 0;
  }
---

# Day 11: ⏱️ 時間計測機能

<div class="time-hero">
  <h2>📊 生産性の可視化</h2>
  <p>作業時間を記録して効率的な働き方を実現しよう</p>
</div>

---

### 🎯 今日の学習目標

この1日の学習を完了すると、以下のスキルが身につきます：

| 学習目標 | 実務での活用場面 | 習得レベル |
|---------|---------------|----------|
| **時間トラッキングモデル** | 勤怠管理システム | ✅ 開始・終了時刻記録と経過時間計算 |
| **タイマー機能実装** | ポモドーロタイマーアプリ | ✅ スタート・ストップ・一時停止機能 |
| **時間集計・統計** | プロジェクト工数管理 | ✅ 日別・週別・月別の作業時間分析 |
| **生産性レポート** | 個人・チームのパフォーマンス評価 | ✅ グラフやチャートでの可視化 |
| **自動休憩提案** | 働き方改革・健康管理 | ✅ 長時間作業の警告機能 |
| **プロジェクト工数管理** | 顧客への請求・原価管理 | ✅ プロジェクト別の時間集計 |

### 💼 実務での価値

**なぜ時間計測機能を学ぶのか？**
- **生産性向上**（時間の可視化で無駄を発見）
- **プロジェクト管理**（実績と予算の管理）
- **働き方改革**（ワークライフバランス改善）
- **ビジネス分析**（時間当たりの収益性分析）

---

## 今日学ぶこと 🎯

タスクの作業時間を記録して、生産性と工数管理ができるようにする

---

### 📊 実装ステップ一覧

| パート | 内容 | ステップ数 | 所要時間 |
|--------|------|-----------|----------|
| **Part 1** | 時間記録フォーム確認 | 2ステップ | 15分 |
| **Part 2** | クイック時間記録 | 2ステップ | 10分 |
| **Part 3** | 時間統計表示 | 3ステップ | 20分 |
| **Part 4** | データベース設計 | 2ステップ | 15分 |
| **Part 5** | UI表示改善 | 3ステップ | 25分 |
| **合計** | - | **12ステップ** | **約85分** |

---

### 🕐 時間計測機能概要

| 機能名 | 用途 | 実装方法 | データ形式 |
|--------|------|----------|------------|
| **作業時間記録** | 詳細な時間入力 | フォーム入力 | 小数点（時間） |
| **クイック記録** | 定型時間選択 | ドロップダウン | 選択式（30分〜4時間） |
| **時間統計** | 総作業時間表示 | データベース集計 | 時間・分形式 |
| **履歴表示** | 作業記録一覧 | テーブル表示 | 日時・時間・内容 |

---

### 📈 時間管理システム設計

| 項目 | 詳細 | 備考 |
|------|------|------|
| **データ保存単位** | 分単位（integer） | 計算処理の効率化 |
| **入力方法** | 時間・分の分離入力 | ユーザビリティ重視 |
| **表示形式** | 読みやすい時間表記 | 「2時間30分」形式 |
| **集計方法** | SQL SUM関数活用 | パフォーマンス最適化 |

---

## なぜこれを学ぶのか？

実際の仕事で最も重要な**工数管理**を学びます！

作業時間を記録することで：

- 実際の作業時間を正確に把握
- 見積もり精度の向上
- 生産性の可視化
- プロジェクトコスト管理の基礎

---

## 実装内容

### ステップ 1: 時間記録フォームの確認

既に実装済みの時間記録フォームを確認します。

```python
# app/forms/task.py の TimeTrackingForm
class TimeTrackingForm(FlaskForm):
    hours = DecimalField('作業時間（時間）',
                        validators=[Optional(), NumberRange(min=0, max=24)],
                        places=1,
                        default=0)
    description = TextAreaField('作業内容')
    submit = SubmitField('時間を記録')
```

### ステップ 2: 時間記録機能の動作確認

タスクの作業時間記録機能を動作確認します。

1. タスク詳細ページから「作業時間記録」ボタンをクリック
2. 作業時間（小数点可）と作業内容を入力
3. 記録ボタンで保存

**重要ポイント**：

- 時間は小数点で入力可能（例：1.5 時間）
- 作業内容は任意ですが、後で見返せるよう具体的に記録

---

### ステップ 3: クイック時間記録の確認

既に実装済みのクイック時間記録機能を確認します。

```python
# app/forms/task.py の QuickTimeForm
class QuickTimeForm(FlaskForm):
    quick_time = SelectField('クイック時間',
                           choices=[('0.5', '30分'), ('1', '1時間'), ('2', '2時間'), ('4', '4時間')],
                           validators=[Optional()])
    submit = SubmitField('記録')
```

**使い方**：

- よく使う時間をワンクリックで記録
- 30 分、1 時間、2 時間、4 時間から選択

---

### ステップ 4: 時間統計の確認

記録した時間がどのように表示されるか確認します。

**タスク詳細画面**：

- 総作業時間と記録履歴が表示
- 各作業記録の日時・時間・内容

**タスク一覧画面**：

- 各タスクの作業時間バッジ表示

---

    def formatted_duration(self):
        """作業時間を読みやすい形式で返す"""
        if not self.duration_minutes:
            return "0分"

        hours = self.duration_minutes // 60
        ## ポイント解説

**時間管理システムの重要な概念**

1. **時間の単位**: 時間単位（小数点）で記録、管理画面では分かりやすく表示
2. **作業記録**: いつ・誰が・何を・どのくらい作業したかを記録
3. **統計表示**: 個人とプロジェクト単位での時間集計
4. **生産性指標**: 時間当たりの成果物を測定可能に

時間管理は勉強記録と似ています！毎日の学習時間を記録することで、プロジェクトの進捗が見えてきます。

---

## 今日の成果確認

このステップで学んだ機能の動作確認：

| 確認項目 | URL | 期待する動作 |
|---------|-----|-------------|
| **時間記録機能** | http://localhost:5000/tasks/1/time-tracking | 時間記録ができる |
| **統計表示** | タスク詳細ページ | 作業時間統計が表示される |
| **ダッシュボード** | http://localhost:5000/dashboard | 個人の作業時間が確認できる |
| **入力検証** | 時間記録フォーム | 時間の入力検証が正しく動作する |

---

## まとめ

- **時間記録**: 作業時間を簡単に記録できるフォーム機能
- **統計表示**: タスク・個人・プロジェクト単位での時間集計
- **生産性管理**: 実際の作業時間から生産性を可視化
- **工数管理**: 実務で重要な時間管理の基礎を習得

明日は検索・絞り込み機能で大量のタスクを効率管理します！

````

---

<div class="concept-box">

**⏰ 時間データの設計思想**

**効率的な時間管理**:

- `start_time/end_time`: 正確な作業期間
- `duration_minutes`: 計算済みの作業時間（分単位）
- `description`: 何をしたかの記録

分単位で保存して、表示時に時間単位に変換！

</div>

---

### ステップ 2: Task モデルの拡張

タスクに作業時間の集計機能を追加します。

```python
# app/models/task.py に追加
from sqlalchemy import func

class Task(db.Model):
    # ... 既存のフィールド ...

    @property
    def total_work_minutes(self):
        """総作業時間（分）を計算"""
        total = db.session.query(func.sum(WorkTime.duration_minutes)).filter(
            WorkTime.task_id == self.id
        ).scalar()
        return total or 0

    @property
    def total_work_hours(self):
        """総作業時間（時間）を計算"""
        return round(self.total_work_minutes / 60, 2)

    @property
    def formatted_total_work_time(self):
        """総作業時間を読みやすい形式で返す"""
        minutes = self.total_work_minutes
        if minutes == 0:
            return "0分"

        hours = minutes // 60
        remaining_minutes = minutes % 60

        if hours > 0:
            return f"{hours}時間{remaining_minutes}分" if remaining_minutes > 0 else f"{hours}時間"
        else:
            return f"{remaining_minutes}分"
````

---

### ステップ 3: データベースマイグレーション

```bash
# マイグレーションファイル作成
task db-migrate "Add work_time model"
```

```python
# migrations/versions/xxx_add_work_time_model.py
def upgrade():
    # work_timeテーブルを作成
    op.create_table('work_time',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('task_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('start_time', sa.DateTime(), nullable=False),
        sa.Column('end_time', sa.DateTime(), nullable=True),
        sa.Column('duration_minutes', sa.Integer(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['task_id'], ['task.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

def downgrade():
    op.drop_table('work_time')
```

---

### ステップ 4: 時間記録フォーム

時間を記録するためのフォームを作成します。

```python
# app/forms/task.py（時間追跡フォームを追加）
from flask_wtf import FlaskForm
from wtforms import HiddenField, IntegerField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, NumberRange

class WorkTimeForm(FlaskForm):
    task_id = HiddenField('タスクID', validators=[DataRequired()])
    hours = IntegerField('時間', validators=[DataRequired(), NumberRange(min=0, max=24)], default=0)
    minutes = IntegerField('分', validators=[DataRequired(), NumberRange(min=0, max=59)], default=0)
    description = TextAreaField('作業内容', validators=[DataRequired()])
    submit = SubmitField('時間を記録')

    def validate(self):
        """時間と分の組み合わせをチェック"""
        if not super().validate():
            return False

        if self.hours.data == 0 and self.minutes.data == 0:
            self.minutes.errors.append('作業時間を入力してください')
            return False

        return True

    @property
    def total_minutes(self):
        """合計時間を分で返す"""
        return (self.hours.data or 0) * 60 + (self.minutes.data or 0)
```

---

<div class="example-box">

**💡 理解しやすい例え**

時間計測は**勉強時間の記録**と同じです！

- 「勉強時間」= 作業時間
- 「学習内容」= 作業内容の説明
- 「総勉強時間」= タスクの総作業時間

毎日の学習を記録して成長を追跡する仕組みです！

</div>

---

### ステップ 5: 時間記録ルートの実装

```python
# app/routes/task.py（時間記録機能を追加）
from flask import Blueprint, render_template, flash, redirect, url_for, request
from flask_login import login_required, current_user
from app import db
from app.models.timelog import TimeLog
from app.models.task import Task
from app.forms.task import WorkTimeForm
from datetime import datetime

# 既存のtask_bpに追加
@task_bp.route('/time-log/<int:task_id>', methods=['GET', 'POST'])
@login_required
def add(task_id):
    task = Task.query.get_or_404(task_id)
    form = WorkTimeForm()
    form.task_id.data = task_id

    if form.validate_on_submit():
        # 作業時間記録を作成
        work_time = WorkTime(
            task_id=task_id,
            user_id=current_user.id,
            start_time=datetime.utcnow(),  # 簡易実装：記録時点を開始時間とする
            duration_minutes=form.total_minutes,
            description=form.description.data
        )

        db.session.add(work_time)
        db.session.commit()

        flash(f'{work_time.formatted_duration}の作業時間を記録しました！', 'success')
        return redirect(url_for('task.detail', id=task_id))

    return render_template('work_time/add.html', form=form, task=task)

@work_time_bp.route('/list/<int:task_id>')
@login_required
def list_by_task(task_id):
    task = Task.query.get_or_404(task_id)
    work_times = WorkTime.query.filter_by(task_id=task_id).order_by(WorkTime.created_at.desc()).all()

    return render_template('work_time/list.html', task=task, work_times=work_times)
```

---

### ステップ 6: 時間記録テンプレート

```html
<!-- app/templates/work_time/add.html -->
{% extends "base.html" %} {% block content %}
<div class="container mt-4">
  <div class="row justify-content-center">
    <div class="col-md-6">
      <div class="card">
        <div class="card-header">
          <h4>作業時間の記録</h4>
          <p class="mb-0 text-muted">{{ task.title }}</p>
        </div>
        <div class="card-body">
          <form method="POST">
            {{ form.hidden_tag() }}

            <div class="mb-3">
              <label class="form-label">作業時間</label>
              <div class="row">
                <div class="col-6">
                  {{ form.hours.label(class="form-label") }} {{
                  form.hours(class="form-control") }}
                </div>
                <div class="col-6">
                  {{ form.minutes.label(class="form-label") }} {{
                  form.minutes(class="form-control") }}
                </div>
              </div>
              {% if form.hours.errors or form.minutes.errors %}
              <div class="text-danger mt-1">
                {% for error in form.hours.errors + form.minutes.errors %} {{
                error }} {% endfor %}
              </div>
              {% endif %}
            </div>

            <div class="mb-3">
              {{ form.description.label(class="form-label") }} {{
              form.description(class="form-control", rows="4",
              placeholder="何を作業しましたか？") }} {% if
              form.description.errors %}
              <div class="text-danger">
                {% for error in form.description.errors %}{{ error }}{% endfor
                %}
              </div>
              {% endif %}
            </div>

            <div class="d-grid gap-2">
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
    </div>
  </div>
</div>
{% endblock %}
```

---

### ステップ 7: タスク詳細での時間表示

タスク詳細ページに作業時間情報を追加します。

```html
<!-- app/templates/task/detail.html の一部 -->
<div class="row">
  <div class="col-md-8">
    <!-- 既存のタスク詳細 -->
    <div class="card">
      <div class="card-header">
        <h3>{{ task.title }}</h3>
      </div>
      <div class="card-body">
        <!-- 既存の内容 -->

        <!-- 作業時間セクション（新規追加） -->
        <hr />
        <div class="d-flex justify-content-between align-items-center mb-3">
          <h5>作業時間記録</h5>
          <a
            href="{{ url_for('work_time.add', task_id=task.id) }}"
            class="btn btn-primary btn-sm"
          >
            <i class="fas fa-plus"></i> 時間を記録
          </a>
        </div>

        <div class="row mb-3">
          <div class="col-6">
            <div class="text-center p-3 bg-light rounded">
              <h6 class="text-muted">総作業時間</h6>
              <h4 class="text-primary">{{ task.formatted_total_work_time }}</h4>
            </div>
          </div>
          <div class="col-6">
            <div class="text-center p-3 bg-light rounded">
              <h6 class="text-muted">記録回数</h6>
              <h4 class="text-info">{{ task.work_times|length }}回</h4>
            </div>
          </div>
        </div>

        {% if task.work_times %}
        <div class="mb-3">
          <h6>最近の作業記録</h6>
          {% for work_time in task.work_times[:3] %}
          <div class="border rounded p-2 mb-2">
            <div class="d-flex justify-content-between">
              <span class="fw-bold">{{ work_time.formatted_duration }}</span>
              <span class="text-muted"
                >{{ work_time.created_at.strftime('%Y-%m-%d %H:%M') }}</span
              >
            </div>
            <div class="text-muted small">{{ work_time.user.username }}</div>
            <div>{{ work_time.description }}</div>
          </div>
          {% endfor %} {% if task.work_times|length > 3 %}
          <a
            href="{{ url_for('work_time.list_by_task', task_id=task.id) }}"
            class="btn btn-outline-info btn-sm"
          >
            すべての作業記録を見る
          </a>
          {% endif %}
        </div>
        {% else %}
        <div class="text-center text-muted py-3">
          まだ作業時間が記録されていません
        </div>
        {% endif %}
      </div>
    </div>
  </div>

  <div class="col-md-4">
    <!-- 既存のサイドバー -->
  </div>
</div>
```

---

### ステップ 8: タスク一覧での作業時間表示

```html
<!-- app/templates/task/list.html のテーブルに作業時間カラムを追加 -->
<table class="table table-hover">
  <thead class="table-dark">
    <tr>
      <th>タイトル</th>
      <th>プロジェクト</th>
      <th>担当者</th>
      <th>期限</th>
      <th>作業時間</th>
      <th>ステータス</th>
      <th>操作</th>
    </tr>
  </thead>
  <tbody>
    {% for task in tasks %}
    <tr>
      <!-- 既存のカラム -->

      <td>
        {% if task.total_work_minutes > 0 %}
        <span class="badge bg-success">
          <i class="fas fa-clock"></i> {{ task.formatted_total_work_time }}
        </span>
        {% else %}
        <span class="text-muted">未記録</span>
        {% endif %}
      </td>

      <!-- 既存のカラム -->

      <td>
        <div class="btn-group" role="group">
          <a
            href="{{ url_for('task.detail', id=task.id) }}"
            class="btn btn-sm btn-outline-info"
            >詳細</a
          >
          <a
            href="{{ url_for('work_time.add', task_id=task.id) }}"
            class="btn btn-sm btn-outline-success"
            >記録</a
          >
          <a
            href="{{ url_for('task.edit', id=task.id) }}"
            class="btn btn-sm btn-outline-primary"
            >編集</a
          >
        </div>
      </td>
    </tr>
    {% endfor %}
  </tbody>
</table>
```

---

### ステップ 9: ダッシュボードでの作業時間統計

```python
# app/routes/dashboard.py に作業時間統計を追加
from app.models.work_time import WorkTime
from sqlalchemy import func
from datetime import date, timedelta

@dashboard_bp.route('/')
@login_required
def index():
    # 既存の統計...

    # 作業時間統計
    today = date.today()
    week_start = today - timedelta(days=today.weekday())

    # 今日の作業時間
    today_work_minutes = db.session.query(func.sum(WorkTime.duration_minutes)).filter(
        WorkTime.user_id == current_user.id,
        func.date(WorkTime.created_at) == today
    ).scalar() or 0

    # 今週の作業時間
    week_work_minutes = db.session.query(func.sum(WorkTime.duration_minutes)).filter(
        WorkTime.user_id == current_user.id,
        func.date(WorkTime.created_at) >= week_start
    ).scalar() or 0

    # 総作業時間
    total_work_minutes = db.session.query(func.sum(WorkTime.duration_minutes)).filter(
        WorkTime.user_id == current_user.id
    ).scalar() or 0

    return render_template('dashboard/index.html',
                         # 既存の変数...
                         today_work_hours=round(today_work_minutes / 60, 1),
                         week_work_hours=round(week_work_minutes / 60, 1),
                         total_work_hours=round(total_work_minutes / 60, 1))
```

---

### ステップ 10: ダッシュボードテンプレートの更新

```html
<!-- app/templates/dashboard/index.html に作業時間統計カードを追加 -->
<div class="row mb-4">
  <div class="col-md-12">
    <h4>作業時間統計</h4>
  </div>
</div>

<div class="row">
  <div class="col-md-4">
    <div class="card text-white bg-success mb-3">
      <div class="card-body">
        <h5 class="card-title">今日の作業時間</h5>
        <h2>{{ today_work_hours }}時間</h2>
        <small>頑張っていますね！</small>
      </div>
    </div>
  </div>

  <div class="col-md-4">
    <div class="card text-white bg-info mb-3">
      <div class="card-body">
        <h5 class="card-title">今週の作業時間</h5>
        <h2>{{ week_work_hours }}時間</h2>
        <small>継続は力なり</small>
      </div>
    </div>
  </div>

  <div class="col-md-4">
    <div class="card text-white bg-primary mb-3">
      <div class="card-body">
        <h5 class="card-title">総作業時間</h5>
        <h2>{{ total_work_hours }}時間</h2>
        <small>積み重ねた成果</small>
      </div>
    </div>
  </div>
</div>
```

---

## ポイント解説

<div class="concept-box">

**⏱️ 時間管理システムの設計**

1. **正規化設計**: WorkTime モデルで作業履歴を管理
2. **集計処理**: SQL の SUM 関数で効率的な時間計算
3. **ユーザビリティ**: 時間・分の直感的入力
4. **可視化**: ダッシュボードでの統計表示

</div>

---

<div class="checkpoint">

**✅ 動作確認のチェックポイント**

1. タスク詳細から作業時間を記録できるか
2. 記録した時間がタスク一覧に反映されるか
3. ダッシュボードで作業時間統計が表示されるか
4. 時間の入力検証が正しく動作するか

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

1. http://localhost:5000/work-time/add/1 で時間記録ができる
2. タスク詳細で作業時間統計が表示される
3. ダッシュボードで個人の作業時間が確認できる
4. 作業記録の一覧表示が動作する

---

## まとめ

- **データモデル**: 作業時間記録のための正規化設計
- **集計処理**: SQLite での効率的な時間計算
- **UI/UX**: 直感的な時間入力インターフェース
- **統計表示**: 個人とプロジェクトの生産性可視化

**明日**: 検索・絞り込み機能で大量のタスクを効率管理！

---

### 🧠 理解度チェック（5分）

以下の質問に答えて、今日の学習内容を確認しましょう：

| 質問 | 回答欄 | 解答例 |
|------|--------|--------|
| 時間記録を保存するデータベースモデルは？ | _____________ | TimeEntry |
| 作業時間を集計するSQLAlchemyの関数は？ | _____________ | func.sum() |
| 小数点で時間を扱うフィールドタイプは？ | _____________ | Float |
| タスク別の総作業時間を取得するクエリは？ | _____________ | group_by(task_id) |
| 生産性向上のための時間可視化の目的は？ | _____________ | 無駄の発見・改善 |

### ✅ セルフチェックリスト

今日の学習で以下ができるようになったかチェック：
- [ ] 時間記録機能を実装できる
- [ ] 作業時間の集計・統計が取れる
- [ ] 時間データを適切に保存・取得できる
- [ ] クイック時間記録機能が作れる
- [ ] 時間統計をダッシュボードに表示できる
- [ ] プロジェクト別の工数管理ができる
- [ ] 生産性レポートの重要性が理解できた
- [ ] 時間の可視化効果が分かった
- [ ] 働き方改革への応用が理解できた
- [ ] 明日の検索機能が楽しみになった

**実務レベル到達度**: 今日の内容で、本格的な工数管理システムが作れるレベルに到達しました！

**⏱️ 時間計測機能完成！生産性の見える化ができるようになりました！**
