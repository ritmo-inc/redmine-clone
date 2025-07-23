# Day 9: 🎯 「君の担当はこれ！」担当者機能

---

## 今日のゴール

タスクに担当者を割り当てる機能を完成させ、役割分担ができるチームワークシステムを作る

---

## なぜこれを学ぶのか？

チームで作業する時の最大のポイントは「誰が何をするか」を明確にすること。担当者機能により、責任の所在が明確になり、作業効率が大幅に向上します。

**例え話**: 学園祭の準備で「ポスター担当」「音響担当」「司会担当」のように役割を決めることで、全員が何をすべきか分かり、重複や漏れを防げます。

---

## 実装内容

### 1. タスク作成・編集フォームの拡張

```python
# app/forms/task.py
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, DateTimeField, SubmitField
from wtforms.validators import DataRequired, Length, Optional
from wtforms.widgets import DateTimeLocalInput

from app.models.user import User
from app.models.project import Project

class TaskForm(FlaskForm):
    """タスク作成・編集フォーム"""
    title = StringField(
        'タスク名',
        validators=[
            DataRequired(message='タスク名は必須です'),
            Length(min=1, max=200, message='タスク名は200文字以内で入力してください')
        ]
    )
    
    description = TextAreaField(
        '詳細説明',
        validators=[Optional()],
        render_kw={'rows': 4, 'placeholder': 'タスクの詳細説明（任意）'}
    )
    
    assigned_to = SelectField(
        '担当者',
        choices=[],
        coerce=int,
        validators=[Optional()]
    )
    
    priority = SelectField(
        '優先度',
        choices=[
            ('low', '🟢 低'),
            ('medium', '🟡 中'),
            ('high', '🔴 高')
        ],
        default='medium'
    )
    
    status = SelectField(
        'ステータス',
        choices=[
            ('todo', '📋 未着手'),
            ('in_progress', '🔄 進行中'),
            ('done', '✅ 完了')
        ],
        default='todo'
    )
    
    due_date = DateTimeField(
        '期限',
        validators=[Optional()],
        widget=DateTimeLocalInput(),
        format='%Y-%m-%dT%H:%M'
    )
    
    submit = SubmitField('保存')
    
    def __init__(self, project=None, *args, **kwargs):
        super(TaskForm, self).__init__(*args, **kwargs)
        
        # プロジェクトメンバーを担当者の選択肢に追加
        if project:
            choices = [('', '担当者を選択...')]
            for member in project.members:
                choices.append((member.user.id, f'{member.user.name} ({member.role_display})'))
            self.assigned_to.choices = choices
```

### 2. タスク管理ルートの実装

