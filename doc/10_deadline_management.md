# Day 10: ⏰ 「いつまで？」期限管理機能

---

## 今日のゴール

タスクに締切日を設定し、期限管理ができる機能を完成させ、計画的になれるシステムを作る

---

## なぜこれを学ぶのか？

「いつまでに」が明確でないタスクは、だらだらと延びてしまいがち。期限管理機能により、緊急度が可視化され、優先順位を正しく判断できるようになります。

**例え話**: 夏休みの宿題と同じ。「8 月 31 日まで」という期限があるから計画を立てられ、「あと何日」が分かるから焦りも生まれます（良い意味で）。

---

## 実装内容

### 1. 期限管理の拡張機能

```python
# app/models/task.py (さらに拡張)
from datetime import datetime, timedelta
from sqlalchemy import DateTime, Integer, String, Text, Boolean, ForeignKey
from sqlalchemy.orm import mapped_column, relationship

from app import db

class Task(db.Model):
    """タスクモデル（期限管理強化版）"""
    # ... (既存のフィールドは省略)

    @property
    def is_overdue(self):
        """期限切れかどうか"""
        if not self.due_date or self.is_completed:
            return False
        return datetime.now() > self.due_date

    @property
    def is_due_soon(self):
        """期限が近いかどうか（24時間以内）"""
        if not self.due_date or self.is_completed:
            return False
        return datetime.now() + timedelta(hours=24) >= self.due_date

    @property
    def is_due_this_week(self):
        """今週が期限かどうか"""
        if not self.due_date or self.is_completed:
            return False
        week_end = datetime.now() + timedelta(days=7)
        return self.due_date <= week_end

    @property
    def days_until_due(self):
        """期限までの日数"""
        if not self.due_date:
            return None
        delta = self.due_date - datetime.now()
        return delta.days

    @property
    def due_status(self):
        """期限の状態情報"""
        if not self.due_date:
            return {
                'text': '期限未設定',
                'class': 'text-muted',
                'icon': '📅',
                'priority': 0
            }

        if self.is_completed:
            return {
                'text': '完了済み',
                'class': 'text-success',
                'icon': '✅',
                'priority': 0
            }

        if self.is_overdue:
            days_over = abs(self.days_until_due)
            return {
                'text': f'{days_over}日期限切れ',
                'class': 'text-danger',
                'icon': '🚨',
                'priority': 4
            }

        if self.is_due_soon:
            hours_left = int((self.due_date - datetime.now()).total_seconds() / 3600)
            return {
                'text': f'あと{hours_left}時間',
                'class': 'text-warning',
                'icon': '⏰',
                'priority': 3
            }

        if self.is_due_this_week:
            days_left = self.days_until_due
            return {
                'text': f'あと{days_left}日',
                'class': 'text-info',
                'icon': '📅',
                'priority': 2
            }

        days_left = self.days_until_due
        return {
            'text': f'あと{days_left}日',
            'class': 'text-muted',
            'icon': '📅',
            'priority': 1
        }

    @classmethod
    def get_overdue_tasks(cls, user_id=None, project_id=None):
        """期限切れタスクを取得"""
        query = cls.query.filter(
            cls.due_date < datetime.now(),
            cls.status != 'done'
        )

        if user_id:
            query = query.filter(cls.assigned_to == user_id)

        if project_id:
            query = query.filter(cls.project_id == project_id)

        return query.order_by(cls.due_date.asc()).all()

    @classmethod
    def get_upcoming_tasks(cls, days=7, user_id=None, project_id=None):
        """近日期限のタスクを取得"""
        end_date = datetime.now() + timedelta(days=days)

        query = cls.query.filter(
            cls.due_date.between(datetime.now(), end_date),
            cls.status != 'done'
        )

        if user_id:
            query = query.filter(cls.assigned_to == user_id)

        if project_id:
            query = query.filter(cls.project_id == project_id)

        return query.order_by(cls.due_date.asc()).all()
```

### 2. 期限管理ダッシュボードルート

