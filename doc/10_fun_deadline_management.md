# Day 10: ⏰ 「あと何日？」期限管理機能

---

## 今日のゴール

タスクとプロジェクトに期限機能を追加して、「いつまでに終わらせるか？」を明確にしよう！カレンダー表示や期限アラート機能で、デッドラインを見逃さないアプリが完成するよ ✨

---

## なぜこれを学ぶのか？

期限管理は「時間の見える化」です！

例えば、夏休みの宿題を思い出してみてください：

- 📅 **8月31日まで**: 残り日数が分かるから計画が立てられる
- ⚠️ **8月30日**: 「やばい！明日までだ！」と気づける
- 📈 **毎日の進捗**: 「今日これだけやれば間に合う」が分かる

期限がないと「いつかやればいい」になってしまい、結局やらないことが多いですよね？

今日作る期限管理機能で、君のアプリは「緊急度」も含めた本格的なプロジェクト管理ツールになります！

---

## 実装内容

### 1. 期限表示・カレンダー機能

```python
# app/utils/date_helper.py を新規作成
from datetime import datetime, date, timedelta
from typing import Optional, Dict, List

class DateHelper:
    """日付関連のヘルパー関数"""
    
    @staticmethod
    def get_remaining_days(due_date: Optional[date]) -> Optional[int]:
        """期限までの残り日数を計算"""
        if not due_date:
            return None
        
        today = date.today()
        remaining = (due_date - today).days
        return remaining
    
    @staticmethod
    def get_urgency_level(due_date: Optional[date]) -> str:
        """緊急度レベルを取得"""
        remaining = DateHelper.get_remaining_days(due_date)
        
        if remaining is None:
            return 'none'
        elif remaining < 0:
            return 'overdue'  # 期限切れ
        elif remaining == 0:
            return 'today'    # 今日期限
        elif remaining <= 3:
            return 'urgent'   # 緊急
        elif remaining <= 7:
            return 'warning'  # 注意
        else:
            return 'normal'   # 通常
    
    @staticmethod
    def get_urgency_badge(due_date: Optional[date]) -> Dict[str, str]:
        """緊急度に応じたバッジ情報を取得"""
        urgency = DateHelper.get_urgency_level(due_date)
        remaining = DateHelper.get_remaining_days(due_date)
        
        badges = {
            'overdue': {
                'text': f'⚠️ {abs(remaining)}日遅れ',
                'class': 'bg-danger',
                'icon': 'exclamation-triangle'
            },
            'today': {
                'text': '🔥 今日期限',
                'class': 'bg-danger',
                'icon': 'clock'
            },
            'urgent': {
                'text': f'⚡ あと{remaining}日',
                'class': 'bg-warning',
                'icon': 'lightning-charge'
            },
            'warning': {
                'text': f'📅 あと{remaining}日',
                'class': 'bg-info',
                'icon': 'calendar-date'
            },
            'normal': {
                'text': f'📅 あと{remaining}日',
                'class': 'bg-secondary',
                'icon': 'calendar'
            },
            'none': {
                'text': '📅 期限なし',
                'class': 'bg-secondary',
                'icon': 'calendar'
            }
        }
        
        return badges.get(urgency, badges['none'])
    
    @staticmethod
    def get_this_week_tasks(tasks: List) -> List:
        """今週期限のタスクを取得"""
        today = date.today()
        week_end = today + timedelta(days=7-today.weekday())
        
        return [
            task for task in tasks 
            if task.due_date and today <= task.due_date <= week_end
        ]
    
    @staticmethod
    def get_calendar_data(year: int, month: int, tasks: List) -> Dict:
        """カレンダー表示用のデータを作成"""
        import calendar
        
        # カレンダーの基本情報
        cal = calendar.monthcalendar(year, month)
        month_name = calendar.month_name[month]
        
        # その月のタスクを日付別にグループ化
        tasks_by_date = {}
        for task in tasks:
            if task.due_date and task.due_date.year == year and task.due_date.month == month:
                day = task.due_date.day
                if day not in tasks_by_date:
                    tasks_by_date[day] = []
                tasks_by_date[day].append(task)
        
        return {
            'year': year,
            'month': month,
            'month_name': month_name,
            'calendar': cal,
            'tasks_by_date': tasks_by_date,
            'today': date.today()
        }
```