```python
# app/routes/task.py
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from app import db
from app.models.task import Task
from app.models.project import Project
from app.forms.task import TaskForm

task_bp = Blueprint('task', __name__, url_prefix='/tasks')

@task_bp.route('/<int:project_id>/new', methods=['GET', 'POST'])
@login_required
def create(project_id):
    """
    Day 9: 新しいタスクの作成（担当者付き）
    """
    project = db.get_or_404(Project, project_id)
    
    # プロジェクトメンバーかチェック
    if not project.is_member(current_user):
        flash('❌ このプロジェクトにタスクを作成する権限がありません', 'error')
        return redirect(url_for('project.detail', project_id=project.id))
    
    form = TaskForm(project=project)
    
    if form.validate_on_submit():
        task = Task(
            title=form.title.data,
            description=form.description.data,
            project_id=project.id,
            created_by=current_user.id,
            priority=form.priority.data,
            status=form.status.data,
            due_date=form.due_date.data
        )
        
        # 担当者が選択されている場合
        if form.assigned_to.data:
            task.assigned_to = form.assigned_to.data
        
        db.session.add(task)
        db.session.commit()
        
        # 担当者への通知メッセージ
        if task.assignee:
            flash(
                f'📋 タスク「{task.title}」を作成し、{task.assignee.name}さんに割り当てました！',
                'success'
            )
        else:
            flash(f'📋 タスク「{task.title}」を作成しました！', 'success')
        
        return redirect(url_for('project.detail', project_id=project.id))
    
    return render_template('task/create.html', form=form, project=project)

@task_bp.route('/<int:task_id>')
@login_required
def detail(task_id):
    """
    Day 9: タスク詳細表示
    """
    task = db.get_or_404(Task, task_id)
    
    # プロジェクトメンバーかチェック
    if not task.project.is_member(current_user):
        flash('❌ このタスクにアクセスする権限がありません', 'error')
        return redirect(url_for('project.index'))
    
    return render_template('task/detail.html', task=task)

@task_bp.route('/<int:task_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(task_id):
    """
    Day 9: タスク編集（担当者変更含む）
    """
    task = db.get_or_404(Task, task_id)
    
    # 編集権限チェック（作成者、担当者、プロジェクト管理者）
    can_edit = (
        task.created_by == current_user.id or
        task.assigned_to == current_user.id or
        task.project.is_admin(current_user)
    )
    
    if not can_edit:
        flash('❌ このタスクを編集する権限がありません', 'error')
        return redirect(url_for('task.detail', task_id=task.id))
    
    form = TaskForm(project=task.project, obj=task)
    
    # 現在の担当者を選択状態に
    if task.assigned_to:
        form.assigned_to.data = task.assigned_to
    
    if form.validate_on_submit():
        old_assignee = task.assignee
        
        task.title = form.title.data
        task.description = form.description.data
        task.priority = form.priority.data
        task.status = form.status.data
        task.due_date = form.due_date.data
        task.assigned_to = form.assigned_to.data if form.assigned_to.data else None
        
        # 完了ステータスの場合、完了日時を設定
        if task.status == 'done' and not task.completed_at:
            task.mark_complete()
        elif task.status != 'done':
            task.completed_at = None
        
        db.session.commit()
        
        # 担当者変更の通知
        if old_assignee != task.assignee:
            if task.assignee:
                flash(
                    f'✅ タスクを更新し、{task.assignee.name}さんに担当者を変更しました！',
                    'success'
                )
            else:
                flash('✅ タスクを更新し、担当者を未割り当てにしました！', 'success')
        else:
            flash('✅ タスクを更新しました！', 'success')
        
        return redirect(url_for('task.detail', task_id=task.id))
    
    return render_template('task/edit.html', form=form, task=task)

@task_bp.route('/<int:task_id>/assign', methods=['POST'])
@login_required
def quick_assign(task_id):
    """
    Day 9: 担当者の素早い割り当て・変更
    """
    task = db.get_or_404(Task, task_id)
    
    # 割り当て権限チェック
    if not task.project.is_admin(current_user) and task.created_by != current_user.id:
        flash('❌ 担当者を変更する権限がありません', 'error')
        return redirect(url_for('task.detail', task_id=task.id))
    
    user_id = request.form.get('user_id')
    
    if user_id:
        # ユーザーがプロジェクトメンバーかチェック
        if not task.project.is_member_by_id(int(user_id)):
            flash('❌ 指定されたユーザーはプロジェクトメンバーではありません', 'error')
            return redirect(url_for('task.detail', task_id=task.id))
        
        old_assignee = task.assignee
        task.assigned_to = int(user_id)
        db.session.commit()
        
        new_assignee = task.assignee
        if old_assignee != new_assignee:
            flash(f'✅ 担当者を{new_assignee.name}さんに変更しました！', 'success')
    else:
        # 担当者を未割り当てに
        task.assigned_to = None
        db.session.commit()
        flash('✅ 担当者を未割り当てにしました', 'success')
    
    return redirect(url_for('task.detail', task_id=task.id))

@task_bp.route('/my-tasks')
@login_required
def my_tasks():
    """
    Day 9: 自分が担当しているタスク一覧
    """
    # 自分に割り当てられたタスク
    assigned_tasks = Task.query.filter_by(assigned_to=current_user.id).order_by(
        Task.due_date.asc().nullslast(),
        Task.priority.desc(),
        Task.created_at.desc()
    ).all()
    
    # ステータス別に分類
    todo_tasks = [task for task in assigned_tasks if task.status == 'todo']
    progress_tasks = [task for task in assigned_tasks if task.status == 'in_progress']
    done_tasks = [task for task in assigned_tasks if task.status == 'done']
    
    # 期限が近いタスク（3日以内）
    from datetime import datetime, timedelta
    urgent_deadline = datetime.now() + timedelta(days=3)
    urgent_tasks = [
        task for task in assigned_tasks 
        if task.due_date and task.due_date <= urgent_deadline and task.status != 'done'
    ]
    
    return render_template(
        'task/my_tasks.html',
        assigned_tasks=assigned_tasks,
        todo_tasks=todo_tasks,
        progress_tasks=progress_tasks,
        done_tasks=done_tasks,
        urgent_tasks=urgent_tasks
    )
```