```python
# app/routes/deadline.py
from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from datetime import datetime, timedelta
from sqlalchemy import and_, or_

from app.models.task import Task
from app.models.project import Project

deadline_bp = Blueprint('deadline', __name__, url_prefix='/deadlines')

@deadline_bp.route('/')
@login_required
def dashboard():
    """
    Day 10: 期限管理ダッシュボード

    期限に関する全ての情報を一目で把握
    """
    # 自分に関連するタスクを取得
    my_tasks = Task.query.filter(
        or_(
            Task.assigned_to == current_user.id,
            Task.created_by == current_user.id
        )
    ).filter(Task.status != 'done').all()

    # 期限切れタスク
    overdue_tasks = [task for task in my_tasks if task.is_overdue]

    # 今日期限のタスク
    today = datetime.now().date()
    today_tasks = [
        task for task in my_tasks
        if task.due_date and task.due_date.date() == today
    ]

    # 明日期限のタスク
    tomorrow = today + timedelta(days=1)
    tomorrow_tasks = [
        task for task in my_tasks
        if task.due_date and task.due_date.date() == tomorrow
    ]

    # 今週期限のタスク
    this_week_tasks = [task for task in my_tasks if task.is_due_this_week]

    # 来週期限のタスク
    next_week_start = today + timedelta(days=7)
    next_week_end = today + timedelta(days=14)
    next_week_tasks = [
        task for task in my_tasks
        if task.due_date and next_week_start <= task.due_date.date() <= next_week_end
    ]

    # 期限未設定のタスク
    no_deadline_tasks = [task for task in my_tasks if not task.due_date]

    # カレンダー用データ（今月）
    calendar_tasks = get_calendar_tasks(current_user.id)

    return render_template(
        'deadline/dashboard.html',
        overdue_tasks=overdue_tasks,
        today_tasks=today_tasks,
        tomorrow_tasks=tomorrow_tasks,
        this_week_tasks=this_week_tasks,
        next_week_tasks=next_week_tasks,
        no_deadline_tasks=no_deadline_tasks,
        calendar_tasks=calendar_tasks
    )

@deadline_bp.route('/calendar')
@login_required
def calendar():
    """
    Day 10: カレンダー表示

    月間カレンダーでタスクの期限を視覚的に表示
    """
    # 年月の指定（デフォルトは今月）
    year = request.args.get('year', datetime.now().year, type=int)
    month = request.args.get('month', datetime.now().month, type=int)

    # カレンダーデータの生成
    calendar_data = generate_calendar_data(year, month, current_user.id)

    return render_template(
        'deadline/calendar.html',
        calendar_data=calendar_data,
        year=year,
        month=month
    )

def get_calendar_tasks(user_id, year=None, month=None):
    """カレンダー用のタスクデータを取得"""
    if not year:
        year = datetime.now().year
    if not month:
        month = datetime.now().month

    # 月の最初と最後
    start_date = datetime(year, month, 1)
    if month == 12:
        end_date = datetime(year + 1, 1, 1) - timedelta(seconds=1)
    else:
        end_date = datetime(year, month + 1, 1) - timedelta(seconds=1)

    tasks = Task.query.filter(
        or_(
            Task.assigned_to == user_id,
            Task.created_by == user_id
        ),
        Task.due_date.between(start_date, end_date)
    ).order_by(Task.due_date.asc()).all()

    # 日付ごとにグループ化
    calendar_tasks = {}
    for task in tasks:
        date_key = task.due_date.date()
        if date_key not in calendar_tasks:
            calendar_tasks[date_key] = []
        calendar_tasks[date_key].append(task)

    return calendar_tasks

def generate_calendar_data(year, month, user_id):
    """カレンダー表示用のデータを生成"""
    import calendar

    # カレンダーオブジェクトを生成
    cal = calendar.monthcalendar(year, month)

    # タスクデータを取得
    tasks = get_calendar_tasks(user_id, year, month)

    # カレンダーデータを構築
    calendar_data = {
        'year': year,
        'month': month,
        'month_name': calendar.month_name[month],
        'weeks': [],
        'tasks': tasks
    }

    for week in cal:
        week_data = []
        for day in week:
            if day == 0:
                week_data.append({
                    'day': '',
                    'date': None,
                    'tasks': [],
                    'is_other_month': True
                })
            else:
                date = datetime(year, month, day).date()
                day_tasks = tasks.get(date, [])

                week_data.append({
                    'day': day,
                    'date': date,
                    'tasks': day_tasks,
                    'is_today': date == datetime.now().date(),
                    'is_other_month': False,
                    'has_overdue': any(task.is_overdue for task in day_tasks),
                    'has_urgent': any(task.is_due_soon for task in day_tasks)
                })

        calendar_data['weeks'].append(week_data)

    return calendar_data
```