### 2. カレンダー表示ルート

```python
# app/routes/calendar.py を新規作成
from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from datetime import datetime, date
from app.models.task import Task
from app.models.project import Project, ProjectMember
from app.utils.date_helper import DateHelper

calendar_bp = Blueprint('calendar', __name__)

@calendar_bp.route('/calendar')
@login_required
def calendar_view():
    """カレンダー表示"""
    
    # 表示する年月を取得（デフォルトは今月）
    year = int(request.args.get('year', date.today().year))
    month = int(request.args.get('month', date.today().month))
    
    # 自分に関連するタスクを取得
    my_tasks = Task.query.filter(
        (Task.assignee_id == current_user.id) | 
        (Task.creator_id == current_user.id)
    ).all()
    
    # カレンダーデータを作成
    calendar_data = DateHelper.get_calendar_data(year, month, my_tasks)
    
    # 期限が近いタスクを取得
    urgent_tasks = [
        task for task in my_tasks
        if task.due_date and DateHelper.get_urgency_level(task.due_date) in ['today', 'urgent']
    ]
    
    # 今週のタスク
    this_week_tasks = DateHelper.get_this_week_tasks(my_tasks)
    
    return render_template('calendar/calendar.html',
                         calendar_data=calendar_data,
                         urgent_tasks=urgent_tasks,
                         this_week_tasks=this_week_tasks)

@calendar_bp.route('/deadline-dashboard')
@login_required
def deadline_dashboard():
    """期限管理ダッシュボード"""
    
    # 自分に関連するタスクを取得
    my_tasks = Task.query.filter(
        (Task.assignee_id == current_user.id) | 
        (Task.creator_id == current_user.id)
    ).filter(Task.status != 'completed').all()
    
    # 期限別に分類
    overdue_tasks = []
    today_tasks = []
    urgent_tasks = []
    this_week_tasks = []
    future_tasks = []
    no_deadline_tasks = []
    
    for task in my_tasks:
        urgency = DateHelper.get_urgency_level(task.due_date)
        
        if urgency == 'overdue':
            overdue_tasks.append(task)
        elif urgency == 'today':
            today_tasks.append(task)
        elif urgency == 'urgent':
            urgent_tasks.append(task)
        elif urgency == 'warning':
            this_week_tasks.append(task)
        elif urgency == 'normal':
            future_tasks.append(task)
        else:
            no_deadline_tasks.append(task)
    
    # 各リストを期限順でソート
    overdue_tasks.sort(key=lambda t: t.due_date or date.min)
    today_tasks.sort(key=lambda t: t.due_date or date.min)
    urgent_tasks.sort(key=lambda t: t.due_date or date.min)
    this_week_tasks.sort(key=lambda t: t.due_date or date.min)
    future_tasks.sort(key=lambda t: t.due_date or date.min)
    
    return render_template('calendar/deadline_dashboard.html',
                         overdue_tasks=overdue_tasks,
                         today_tasks=today_tasks,
                         urgent_tasks=urgent_tasks,
                         this_week_tasks=this_week_tasks,
                         future_tasks=future_tasks,
                         no_deadline_tasks=no_deadline_tasks)
```

### 3. カレンダー表示テンプレート

