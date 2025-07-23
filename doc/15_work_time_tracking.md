# Day 15: ⏱️ 「時間を記録しよう！」作業時間機能

---

## 今日のゴール

タスクの作業時間を入力・表示する機能を完成させ、「どれだけ頑張ったか」を数値で実感できるシステムを作る

---

## なぜこれを学ぶのか？

作業時間を記録することで、「今日は 3 時間も頑張った！」という達成感や、「この作業、思ったより時間かかるな」という気づきが得られます。時間管理能力の向上にもつながる重要な機能です。

**例え話**: 運動時間を記録するフィットネスアプリのように、作業時間を可視化することで頑張りが実感でき、継続のモチベーションが生まれます。

---

## 実装内容

### 1. 作業時間記録モデルの作成

```python
# app/models/work_log.py
"""
Day 15: 作業時間記録機能

【初心者向け解説】
このファイルでは、タスクに対する作業時間を記録するモデルを定義します。

WorkLog = 「いつ」「どのタスクに」「何時間」作業したかの記録
例：2024年1月15日にタスクAに2.5時間作業した
"""

from datetime import datetime
from sqlalchemy import Integer, Float, DateTime, Text, ForeignKey
from sqlalchemy.orm import mapped_column, relationship

from app import db


class WorkLog(db.Model):
    """作業時間記録モデル"""
    __tablename__ = 'work_logs'

    id = mapped_column(Integer, primary_key=True)

    # どのタスクの作業か
    task_id = mapped_column(Integer, ForeignKey('tasks.id'), nullable=False)
    task = relationship('Task', backref='work_logs')

    # 誰の作業か
    user_id = mapped_column(Integer, ForeignKey('users.id'), nullable=False)
    user = relationship('User', backref='work_logs')

    # 作業時間（時間単位、小数点OK）
    hours = mapped_column(Float, nullable=False, default=0.0)

    # 作業内容の簡単な説明
    description = mapped_column(Text)

    # 作業日（記録日とは別に設定可能）
    work_date = mapped_column(DateTime, nullable=False, default=datetime.utcnow)

    # 記録作成日時
    created_at = mapped_column(DateTime, default=datetime.utcnow)
    updated_at = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<WorkLog {self.user.name}: {self.hours}h on {self.task.title}>'

    @property
    def formatted_hours(self):
        """時間を見やすい形式で表示"""
        if self.hours >= 1:
            return f"{self.hours:.1f}時間"
        else:
            minutes = int(self.hours * 60)
            return f"{minutes}分"

    @property
    def work_date_str(self):
        """作業日を文字列で表示"""
        return self.work_date.strftime('%Y年%m月%d日')
```

### 2. Task モデルに作業時間関連の機能を追加

```python
# app/models/task.py に追加
from sqlalchemy import func

class Task(db.Model):
    # ... 既存のフィールド ...

    @property
    def total_work_hours(self):
        """このタスクの総作業時間"""
        result = db.session.query(func.sum(WorkLog.hours)).filter_by(task_id=self.id).scalar()
        return result or 0.0

    @property
    def formatted_total_hours(self):
        """総作業時間を見やすい形式で表示"""
        total = self.total_work_hours
        if total >= 1:
            return f"{total:.1f}時間"
        elif total > 0:
            minutes = int(total * 60)
            return f"{minutes}分"
        else:
            return "未記録"

    @property
    def latest_work_log(self):
        """最新の作業記録"""
        return WorkLog.query.filter_by(task_id=self.id).order_by(WorkLog.created_at.desc()).first()
```

### 3. 作業時間記録フォームの作成

```python
# app/forms/work_log.py
"""
作業時間記録用のフォーム

【初心者向け解説】
作業時間を入力するためのフォームを定義します。
"""

from flask_wtf import FlaskForm
from wtforms import FloatField, TextAreaField, DateTimeField, HiddenField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Optional, Length
from wtforms.widgets import DateTimeLocalInput
from datetime import datetime


class WorkLogForm(FlaskForm):
    """作業時間記録フォーム"""

    # 作業時間（0.1時間から24時間まで）
    hours = FloatField(
        '作業時間（時間）',
        validators=[
            DataRequired(message='作業時間を入力してください'),
            NumberRange(min=0.1, max=24, message='0.1時間から24時間の間で入力してください')
        ],
        render_kw={
            'class': 'form-control',
            'placeholder': '例: 2.5（2時間30分）',
            'step': '0.1'
        }
    )

    # 作業内容
    description = TextAreaField(
        '作業内容',
        validators=[
            Optional(),
            Length(max=500, message='500文字以内で入力してください')
        ],
        render_kw={
            'class': 'form-control',
            'rows': 3,
            'placeholder': '何をしたかを簡単に記録しておきましょう（任意）'
        }
    )

    # 作業日（デフォルトは今日）
    work_date = DateTimeField(
        '作業日',
        validators=[DataRequired(message='作業日を選択してください')],
        default=datetime.now,
        widget=DateTimeLocalInput(),
        render_kw={'class': 'form-control'}
    )

    # 対象タスクID（隠し項目）
    task_id = HiddenField()

    submit = SubmitField('⏱️ 作業時間を記録', render_kw={'class': 'btn btn-primary'})


class QuickWorkLogForm(FlaskForm):
    """クイック作業時間記録フォーム（よく使う時間のプリセット用）"""

    hours = HiddenField()
    task_id = HiddenField()
    description = HiddenField()

    submit = SubmitField('記録', render_kw={'class': 'btn btn-sm btn-outline-primary'})
```