### 3. 期限管理ダッシュボードテンプレート

```html
<!-- app/templates/deadline/dashboard.html -->
{% extends "base.html" %} {% block title %}⏰ 期限管理ダッシュボード{% endblock
%} {% block content %}
<div class="container">
  <div class="d-flex justify-content-between align-items-center mb-4">
    <h1>⏰ 期限管理ダッシュボード</h1>
    <a
      href="{{ url_for('deadline.calendar') }}"
      class="btn btn-outline-primary"
    >
      📅 カレンダー表示
    </a>
  </div>

  <!-- 緊急度別サマリー -->
  <div class="row mb-4">
    <div class="col-lg-3 col-md-6 mb-3">
      <div class="card border-danger">
        <div class="card-body text-center">
          <div class="display-4 text-danger">🚨</div>
          <h5 class="card-title text-danger">期限切れ</h5>
          <div class="display-6">{{ overdue_tasks|length }}</div>
          <small class="text-muted">個のタスク</small>
        </div>
      </div>
    </div>

    <div class="col-lg-3 col-md-6 mb-3">
      <div class="card border-warning">
        <div class="card-body text-center">
          <div class="display-4 text-warning">⏰</div>
          <h5 class="card-title text-warning">今日期限</h5>
          <div class="display-6">{{ today_tasks|length }}</div>
          <small class="text-muted">個のタスク</small>
        </div>
      </div>
    </div>

    <div class="col-lg-3 col-md-6 mb-3">
      <div class="card border-info">
        <div class="card-body text-center">
          <div class="display-4 text-info">📅</div>
          <h5 class="card-title text-info">明日期限</h5>
          <div class="display-6">{{ tomorrow_tasks|length }}</div>
          <small class="text-muted">個のタスク</small>
        </div>
      </div>
    </div>

    <div class="col-lg-3 col-md-6 mb-3">
      <div class="card border-secondary">
        <div class="card-body text-center">
          <div class="display-4 text-secondary">❓</div>
          <h5 class="card-title text-secondary">期限未設定</h5>
          <div class="display-6">{{ no_deadline_tasks|length }}</div>
          <small class="text-muted">個のタスク</small>
        </div>
      </div>
    </div>
  </div>

  <div class="row">
    <!-- 緊急タスク -->
    <div class="col-lg-6 mb-4">
      <div class="card">
        <div class="card-header bg-danger text-white">
          <h5 class="mb-0">🚨 緊急！期限切れタスク</h5>
        </div>
        <div class="card-body">
          {% if overdue_tasks %} {% for task in overdue_tasks[:5] %}
          <div
            class="d-flex justify-content-between align-items-center mb-2 p-2 bg-light rounded"
          >
            <div>
              <strong>{{ task.title }}</strong>
              <br /><small class="text-muted">
                プロジェクト: {{ task.project.name }}
              </small>
            </div>
            <div class="text-end">
              <span class="badge bg-danger"> {{ task.due_status.text }} </span>
              <br /><a
                href="{{ url_for('task.detail', task_id=task.id) }}"
                class="btn btn-sm btn-outline-primary mt-1"
              >
                確認
              </a>
            </div>
          </div>
          {% endfor %} {% if overdue_tasks|length > 5 %}
          <div class="text-center">
            <small class="text-muted"
              >他 {{ overdue_tasks|length - 5
              }}個の期限切れタスクがあります</small
            >
          </div>
          {% endif %} {% else %}
          <div class="text-center py-3">
            <div class="text-success">✅ 期限切れタスクはありません</div>
            <small class="text-muted"
              >素晴らしい！期限を守って作業できています</small
            >
          </div>
          {% endif %}
        </div>
      </div>
    </div>

    <!-- 今日のタスク -->
    <div class="col-lg-6 mb-4">
      <div class="card">
        <div class="card-header bg-warning text-dark">
          <h5 class="mb-0">⏰ 今日が期限のタスク</h5>
        </div>
        <div class="card-body">
          {% if today_tasks %} {% for task in today_tasks %}
          <div
            class="d-flex justify-content-between align-items-center mb-2 p-2 bg-light rounded"
          >
            <div>
              <strong>{{ task.title }}</strong>
              <br /><small class="text-muted">
                {{ task.due_date.strftime('%H:%M') }}期限 | {{ task.project.name
                }}
              </small>
            </div>
            <div class="text-end">
              <span class="badge bg-warning"> 今日期限 </span>
              <br /><a
                href="{{ url_for('task.detail', task_id=task.id) }}"
                class="btn btn-sm btn-outline-primary mt-1"
              >
                確認
              </a>
            </div>
          </div>
          {% endfor %} {% else %}
          <div class="text-center py-3">
            <div class="text-info">📅 今日期限のタスクはありません</div>
            <small class="text-muted">余裕のある一日ですね</small>
          </div>
          {% endif %}
        </div>
      </div>
    </div>
  </div>

  <!-- 今週・来週のタスク -->
  <div class="row">
    <div class="col-lg-6 mb-4">
      <div class="card">
        <div class="card-header">
          <h5 class="mb-0">📅 今週期限のタスク</h5>
        </div>
        <div class="card-body">
          {% if this_week_tasks %} {% for task in this_week_tasks[:10] %}
          <div class="d-flex justify-content-between align-items-center mb-2">
            <div>
              <strong>{{ task.title }}</strong>
              <br /><small class="text-muted">
                {{ task.due_date.strftime('%m/%d %H:%M') }} | {{
                task.project.name }}
              </small>
            </div>
            <span class="badge {{ task.due_status.class }}">
              {{ task.due_status.text }}
            </span>
          </div>
          {% endfor %} {% else %}
          <div class="text-center py-3">
            <div class="text-muted">📅 今週期限のタスクはありません</div>
          </div>
          {% endif %}
        </div>
      </div>
    </div>

    <div class="col-lg-6 mb-4">
      <div class="card">
        <div class="card-header">
          <h5 class="mb-0">📆 来週期限のタスク</h5>
        </div>
        <div class="card-body">
          {% if next_week_tasks %} {% for task in next_week_tasks[:10] %}
          <div class="d-flex justify-content-between align-items-center mb-2">
            <div>
              <strong>{{ task.title }}</strong>
              <br /><small class="text-muted">
                {{ task.due_date.strftime('%m/%d %H:%M') }} | {{
                task.project.name }}
              </small>
            </div>
            <span class="badge text-muted"> {{ task.due_status.text }} </span>
          </div>
          {% endfor %} {% else %}
          <div class="text-center py-3">
            <div class="text-muted">📆 来週期限のタスクはありません</div>
          </div>
          {% endif %}
        </div>
      </div>
    </div>
  </div>

  <!-- 期限未設定のタスク -->
  {% if no_deadline_tasks %}
  <div class="row">
    <div class="col-12">
      <div class="card">
        <div class="card-header bg-light">
          <h5 class="mb-0">
            ❓ 期限未設定のタスク（{{ no_deadline_tasks|length }}個）
          </h5>
        </div>
        <div class="card-body">
          <div class="alert alert-info">
            <strong>💡 期限を設定しましょう！</strong><br />
            期限がないタスクは後回しになりがちです。計画的に進めるため、期限を設定することをお勧めします。
          </div>

          {% for task in no_deadline_tasks[:10] %}
          <div class="d-flex justify-content-between align-items-center mb-2">
            <div>
              <strong>{{ task.title }}</strong>
              <br /><small class="text-muted">
                プロジェクト: {{ task.project.name }} | 作成: {{
                task.created_at.strftime('%m/%d') }}
              </small>
            </div>
            <a
              href="{{ url_for('task.edit', task_id=task.id) }}"
              class="btn btn-sm btn-outline-primary"
            >
              📅 期限設定
            </a>
          </div>
          {% endfor %} {% if no_deadline_tasks|length > 10 %}
          <div class="text-center mt-3">
            <small class="text-muted"
              >他 {{ no_deadline_tasks|length - 10 }}個のタスクがあります</small
            >
          </div>
          {% endif %}
        </div>
      </div>
    </div>
  </div>
  {% endif %}

  <!-- 使い方のヒント -->
  <div class="row mt-4">
    <div class="col-12">
      <div class="card">
        <div class="card-header">
          <h5>💡 期限管理のコツ</h5>
        </div>
        <div class="card-body">
          <div class="row">
            <div class="col-md-4">
              <h6>🎯 現実的な期限設定</h6>
              <p class="small text-muted">
                余裕を持った期限を設定し、バッファを考慮しましょう
              </p>
            </div>
            <div class="col-md-4">
              <h6>⏰ 定期的な確認</h6>
              <p class="small text-muted">
                毎日期限管理ダッシュボードをチェックする習慣をつけましょう
              </p>
            </div>
            <div class="col-md-4">
              <h6>🚨 早めの対応</h6>
              <p class="small text-muted">
                期限切れになる前に、進捗を確認し必要に応じて調整しましょう
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

---

## ポイント解説

### 1. 期限管理の心理学

**例え話**: 締切効果（パーキンソンの法則）

- **期限があると**: 計画的に作業し、集中力が向上
- **期限がないと**: だらだらと時間をかけてしまう
- **視覚化すると**: 危機感と達成感の両方を得られる

### 2. 緊急度と重要度の分類

```python
# 期限による優先度付け
priority_map = {
    'overdue': 4,      # 最優先
    'due_soon': 3,     # 緊急
    'due_this_week': 2, # 重要
    'normal': 1        # 通常
}
```

### 3. ユーザビリティの工夫

- **色分け**: 緊急度を直感的に理解
- **アイコン**: 状態を視覚的に表現
- **カウントダウン**: 残り時間の明示
- **提案機能**: 期限未設定タスクへの気づき

---

## 確認とテスト

### 1. 期限設定の確認

1. タスクに期限を設定
2. 期限切れ、今日期限の表示
3. カレンダー表示の動作
4. 期限による優先度表示

### 2. 通知機能の確認

- 期限切れタスクが正しく表示される
- 緊急度別の色分けが動作する
- 期限未設定タスクの提案が表示される

---

## 今日の達成感

🎉 **Week 2 完了！計画的な作業ができるようになりました！**

**Week 2 で身につけたスキル**:

- チームワーク機能の実装
- 担当者管理システム
- 期限管理と時間意識
- プロジェクト管理の基本

**実用性**: ★★★★★ - 本格的なプロジェクト管理ツールの完成！

**明日への期待**: Week 3 では見た目と機能をさらに充実させて、使いやすさと美しさを向上させます！

---

## Week 2 の振り返りと Week 3 への準備

### 🏆 Week 2 の成果

- **Day 8**: プロジェクト機能 → チーム作業の基盤
- **Day 9**: 担当者機能 → 役割分担の明確化
- **Day 10**: 期限管理 → 計画的な作業の実現

### 🌺 Week 3 の期待

**コンセプト**: 「見た目を良くしよう」

- 作業時間記録で生産性向上
- 月次集計で成長実感
- デザイン改善で使いやすさ向上
- 進捗レポートで成果可視化
- 検索機能で情報管理
- ダッシュボード強化で利便性向上
- 一括操作で効率化

より使いやすく、より美しいアプリに進化させていきましょう！🚀