```html
<!-- app/templates/calendar/calendar.html -->
{% extends "layout.html" %}
{% block title %}📅 カレンダー{% endblock %}

{% block content %}
<div class="container mt-4">
    <div class="row">
        <div class="col-12">
            <div class="d-flex justify-content-between align-items-center mb-4">
                <h2>📅 {{ calendar_data.year }}年 {{ calendar_data.month }}月</h2>
                <div class="btn-group">
                    <a href="{{ url_for('calendar.deadline_dashboard') }}" class="btn btn-warning">
                        <i class="bi bi-exclamation-triangle"></i> 期限管理
                    </a>
                    <a href="{{ url_for('task.my_tasks') }}" class="btn btn-primary">
                        <i class="bi bi-list-task"></i> マイタスク
                    </a>
                </div>
            </div>

            <!-- カレンダーナビゲーション -->
            <div class="card mb-4">
                <div class="card-header">
                    <div class="d-flex justify-content-between align-items-center">
                        <a href="{{ url_for('calendar.calendar_view', 
                                            year=calendar_data.year, 
                                            month=calendar_data.month-1 if calendar_data.month > 1 else 12,
                                            year=calendar_data.year-1 if calendar_data.month == 1 else calendar_data.year) }}" 
                           class="btn btn-outline-secondary">
                            <i class="bi bi-chevron-left"></i> 前月
                        </a>
                        
                        <h4 class="mb-0">{{ calendar_data.month_name }} {{ calendar_data.year }}</h4>
                        
                        <a href="{{ url_for('calendar.calendar_view', 
                                            year=calendar_data.year, 
                                            month=calendar_data.month+1 if calendar_data.month < 12 else 1,
                                            year=calendar_data.year+1 if calendar_data.month == 12 else calendar_data.year) }}" 
                           class="btn btn-outline-secondary">
                            次月 <i class="bi bi-chevron-right"></i>
                        </a>
                    </div>
                </div>
                <div class="card-body p-0">
                    <div class="table-responsive">
                        <table class="table table-bordered mb-0" style="table-layout: fixed;">
                            <thead class="bg-light">
                                <tr>
                                    <th class="text-center">日</th>
                                    <th class="text-center">月</th>
                                    <th class="text-center">火</th>
                                    <th class="text-center">水</th>
                                    <th class="text-center">木</th>
                                    <th class="text-center">金</th>
                                    <th class="text-center">土</th>
                                </tr>
                            </thead>
                            <tbody>
                                {% for week in calendar_data.calendar %}
                                <tr style="height: 120px;">
                                    {% for day in week %}
                                    <td class="align-top p-2 {% if day == 0 %}bg-light{% elif calendar_data.today.day == day and calendar_data.today.month == calendar_data.month and calendar_data.today.year == calendar_data.year %}bg-warning bg-opacity-25{% endif %}">
                                        {% if day != 0 %}
                                        <div class="d-flex justify-content-between align-items-start mb-1">
                                            <strong class="{% if calendar_data.today.day == day and calendar_data.today.month == calendar_data.month and calendar_data.today.year == calendar_data.year %}text-warning{% endif %}">
                                                {{ day }}
                                            </strong>
                                            {% if calendar_data.today.day == day and calendar_data.today.month == calendar_data.month and calendar_data.today.year == calendar_data.year %}
                                            <span class="badge bg-warning rounded-pill">今日</span>
                                            {% endif %}
                                        </div>
                                        
                                        <!-- その日のタスク -->
                                        {% if day in calendar_data.tasks_by_date %}
                                        {% for task in calendar_data.tasks_by_date[day] %}
                                        <div class="mb-1">
                                            <div class="badge {% if task.status == 'completed' %}bg-success{% elif task.priority == 'high' %}bg-danger{% elif task.priority == 'medium' %}bg-warning{% else %}bg-info{% endif %} w-100 text-start small">
                                                <div class="d-flex justify-content-between align-items-center">
                                                    <span>{{ task.title[:15] }}{% if task.title|length > 15 %}...{% endif %}</span>
                                                    {% if task.status == 'completed' %}
                                                    <i class="bi bi-check-circle"></i>
                                                    {% endif %}
                                                </div>
                                            </div>
                                        </div>
                                        {% endfor %}
                                        {% endif %}
                                        {% endif %}
                                    </td>
                                    {% endfor %}
                                </tr>
                                {% endfor %}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>

            <!-- 緊急タスクアラート -->
            {% if urgent_tasks %}
            <div class="alert alert-danger">
                <h5><i class="bi bi-exclamation-triangle"></i> 緊急：期限が迫っているタスクがあります！</h5>
                <div class="row">
                    {% for task in urgent_tasks %}
                    <div class="col-md-6 mb-2">
                        <div class="d-flex justify-content-between align-items-center">
                            <span>📋 {{ task.title }}</span>
                            <span class="badge bg-danger">
                                {% set urgency_badge = task.due_date | urgency_badge %}
                                {{ urgency_badge.text }}
                            </span>
                        </div>
                    </div>
                    {% endfor %}
                </div>
            </div>
            {% endif %}

            <!-- 今週のタスク概要 -->
            <div class="card">
                <div class="card-header">
                    <h5 class="mb-0"><i class="bi bi-calendar-week"></i> 今週のタスク ({{ this_week_tasks|length }}件)</h5>
                </div>
                <div class="card-body">
                    {% if this_week_tasks %}
                    <div class="row">
                        {% for task in this_week_tasks %}
                        <div class="col-md-6 mb-3">
                            <div class="card border-left-primary">
                                <div class="card-body p-3">
                                    <div class="d-flex justify-content-between align-items-start">
                                        <div>
                                            <h6 class="card-title mb-1">{{ task.title }}</h6>
                                            <p class="card-text small text-muted mb-2">
                                                📁 {{ task.project.name if task.project else '個人タスク' }}
                                            </p>
                                        </div>
                                        <span class="badge {{ task.due_date | urgency_badge | attr('class') }}">
                                            {{ task.due_date | urgency_badge | attr('text') }}
                                        </span>
                                    </div>
                                    <div class="d-flex justify-content-between align-items-center">
                                        <span class="badge bg-{{ task.status_badge.class }}">
                                            {{ task.status_badge.text }}
                                        </span>
                                        <a href="{{ url_for('project.view_project', project_id=task.project_id) if task.project_id else url_for('task.my_tasks') }}" 
                                           class="btn btn-sm btn-outline-primary">
                                            詳細
                                        </a>
                                    </div>
                                </div>
                            </div>
                        </div>
                        {% endfor %}
                    </div>
                    {% else %}
                    <p class="text-muted text-center mb-0">今週期限のタスクはありません 🎉</p>
                    {% endif %}
                </div>
            </div>
        </div>
    </div>
</div>

<style>
.border-left-primary { border-left: 4px solid #007bff !important; }

.table td {
    vertical-align: top;
}

.badge.w-100 {
    white-space: normal;
    text-align: left;
}
</style>
{% endblock %}
```