### 3. プロジェクト詳細の担当者表示強化

```html
<!-- app/templates/project/detail.html (拡張) -->
{% extends "base.html" %}

{% block title %}{{ project.name }} - プロジェクト詳細{% endblock %}

{% block content %}
<div class="container">
    <!-- プロジェクトヘッダー -->
    <div class="row mb-4">
        <div class="col-md-8">
            <nav aria-label="breadcrumb">
                <ol class="breadcrumb">
                    <li class="breadcrumb-item">
                        <a href="{{ url_for('project.index') }}">プロジェクト</a>
                    </li>
                    <li class="breadcrumb-item active">{{ project.name }}</li>
                </ol>
            </nav>
            
            <h1>{{ project.name }}</h1>
            {% if project.description %}
                <p class="lead text-muted">{{ project.description }}</p>
            {% endif %}
        </div>
        <div class="col-md-4 text-md-end">
            <a href="{{ url_for('task.create', project_id=project.id) }}" 
               class="btn btn-primary">
                ➕ 新しいタスク
            </a>
            <a href="{{ url_for('project.members', project_id=project.id) }}" 
               class="btn btn-outline-secondary">
                👥 メンバー管理
            </a>
        </div>
    </div>

    <!-- 統計ダッシュボード -->
    <div class="row mb-4">
        <div class="col-md-3">
            <div class="card text-center">
                <div class="card-body">
                    <h5 class="card-title">📊 進捗率</h5>
                    <div class="display-4 text-success">{{ "%.0f"|format(stats.completion_rate) }}%</div>
                    <div class="progress">
                        <div class="progress-bar" style="width: {{ stats.completion_rate }}%"></div>
                    </div>
                </div>
            </div>
        </div>
        <div class="col-md-3">
            <div class="card text-center">
                <div class="card-body">
                    <h5 class="card-title">📋 未着手</h5>
                    <div class="display-4 text-secondary">{{ stats.todo_count }}</div>
                    <small class="text-muted">個のタスク</small>
                </div>
            </div>
        </div>
        <div class="col-md-3">
            <div class="card text-center">
                <div class="card-body">
                    <h5 class="card-title">🔄 進行中</h5>
                    <div class="display-4 text-warning">{{ stats.progress_count }}</div>
                    <small class="text-muted">個のタスク</small>
                </div>
            </div>
        </div>
        <div class="col-md-3">
            <div class="card text-center">
                <div class="card-body">
                    <h5 class="card-title">✅ 完了</h5>
                    <div class="display-4 text-success">{{ stats.done_count }}</div>
                    <small class="text-muted">個のタスク</small>
                </div>
            </div>
        </div>
    </div>

    <!-- タスク一覧（担当者別表示オプション付き） -->
    <div class="row">
        <div class="col-12">
            <div class="card">
                <div class="card-header d-flex justify-content-between align-items-center">
                    <h5 class="mb-0">📋 タスク一覧</h5>
                    <div class="btn-group" role="group">
                        <button type="button" class="btn btn-outline-primary active" 
                                onclick="showAllTasks()">すべて</button>
                        <button type="button" class="btn btn-outline-primary" 
                                onclick="showTasksByAssignee()">担当者別</button>
                        <button type="button" class="btn btn-outline-primary" 
                                onclick="showTasksByStatus()">ステータス別</button>
                    </div>
                </div>
                <div class="card-body">
                    <!-- 全タスク表示 -->
                    <div id="all-tasks">
                        {% if tasks %}
                            <div class="table-responsive">
                                <table class="table table-hover">
                                    <thead>
                                        <tr>
                                            <th>タスク名</th>
                                            <th>担当者</th>
                                            <th>ステータス</th>
                                            <th>優先度</th>
                                            <th>期限</th>
                                            <th>作成日</th>
                                            <th>アクション</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {% for task in tasks %}
                                        <tr>
                                            <td>
                                                <a href="{{ url_for('task.detail', task_id=task.id) }}" 
                                                   class="text-decoration-none">
                                                    <strong>{{ task.title }}</strong>
                                                </a>
                                                {% if task.description %}
                                                    <br><small class="text-muted">
                                                        {{ task.description[:50] }}
                                                        {% if task.description|length > 50 %}...{% endif %}
                                                    </small>
                                                {% endif %}
                                            </td>
                                            <td>
                                                {% if task.assignee %}
                                                    <span class="badge bg-info">
                                                        👤 {{ task.assignee.name }}
                                                    </span>
                                                {% else %}
                                                    <span class="text-muted">未割り当て</span>
                                                {% endif %}
                                            </td>
                                            <td>
                                                <span class="badge 
                                                    {% if task.status == 'done' %}bg-success
                                                    {% elif task.status == 'in_progress' %}bg-warning
                                                    {% else %}bg-secondary{% endif %}">
                                                    {{ task.status_display }}
                                                </span>
                                            </td>
                                            <td>
                                                <span class="badge 
                                                    {% if task.priority == 'high' %}bg-danger
                                                    {% elif task.priority == 'medium' %}bg-warning
                                                    {% else %}bg-success{% endif %}">
                                                    {{ task.priority_display }}
                                                </span>
                                            </td>
                                            <td>
                                                {% if task.due_date %}
                                                    {{ task.due_date.strftime('%Y/%m/%d') }}
                                                    <br><small class="text-muted">
                                                        {{ task.due_date.strftime('%H:%M') }}
                                                    </small>
                                                {% else %}
                                                    <span class="text-muted">未設定</span>
                                                {% endif %}
                                            </td>
                                            <td>
                                                {{ task.created_at.strftime('%Y/%m/%d') }}
                                                <br><small class="text-muted">
                                                    by {{ task.creator.name }}
                                                </small>
                                            </td>
                                            <td>
                                                <div class="btn-group-vertical btn-group-sm">
                                                    <a href="{{ url_for('task.detail', task_id=task.id) }}" 
                                                       class="btn btn-outline-primary btn-sm">
                                                        👁️ 詳細
                                                    </a>
                                                    <a href="{{ url_for('task.edit', task_id=task.id) }}" 
                                                       class="btn btn-outline-secondary btn-sm">
                                                        ✏️ 編集
                                                    </a>
                                                </div>
                                            </td>
                                        </tr>
                                        {% endfor %}
                                    </tbody>
                                </table>
                            </div>
                        {% else %}
                            <div class="text-center py-5">
                                <h4 class="text-muted">📋 タスクがありません</h4>
                                <p class="text-muted">最初のタスクを作成してみましょう！</p>
                                <a href="{{ url_for('task.create', project_id=project.id) }}" 
                                   class="btn btn-primary">
                                    ➕ 最初のタスクを作成
                                </a>
                            </div>
                        {% endif %}
                    </div>

                    <!-- 担当者別表示 -->
                    <div id="tasks-by-assignee" style="display: none;">
                        {% set assignees = tasks|groupby('assignee') %}
                        {% for assignee, assignee_tasks in assignees %}
                            <div class="mb-4">
                                <h6>
                                    {% if assignee %}
                                        👤 {{ assignee.name }} ({{ assignee_tasks|list|length }}個)
                                    {% else %}
                                        ❓ 未割り当て ({{ assignee_tasks|list|length }}個)
                                    {% endif %}
                                </h6>
                                <div class="row">
                                    {% for task in assignee_tasks %}
                                    <div class="col-md-6 col-lg-4 mb-2">
                                        <div class="card card-sm">
                                            <div class="card-body p-2">
                                                <h6 class="card-title">
                                                    <a href="{{ url_for('task.detail', task_id=task.id) }}" 
                                                       class="text-decoration-none">
                                                        {{ task.title }}
                                                    </a>
                                                </h6>
                                                <div class="d-flex justify-content-between">
                                                    <span class="badge 
                                                        {% if task.status == 'done' %}bg-success
                                                        {% elif task.status == 'in_progress' %}bg-warning
                                                        {% else %}bg-secondary{% endif %}">
                                                        {{ task.status_display }}
                                                    </span>
                                                    <span class="badge 
                                                        {% if task.priority == 'high' %}bg-danger
                                                        {% elif task.priority == 'medium' %}bg-warning
                                                        {% else %}bg-success{% endif %}">
                                                        {{ task.priority_display }}
                                                    </span>
                                                </div>
                                            </div>
                                        </div>
                                    </div>
                                    {% endfor %}
                                </div>
                            </div>
                        {% endfor %}
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!-- 担当者統計 -->
    <div class="row mt-4">
        <div class="col-12">
            <div class="card">
                <div class="card-header">
                    <h5>👥 メンバー別作業負荷</h5>
                </div>
                <div class="card-body">
                    {% set member_stats = {} %}
                    {% for member in project.members %}
                        {% set member_tasks = tasks|selectattr('assigned_to', 'equalto', member.user.id)|list %}
                        {% set _ = member_stats.update({member.user.id: {
                            'name': member.user.name,
                            'total': member_tasks|length,
                            'todo': member_tasks|selectattr('status', 'equalto', 'todo')|list|length,
                            'progress': member_tasks|selectattr('status', 'equalto', 'in_progress')|list|length,
                            'done': member_tasks|selectattr('status', 'equalto', 'done')|list|length
                        }}) %}
                    {% endfor %}
                    
                    <div class="row">
                        {% for user_id, stats in member_stats.items() %}
                        <div class="col-md-6 col-lg-4 mb-3">
                            <div class="card">
                                <div class="card-body text-center">
                                    <h6>👤 {{ stats.name }}</h6>
                                    <div class="row">
                                        <div class="col">
                                            <div class="text-muted small">全体</div>
                                            <div class="fw-bold">{{ stats.total }}</div>
                                        </div>
                                        <div class="col">
                                            <div class="text-muted small">未着手</div>
                                            <div class="text-secondary">{{ stats.todo }}</div>
                                        </div>
                                        <div class="col">
                                            <div class="text-muted small">進行中</div>
                                            <div class="text-warning">{{ stats.progress }}</div>
                                        </div>
                                        <div class="col">
                                            <div class="text-muted small">完了</div>
                                            <div class="text-success">{{ stats.done }}</div>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                        {% endfor %}
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>

<script>
function showAllTasks() {
    document.getElementById('all-tasks').style.display = 'block';
    document.getElementById('tasks-by-assignee').style.display = 'none';
    
    // ボタンのactive状態を切り替え
    document.querySelectorAll('.btn-group .btn').forEach(btn => btn.classList.remove('active'));
    event.target.classList.add('active');
}

function showTasksByAssignee() {
    document.getElementById('all-tasks').style.display = 'none';
    document.getElementById('tasks-by-assignee').style.display = 'block';
    
    // ボタンのactive状態を切り替え
    document.querySelectorAll('.btn-group .btn').forEach(btn => btn.classList.remove('active'));
    event.target.classList.add('active');
}

function showTasksByStatus() {
    // 実装は次回（Day 10）で追加
    alert('ステータス別表示は明日実装します！');
}
</script>
{% endblock %}
```