### 4. 作業時間記録ルートの実装

```python
# app/routes/work_log.py
"""
Day 15: 作業時間記録機能のルート

【初心者向け解説】
作業時間の記録、表示、統計に関するURL（ルート）を定義します。
"""

from datetime import datetime, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from sqlalchemy import func, desc

from app import db
from app.models.work_log import WorkLog
from app.models.task import Task
from app.models.project import Project
from app.forms.work_log import WorkLogForm, QuickWorkLogForm

work_log_bp = Blueprint('work_log', __name__, url_prefix='/work-logs')


@work_log_bp.route('/')
@login_required
def index():
    """
    作業時間記録一覧ページ

    自分の作業記録を時系列で表示
    """
    page = request.args.get('page', 1, type=int)
    per_page = 20

    work_logs = WorkLog.query.filter_by(user_id=current_user.id)\
        .order_by(WorkLog.work_date.desc(), WorkLog.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)

    # 今週の作業時間統計
    today = datetime.now().date()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)

    this_week_hours = db.session.query(func.sum(WorkLog.hours))\
        .filter(
            WorkLog.user_id == current_user.id,
            WorkLog.work_date >= week_start,
            WorkLog.work_date <= week_end
        ).scalar() or 0.0

    # 今月の作業時間
    month_start = today.replace(day=1)
    this_month_hours = db.session.query(func.sum(WorkLog.hours))\
        .filter(
            WorkLog.user_id == current_user.id,
            WorkLog.work_date >= month_start
        ).scalar() or 0.0

    stats = {
        'this_week': this_week_hours,
        'this_month': this_month_hours,
        'total_logs': work_logs.total
    }

    return render_template(
        'work_log/index.html',
        work_logs=work_logs,
        stats=stats
    )


@work_log_bp.route('/add/<int:task_id>', methods=['GET', 'POST'])
@login_required
def add(task_id):
    """
    作業時間記録追加ページ
    """
    task = Task.query.get_or_404(task_id)

    # タスクへのアクセス権限チェック
    if not task.can_access(current_user):
        flash('このタスクにアクセスする権限がありません。', 'error')
        return redirect(url_for('main.home'))

    form = WorkLogForm()
    form.task_id.data = task_id

    if form.validate_on_submit():
        try:
            work_log = WorkLog()
            work_log.task_id = task_id
            work_log.user_id = current_user.id
            work_log.hours = form.hours.data
            work_log.description = form.description.data
            work_log.work_date = form.work_date.data

            db.session.add(work_log)
            db.session.commit()

            flash(f'✅ {form.hours.data}時間の作業記録を追加しました！', 'success')
            return redirect(url_for('task.detail', task_id=task_id))

        except Exception as e:
            db.session.rollback()
            flash('作業時間の記録に失敗しました。もう一度お試しください。', 'error')

    return render_template('work_log/add.html', form=form, task=task)


@work_log_bp.route('/quick-add', methods=['POST'])
@login_required
def quick_add():
    """
    クイック作業時間記録（Ajax対応）
    """
    task_id = request.form.get('task_id', type=int)
    hours = request.form.get('hours', type=float)
    description = request.form.get('description', '')

    if not task_id or not hours:
        return jsonify({'success': False, 'message': '必要なデータが不足しています'})

    task = Task.query.get_or_404(task_id)

    if not task.can_access(current_user):
        return jsonify({'success': False, 'message': 'アクセス権限がありません'})

    try:
        work_log = WorkLog()
        work_log.task_id = task_id
        work_log.user_id = current_user.id
        work_log.hours = hours
        work_log.description = description or f'{hours}時間の作業'
        work_log.work_date = datetime.now()

        db.session.add(work_log)
        db.session.commit()

        return jsonify({
            'success': True,
            'message': f'✅ {hours}時間の作業記録を追加しました！',
            'total_hours': task.total_work_hours
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': '記録に失敗しました'})


@work_log_bp.route('/<int:log_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(log_id):
    """
    作業時間記録編集ページ
    """
    work_log = WorkLog.query.get_or_404(log_id)

    # 自分の記録かチェック
    if work_log.user_id != current_user.id:
        flash('この記録を編集する権限がありません。', 'error')
        return redirect(url_for('work_log.index'))

    form = WorkLogForm(obj=work_log)

    if form.validate_on_submit():
        try:
            work_log.hours = form.hours.data
            work_log.description = form.description.data
            work_log.work_date = form.work_date.data
            work_log.updated_at = datetime.utcnow()

            db.session.commit()

            flash('✅ 作業記録を更新しました！', 'success')
            return redirect(url_for('work_log.index'))

        except Exception as e:
            db.session.rollback()
            flash('作業記録の更新に失敗しました。', 'error')

    return render_template('work_log/edit.html', form=form, work_log=work_log)


@work_log_bp.route('/<int:log_id>/delete', methods=['POST'])
@login_required
def delete(log_id):
    """
    作業時間記録削除
    """
    work_log = WorkLog.query.get_or_404(log_id)

    if work_log.user_id != current_user.id:
        flash('この記録を削除する権限がありません。', 'error')
        return redirect(url_for('work_log.index'))

    try:
        db.session.delete(work_log)
        db.session.commit()

        flash('作業記録を削除しました。', 'info')

    except Exception as e:
        db.session.rollback()
        flash('削除に失敗しました。', 'error')

    return redirect(url_for('work_log.index'))


@work_log_bp.route('/stats')
@login_required
def stats():
    """
    作業時間統計ページ
    """
    # 日別作業時間（過去30日）
    thirty_days_ago = datetime.now() - timedelta(days=30)
    daily_hours = db.session.query(
        func.date(WorkLog.work_date).label('date'),
        func.sum(WorkLog.hours).label('total_hours')
    ).filter(
        WorkLog.user_id == current_user.id,
        WorkLog.work_date >= thirty_days_ago
    ).group_by(func.date(WorkLog.work_date)).all()

    # プロジェクト別作業時間
    project_hours = db.session.query(
        Project.name,
        func.sum(WorkLog.hours).label('total_hours')
    ).join(Task).join(WorkLog).filter(
        WorkLog.user_id == current_user.id
    ).group_by(Project.id, Project.name).all()

    return render_template(
        'work_log/stats.html',
        daily_hours=daily_hours,
        project_hours=project_hours
    )
```