### 4. 期限管理ダッシュボード

```html
<!-- app/templates/calendar/deadline_dashboard.html -->
{% extends "layout.html" %}
{% block title %}⏰ 期限管理ダッシュボード{% endblock %}

{% block content %}
<div class="container mt-4">
    <div class="row">
        <div class="col-12">
            <div class="d-flex justify-content-between align-items-center mb-4">
                <h2>⏰ 期限管理ダッシュボード</h2>
                <div class="btn-group">
                    <a href="{{ url_for('calendar.calendar_view') }}" class="btn btn-info">
                        <i class="bi bi-calendar"></i> カレンダー
                    </a>
                    <a href="{{ url_for('task.my_tasks') }}" class="btn btn-primary">
                        <i class="bi bi-list-task"></i> マイタスク
                    </a>
                </div>
            </div>

            <!-- 期限切れタスク -->
            {% if overdue_tasks %}
            <div class="card border-danger mb-4">
                <div class="card-header bg-danger text-white">
                    <h5 class="mb-0">
                        <i class="bi bi-exclamation-triangle"></i> 期限切れ ({{ overdue_tasks|length }}件)
                    </h5>
                </div>
                <div class="card-body">
                    {% for task in overdue_tasks %}
                    <div class="d-flex justify-content-between align-items-center p-3 mb-2 bg-light rounded">
                        <div>
                            <h6 class="mb-1">{{ task.title }}</h6>
                            <small class="text-muted">
                                📁 {{ task.project.name if task.project else '個人タスク' }} | 
                                期限: {{ task.due_date.strftime('%Y/%m/%d') }}
                            </small>
                        </div>
                        <div class="text-end">
                            <span class="badge bg-danger mb-2">
                                ⚠️ {{ (task.due_date - task.due_date.today()).days | abs }}日遅れ
                            </span>
                            <br>
                            <a href="{{ url_for('project.view_project', project_id=task.project_id) if task.project_id else '#' }}" 
                               class="btn btn-sm btn-danger">
                                今すぐ対応
                            </a>
                        </div>
                    </div>
                    {% endfor %}
                </div>
            </div>
            {% endif %}

            <!-- 今日期限のタスク -->
            {% if today_tasks %}
            <div class="card border-warning mb-4">
                <div class="card-header bg-warning text-dark">
                    <h5 class="mb-0">
                        <i class="bi bi-clock"></i> 今日期限 ({{ today_tasks|length }}件)
                    </h5>
                </div>
                <div class="card-body">
                    {% for task in today_tasks %}
                    <div class="d-flex justify-content-between align-items-center p-3 mb-2 bg-light rounded">
                        <div>
                            <h6 class="mb-1">{{ task.title }}</h6>
                            <small class="text-muted">
                                📁 {{ task.project.name if task.project else '個人タスク' }}
                            </small>
                        </div>
                        <div class="text-end">
                            <span class="badge bg-warning mb-2">🔥 今日期限</span>
                            <br>
                            <a href="{{ url_for('project.view_project', project_id=task.project_id) if task.project_id else '#' }}" 
                               class="btn btn-sm btn-warning">
                                今日中に完了
                            </a>
                        </div>
                    </div>
                    {% endfor %}
                </div>
            </div>
            {% endif %}

            <div class="row">
                <!-- 緊急タスク（3日以内） -->
                <div class="col-md-6 mb-4">
                    <div class="card border-danger">
                        <div class="card-header bg-danger text-white">
                            <h6 class="mb-0">
                                <i class="bi bi-lightning-charge"></i> 緊急 (3日以内) - {{ urgent_tasks|length }}件
                            </h6>
                        </div>
                        <div class="card-body p-2">
                            {% for task in urgent_tasks %}
                            <div class="card mb-2">
                                <div class="card-body p-3">
                                    <h6 class="card-title">{{ task.title }}</h6>
                                    <p class="card-text small text-muted">
                                        📁 {{ task.project.name if task.project else '個人タスク' }}
                                    </p>
                                    <div class="d-flex justify-content-between align-items-center">
                                        <span class="badge bg-danger">
                                            ⚡ あと{{ (task.due_date - task.due_date.today()).days }}日
                                        </span>
                                        <a href="{{ url_for('project.view_project', project_id=task.project_id) if task.project_id else '#' }}" 
                                           class="btn btn-sm btn-outline-danger">
                                            詳細
                                        </a>
                                    </div>
                                </div>
                            </div>
                            {% else %}
                            <p class="text-muted text-center">緊急タスクはありません</p>
                            {% endfor %}
                        </div>
                    </div>
                </div>

                <!-- 今週期限のタスク -->
                <div class="col-md-6 mb-4">
                    <div class="card border-info">
                        <div class="card-header bg-info text-white">
                            <h6 class="mb-0">
                                <i class="bi bi-calendar-week"></i> 今週期限 - {{ this_week_tasks|length }}件
                            </h6>
                        </div>
                        <div class="card-body p-2">
                            {% for task in this_week_tasks %}
                            <div class="card mb-2">
                                <div class="card-body p-3">
                                    <h6 class="card-title">{{ task.title }}</h6>
                                    <p class="card-text small text-muted">
                                        📁 {{ task.project.name if task.project else '個人タスク' }}
                                    </p>
                                    <div class="d-flex justify-content-between align-items-center">
                                        <span class="badge bg-info">
                                            📅 {{ task.due_date.strftime('%m/%d') }}期限
                                        </span>
                                        <a href="{{ url_for('project.view_project', project_id=task.project_id) if task.project_id else '#' }}" 
                                           class="btn btn-sm btn-outline-info">
                                            詳細
                                        </a>
                                    </div>
                                </div>
                            </div>
                            {% else %}
                            <p class="text-muted text-center">今週期限のタスクはありません</p>
                            {% endfor %}
                        </div>
                    </div>
                </div>
            </div>

            <!-- 期限未設定タスク -->
            {% if no_deadline_tasks %}
            <div class="card">
                <div class="card-header bg-secondary text-white">
                    <h6 class="mb-0">
                        <i class="bi bi-calendar-x"></i> 期限未設定のタスク ({{ no_deadline_tasks|length }}件)
                    </h6>
                </div>
                <div class="card-body">
                    <div class="alert alert-info">
                        <i class="bi bi-lightbulb"></i> 
                        期限を設定すると、より効率的にタスク管理ができます。
                        重要なタスクには期限を設定することをおすすめします。
                    </div>
                    <div class="row">
                        {% for task in no_deadline_tasks[:6] %}
                        <div class="col-md-4 mb-2">
                            <div class="d-flex justify-content-between align-items-center">
                                <span class="small">📋 {{ task.title[:20] }}{% if task.title|length > 20 %}...{% endif %}</span>
                                <a href="{{ url_for('project.view_project', project_id=task.project_id) if task.project_id else '#' }}" 
                                   class="btn btn-sm btn-outline-secondary">
                                    設定
                                </a>
                            </div>
                        </div>
                        {% endfor %}
                        {% if no_deadline_tasks|length > 6 %}
                        <div class="col-12 text-center">
                            <small class="text-muted">他 {{ no_deadline_tasks|length - 6 }} 件</small>
                        </div>
                        {% endif %}
                    </div>
                </div>
            </div>
            {% endif %}
        </div>
    </div>
</div>
{% endblock %}
```