---

## ポイント解説

### 1. 担当者機能の設計思想

**例え話**: 料理の分担のように、誰が何を作るかを明確にする

```python
# 担当者の概念
task.assigned_to = user.id  # 「この人が担当」
task.assignee = user        # 「担当者の情報」
```

### 2. 権限管理の拡張

- **作成者**: タスクを作った人
- **担当者**: タスクを担当する人  
- **管理者**: プロジェクト全体を管理する人

それぞれに適切な権限を与えることで、混乱を防ぎます。

### 3. 負荷分散の可視化

メンバー別の作業負荷を表示することで：
- 作業の偏りを発見
- 適切な分担の判断
- チーム全体の効率向上

---

## 確認とテスト

### 1. 基本機能の確認

1. タスクに担当者を割り当て
2. 担当者別のタスク表示
3. 自分のタスク一覧の表示
4. 担当者の変更

### 2. 権限の確認

- 適切な人だけが担当者を変更できる
- 自分のタスクが正しく表示される
- プロジェクトメンバー以外は割り当てできない

---

## 今日の達成感

🎉 **チームワーク機能が大幅パワーアップ！**

今日あなたが身につけたスキル：
- 担当者管理システムの実装
- 権限制御の詳細設計  
- 負荷分散の可視化
- チーム効率化の考え方

**明日への期待**: 明日は期限管理機能を追加して、「いつまでに」を明確にし、計画的な作業ができるようにします！

---

## 次のステップ

**Day 10**: ⏰ 「いつまで？」期限管理機能
- タスクの期限設定
- 期限切れの警告表示
- カレンダー表示
- スケジュール管理の基本