### 5. 作業時間記録テンプレートの作成

```html
<!-- app/templates/work_log/index.html -->
{% extends "base.html" %} {% block title %}⏱️ 作業時間記録{% endblock %} {%
block content %}
<div class="container">
  <div class="d-flex justify-content-between align-items-center mb-4">
    <h1>⏱️ 作業時間記録</h1>
    <a href="{{ url_for('work_log.stats') }}" class="btn btn-outline-info">
      📊 統計を見る
    </a>
  </div>

  <!-- 今週・今月の統計 -->
  <div class="row mb-4">
    <div class="col-md-4">
      <div class="card text-center">
        <div class="card-body">
          <h5 class="card-title">📅 今週の作業時間</h5>
          <div class="display-6 text-primary">
            {{ "%.1f"|format(stats.this_week) }}時間
          </div>
        </div>
      </div>
    </div>
    <div class="col-md-4">
      <div class="card text-center">
        <div class="card-body">
          <h5 class="card-title">📅 今月の作業時間</h5>
          <div class="display-6 text-success">
            {{ "%.1f"|format(stats.this_month) }}時間
          </div>
        </div>
      </div>
    </div>
    <div class="col-md-4">
      <div class="card text-center">
        <div class="card-body">
          <h5 class="card-title">📝 総記録数</h5>
          <div class="display-6 text-info">{{ stats.total_logs }}件</div>
        </div>
      </div>
    </div>
  </div>

  <!-- 作業記録一覧 -->
  <div class="card">
    <div class="card-header">
      <h5 class="mb-0">📋 作業記録一覧</h5>
    </div>
    <div class="card-body">
      {% if work_logs.items %} {% for work_log in work_logs.items %}
      <div
        class="d-flex justify-content-between align-items-center border-bottom py-3"
      >
        <div class="flex-grow-1">
          <div class="d-flex align-items-center mb-1">
            <span class="badge bg-primary me-2"
              >{{ work_log.formatted_hours }}</span
            >
            <strong>{{ work_log.task.title }}</strong>
          </div>
          <small class="text-muted">
            {{ work_log.work_date_str }} | {{ work_log.task.project.name }}
          </small>
          {% if work_log.description %}
          <div class="mt-1">
            <small class="text-secondary">💬 {{ work_log.description }}</small>
          </div>
          {% endif %}
        </div>
        <div class="text-end">
          <a
            href="{{ url_for('work_log.edit', log_id=work_log.id) }}"
            class="btn btn-sm btn-outline-secondary me-1"
            >編集</a
          >
          <form
            method="POST"
            action="{{ url_for('work_log.delete', log_id=work_log.id) }}"
            class="d-inline"
            onsubmit="return confirm('本当に削除しますか？')"
          >
            <button type="submit" class="btn btn-sm btn-outline-danger">
              削除
            </button>
          </form>
        </div>
      </div>
      {% endfor %}

      <!-- ページネーション -->
      {% if work_logs.pages > 1 %}
      <nav class="mt-4">
        <ul class="pagination justify-content-center">
          {% if work_logs.has_prev %}
          <li class="page-item">
            <a
              class="page-link"
              href="{{ url_for('work_log.index', page=work_logs.prev_num) }}"
              >前へ</a
            >
          </li>
          {% endif %} {% for page in work_logs.iter_pages() %} {% if page %} {%
          if page != work_logs.page %}
          <li class="page-item">
            <a
              class="page-link"
              href="{{ url_for('work_log.index', page=page) }}"
              >{{ page }}</a
            >
          </li>
          {% else %}
          <li class="page-item active">
            <span class="page-link">{{ page }}</span>
          </li>
          {% endif %} {% else %}
          <li class="page-item disabled">
            <span class="page-link">…</span>
          </li>
          {% endif %} {% endfor %} {% if work_logs.has_next %}
          <li class="page-item">
            <a
              class="page-link"
              href="{{ url_for('work_log.index', page=work_logs.next_num) }}"
              >次へ</a
            >
          </li>
          {% endif %}
        </ul>
      </nav>
      {% endif %} {% else %}
      <div class="text-center py-5">
        <div class="text-muted mb-3">
          <i class="fas fa-clock fa-3x"></i>
        </div>
        <h5 class="text-muted">まだ作業記録がありません</h5>
        <p class="text-muted">タスクページから作業時間を記録してみましょう！</p>
        <a href="{{ url_for('main.home') }}" class="btn btn-primary">
          🏠 ホームに戻る
        </a>
      </div>
      {% endif %}
    </div>
  </div>
</div>
{% endblock %}
```