### 5. DateHelperをTemplateで使用するためのフィルター追加

```python
# app/__init__.py に追加
from app.utils.date_helper import DateHelper

def create_app():
    # 既存のコード...
    
    # カスタムフィルターを追加
    @app.template_filter('urgency_badge')
    def urgency_badge_filter(due_date):
        return DateHelper.get_urgency_badge(due_date)
    
    @app.template_filter('remaining_days')
    def remaining_days_filter(due_date):
        return DateHelper.get_remaining_days(due_date)
    
    return app
```

---

## ポイント解説

### 1. 期限管理の重要性

期限管理は「時間という限られた資源の最適化」です！

**効果**:
- 🎯 **優先順位の明確化**: 緊急度で作業順序が決まる
- ⚡ **集中力向上**: 期限があると集中できる
- 📈 **計画性の向上**: 逆算して計画を立てる習慣
- 🔄 **継続的改善**: 見積もり精度が向上

### 2. 視覚的な緊急度表示

色とアイコンで緊急度を直感的に表現：

- 🔴 **期限切れ**: 赤色（最優先で対応）
- 🟡 **今日期限**: 黄色（今日中に完了）
- 🟠 **緊急**: オレンジ（3日以内）
- 🔵 **注意**: 青色（1週間以内）
- ⚫ **通常**: グレー（余裕あり）