---

## ポイント解説

### 1. 作業時間の記録方法

**小数点での時間入力**: 2.5 時間（2 時間 30 分）のように、直感的に入力できます。

**柔軟な記録**: 後から「昨日の作業を忘れてた」という時も、作業日を選択して記録可能。

### 2. 統計機能の価値

**週次・月次の可視化**: 「今週頑張ったな」「先月より作業時間増えた」といった成長実感。

**プロジェクト別分析**: どのプロジェクトに時間をかけているかが一目瞭然。

### 3. モチベーション向上効果

**数値化による達成感**: 曖昧だった「頑張り」が具体的な数字で見える。

**継続の動機**: 記録が溜まることで「もっと頑張ろう」という気持ちが生まれる。

---

## 動作確認

### 1. 作業時間記録の追加

1. タスク詳細ページから「作業時間を記録」をクリック
2. 作業時間（例：2.5 時間）と作業内容を入力
3. 記録が正常に保存されることを確認

### 2. 統計表示の確認

1. 作業時間記録一覧ページで週次・月次統計を確認
2. 複数の記録を追加して統計が正しく更新されることを確認

---

## 今日の成果

🎉 **作業時間の可視化システムが完成！**

**完成した機能**:

- 作業時間の記録・編集・削除
- 週次・月次統計の表示
- プロジェクト別作業時間分析
- 作業記録一覧表示

**実用性**: ★★★★☆ - 生産性向上に直結する実用的な機能

**明日への期待**: Day 16 では月次集計機能を強化して、さらに詳細な成果分析ができるようになります！

---

## まとめ

- 作業時間の記録により「頑張り」が可視化された
- 統計機能で成長実感を得られるようになった
- 時間管理意識の向上に貢献する機能を実装した
- データベース設計とフォーム処理の応用を学んだ

**Week 3 のスタート**: 「見た目を良くしよう」週間の始まりです。今日から機能だけでなく、使いやすさと見た目の美しさも重視していきます！