### 3. カレンダー機能の価値

月間カレンダーで「全体の流れ」が見える化される：

- 📅 **月間スケジュール**: 1ヶ月の作業分布が分かる
- 🗓️ **繁忙期の予測**: タスクが集中する期間を事前に把握
- 📊 **作業量の調整**: 負荷の偏りを調整できる

---

## 今日の成果

すごい！今日でこんなことができるようになったよ：

1. **期限管理システム**: 緊急度の自動判定と表示
2. **カレンダー表示**: 月間スケジュールの可視化
3. **期限ダッシュボード**: 緊急度別のタスク整理
4. **アラート機能**: 期限切れ・緊急タスクの警告
5. **残り日数計算**: 「あと何日」の自動表示

### 動作確認の手順

```bash
# 1. アプリを起動
task run

# 2. ブラウザで確認
# タスクに期限を設定 → カレンダー表示確認
# /calendar でカレンダー機能確認
# /deadline-dashboard で期限管理確認
```

**期待される結果**:
- 期限に応じた緊急度表示
- カレンダーでの月間予定確認
- 期限切れタスクの警告表示

---

## まとめ

- タスクとプロジェクトに期限管理機能を実装した
- 緊急度の自動判定と視覚的な表示を追加した
- カレンダー表示で月間スケジュールを可視化した
- 期限管理ダッシュボードで効率的な作業計画を支援した

明日は「探したいものがすぐ見つかる！」検索機能を追加して、大量のタスクやプロジェクトを効率的に管理できるアプリに進化させよう！フィルター機能やキーワード検索で、欲しい情報がすぐに見つかるようになるよ！

**今日の君へ**: 期限管理機能の追加で、君のアプリは「時間を意識したプロジェクト管理」ができるようになった。これは実際のビジネスでも最重要機能の一つ。緊急度の可視化とカレンダー表示で、ユーザーが「いつまでに何をすべきか」を直感的に把握できる素晴らしいツールになったね！ ⏰

---
