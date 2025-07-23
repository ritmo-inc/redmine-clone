# Day 9: 🎯 「君の担当はこれ！」タスク担当者機能

---

## 今日のゴール

プロジェクト内のタスクに担当者を設定できる機能を作ろう！「誰がそのタスクをやるのか？」を明確にして、本格的なチーム開発ツールに進化させるよ ✨

---

## なぜこれを学ぶのか？

チームワークの基本は「役割分担」です！

例えば、文化祭の準備を思い出してみてください：

- 🎨 **ポスター作成**: 絵が得意な田中さん
- 📢 **宣伝活動**: 声が大きい佐藤さん  
- 🍩 **お菓子作り**: 料理上手な山田さん
- 📋 **全体進行**: クラス委員の鈴木さん

「誰が何をやるか」が明確だから、みんなが迷わず動けるし、責任感も生まれますよね？

今日作る担当者機能で、君のアプリも本格的なプロジェクト管理ツールになります！

---

## 実装内容

### 1. Task モデルの拡張（担当者追加）

```python
# app/models/task.py を更新
from app import db
from datetime import datetime

class Task(db.Model):
    """タスクモデル - 担当者機能付き"""
    id = db.Column(db.Integer, primary_key=True)
    
    # 基本情報
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    
    # ステータス・優先度
    status = db.Column(db.String(20), default='todo', 
                       comment='todo: 未着手, in_progress: 進行中, completed: 完了')
    priority = db.Column(db.String(10), default='medium',
                        comment='high: 高, medium: 中, low: 低')
    
    # 担当者情報（新規追加）
    assignee_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True,
                           comment='タスクの担当者')
    
    # プロジェクト関連
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=True)
    creator_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False,
                          comment='タスク作成者')
    
    # 日時情報
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    # 期限（新規追加）
    due_date = db.Column(db.Date, nullable=True, comment='タスクの期限')
    
    # リレーション
    creator = db.relationship('User', foreign_keys=[creator_id], backref='created_tasks')
    assignee = db.relationship('User', foreign_keys=[assignee_id], backref='assigned_tasks')
    project = db.relationship('Project', backref='tasks')
    
    def __repr__(self):
        return f'<Task {self.title}>'
    
    @property
    def status_badge(self):
        """ステータスバッジを取得"""
        badges = {
            'todo': {'text': '📋 未着手', 'class': 'bg-secondary'},
            'in_progress': {'text': '⚡ 進行中', 'class': 'bg-warning'},
            'completed': {'text': '✅ 完了', 'class': 'bg-success'}
        }
        return badges.get(self.status, badges['todo'])
    
    @property
    def priority_badge(self):
        """優先度バッジを取得"""
        badges = {
            'high': {'text': '🔴 高', 'class': 'bg-danger'},
            'medium': {'text': '🟡 中', 'class': 'bg-warning'},
            'low': {'text': '🟢 低', 'class': 'bg-success'}
        }
        return badges.get(self.priority, badges['medium'])
    
    @property
    def assignee_display(self):
        """担当者表示用"""
        if self.assignee:
            return f"👤 {self.assignee.username}"
        return "👤 未割り当て"
    
    @property
    def is_overdue(self):
        """期限切れかどうか"""
        if not self.due_date:
            return False
        from datetime import date
        return self.due_date < date.today() and self.status != 'completed'
    
    def assign_to(self, user):
        """タスクを担当者に割り当て"""
        self.assignee_id = user.id
        self.updated_at = datetime.utcnow()
        
        # ステータスが未着手の場合は進行中に変更
        if self.status == 'todo':
            self.status = 'in_progress'
    
    def unassign(self):
        """担当者を解除"""
        self.assignee_id = None
        self.updated_at = datetime.utcnow()
        
        # 進行中の場合は未着手に戻す
        if self.status == 'in_progress':
            self.status = 'todo'
    
    def complete_task(self):
        """タスクを完了"""
        self.status = 'completed'
        self.completed_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
    
    def reopen_task(self):
        """タスクを再開"""
        self.status = 'in_progress' if self.assignee_id else 'todo'
        self.completed_at = None
        self.updated_at = datetime.utcnow()
```

### 2. タスク管理ルートの更新

```python
# app/routes/task.py を新規作成/更新
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.task import Task
from app.models.project import Project, ProjectMember
from app.models.user import User
from datetime import datetime, date

task_bp = Blueprint('task', __name__)

@task_bp.route('/projects/<int:project_id>/tasks/new', methods=['GET', 'POST'])
@login_required
def create_task(project_id):
    """プロジェクト内にタスクを作成"""
    
    project = Project.query.get_or_404(project_id)
    
    # プロジェクトメンバーかチェック
    is_member = ProjectMember.query.filter_by(
        project_id=project_id,
        user_id=current_user.id
    ).first()
    
    if not is_member:
        flash('このプロジェクトにアクセスする権限がありません', 'error')
        return redirect(url_for('project.list_projects'))
    
    # プロジェクトメンバー一覧を取得（担当者選択用）
    members = db.session.query(User).join(ProjectMember).filter(
        ProjectMember.project_id == project_id
    ).all()
    
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        priority = request.form['priority']
        assignee_id = request.form.get('assignee_id')
        due_date_str = request.form.get('due_date')
        
        # 入力チェック
        if not title:
            flash('タスク名は必須です', 'error')
            return render_template('tasks/new.html', project=project, members=members)
        
        # 期限日付の処理
        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('日付の形式が正しくありません', 'error')
                return render_template('tasks/new.html', project=project, members=members)
        
        # 担当者チェック
        assignee = None
        if assignee_id:
            assignee = User.query.get(assignee_id)
            # 担当者がプロジェクトメンバーかチェック
            assignee_member = ProjectMember.query.filter_by(
                project_id=project_id,
                user_id=assignee_id
            ).first()
            if not assignee_member:
                flash('指定された担当者はプロジェクトメンバーではありません', 'error')
                return render_template('tasks/new.html', project=project, members=members)
        
        # タスクを作成
        task = Task(
            title=title,
            description=description,
            priority=priority,
            project_id=project_id,
            creator_id=current_user.id,
            assignee_id=assignee_id,
            due_date=due_date,
            status='in_progress' if assignee_id else 'todo'
        )
        
        db.session.add(task)
        db.session.commit()
        
        success_msg = f'タスク「{title}」を作成しました！'
        if assignee:
            success_msg += f' 担当者: {assignee.username}'
        flash(success_msg, 'success')
        
        return redirect(url_for('project.view_project', project_id=project_id))
    
    return render_template('tasks/new.html', project=project, members=members)

@task_bp.route('/tasks/<int:task_id>/assign', methods=['POST'])
@login_required
def assign_task(task_id):
    """タスクに担当者を割り当て"""
    
    task = Task.query.get_or_404(task_id)
    
    # プロジェクトメンバーかチェック
    is_member = ProjectMember.query.filter_by(
        project_id=task.project_id,
        user_id=current_user.id
    ).first()
    
    if not is_member:
        flash('このタスクを編集する権限がありません', 'error')
        return redirect(url_for('project.list_projects'))
    
    assignee_id = request.form.get('assignee_id')
    
    if assignee_id:
        # 担当者を設定
        assignee = User.query.get(assignee_id)
        if assignee:
            # 担当者がプロジェクトメンバーかチェック
            assignee_member = ProjectMember.query.filter_by(
                project_id=task.project_id,
                user_id=assignee_id
            ).first()
            
            if assignee_member:
                task.assign_to(assignee)
                db.session.commit()
                flash(f'{assignee.username}さんを担当者に設定しました！', 'success')
            else:
                flash('指定された担当者はプロジェクトメンバーではありません', 'error')
    else:
        # 担当者を解除
        old_assignee = task.assignee.username if task.assignee else '不明'
        task.unassign()
        db.session.commit()
        flash(f'{old_assignee}さんの担当を解除しました', 'info')
    
    return redirect(url_for('project.view_project', project_id=task.project_id))

@task_bp.route('/tasks/<int:task_id>/status', methods=['POST'])
@login_required
def update_task_status(task_id):
    """タスクのステータスを更新"""
    
    task = Task.query.get_or_404(task_id)
    
    # タスクの担当者または作成者のみ変更可能
    if task.assignee_id != current_user.id and task.creator_id != current_user.id:
        flash('このタスクのステータスを変更する権限がありません', 'error')
        return redirect(url_for('project.view_project', project_id=task.project_id))
    
    new_status = request.form.get('status')
    
    if new_status in ['todo', 'in_progress', 'completed']:
        old_status = task.status
        
        if new_status == 'completed':
            task.complete_task()
            flash(f'タスク「{task.title}」を完了しました！🎉', 'success')
        elif old_status == 'completed':
            task.reopen_task()
            flash(f'タスク「{task.title}」を再開しました', 'info')
        else:
            task.status = new_status
            task.updated_at = datetime.utcnow()
            flash(f'タスクのステータスを更新しました', 'info')
        
        db.session.commit()
    
    return redirect(url_for('project.view_project', project_id=task.project_id))

@task_bp.route('/my-tasks')
@login_required
def my_tasks():
    """自分の担当タスク一覧"""
    
    # 自分が担当しているタスク
    assigned_tasks = Task.query.filter_by(assignee_id=current_user.id).all()
    
    # ステータス別に分類
    todo_tasks = [t for t in assigned_tasks if t.status == 'todo']
    in_progress_tasks = [t for t in assigned_tasks if t.status == 'in_progress']
    completed_tasks = [t for t in assigned_tasks if t.status == 'completed']
    
    # 期限切れタスク
    overdue_tasks = [t for t in assigned_tasks if t.is_overdue]
    
    return render_template('tasks/my_tasks.html', 
                         todo_tasks=todo_tasks,
                         in_progress_tasks=in_progress_tasks,
                         completed_tasks=completed_tasks,
                         overdue_tasks=overdue_tasks)
```

### 3. タスク作成画面テンプレート

```html
<!-- app/templates/tasks/new.html -->
{% extends "layout.html" %}
{% block title %}新しいタスク作成 - {{ project.name }}{% endblock %}

{% block content %}
<div class="container mt-4">
    <div class="row justify-content-center">
        <div class="col-md-8">
            <div class="card shadow">
                <div class="card-header bg-primary text-white">
                    <h4 class="mb-0">
                        <i class="fas fa-plus"></i> 新しいタスク作成
                    </h4>
                    <small>プロジェクト: {{ project.name }}</small>
                </div>
                <div class="card-body">
                    <form method="POST">
                        <div class="form-group mb-3">
                            <label for="title">タスク名 <span class="text-danger">*</span></label>
                            <input type="text" 
                                   class="form-control" 
                                   id="title" 
                                   name="title" 
                                   placeholder="例：ホームページのデザイン作成" 
                                   required>
                        </div>

                        <div class="form-group mb-3">
                            <label for="description">詳細説明</label>
                            <textarea class="form-control" 
                                      id="description" 
                                      name="description" 
                                      rows="4" 
                                      placeholder="タスクの詳細、注意事項などを記入"></textarea>
                        </div>

                        <div class="row">
                            <div class="col-md-6">
                                <div class="form-group mb-3">
                                    <label for="priority">優先度</label>
                                    <select class="form-control" id="priority" name="priority">
                                        <option value="low">🟢 低優先度</option>
                                        <option value="medium" selected>🟡 中優先度</option>
                                        <option value="high">🔴 高優先度</option>
                                    </select>
                                </div>
                            </div>
                            <div class="col-md-6">
                                <div class="form-group mb-3">
                                    <label for="due_date">期限日</label>
                                    <input type="date" class="form-control" id="due_date" name="due_date">
                                </div>
                            </div>
                        </div>

                        <div class="form-group mb-3">
                            <label for="assignee_id">担当者</label>
                            <select class="form-control" id="assignee_id" name="assignee_id">
                                <option value="">👤 担当者を選択（任意）</option>
                                {% for member in members %}
                                <option value="{{ member.id }}">
                                    👤 {{ member.username }}
                                    {% if member.id == current_user.id %}（自分）{% endif %}
                                </option>
                                {% endfor %}
                            </select>
                            <small class="form-text text-muted">
                                担当者を設定すると、タスクは自動的に「進行中」になります
                            </small>
                        </div>

                        <div class="form-group text-center">
                            <button type="submit" class="btn btn-primary btn-lg">
                                <i class="fas fa-rocket"></i> タスクを作成
                            </button>
                            <a href="{{ url_for('project.view_project', project_id=project.id) }}" 
                               class="btn btn-secondary btn-lg ml-2">
                                キャンセル
                            </a>
                        </div>
                    </form>
                </div>
            </div>

            <!-- タスク作成のヒント -->
            <div class="card mt-4">
                <div class="card-header bg-info text-white">
                    <h6 class="mb-0">💡 効果的なタスク作成のコツ</h6>
                </div>
                <div class="card-body">
                    <div class="row">
                        <div class="col-md-6">
                            <h6>📝 タスク名のコツ</h6>
                            <ul class="small">
                                <li>動詞で始める（「作成する」「確認する」）</li>
                                <li>具体的に書く（「ページ」ではなく「トップページ」）</li>
                                <li>1-2時間で終わる粒度にする</li>
                            </ul>
                        </div>
                        <div class="col-md-6">
                            <h6>👥 担当者選択のコツ</h6>
                            <ul class="small">
                                <li>その人の得意分野を考慮する</li>
                                <li>作業負荷を均等に分散する</li>
                                <li>緊急度の高いタスクは経験者に</li>
                            </ul>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}
```

### 4. 自分のタスク一覧画面

```html
<!-- app/templates/tasks/my_tasks.html -->
{% extends "layout.html" %}
{% block title %}マイタスク - {{ current_user.username }}{% endblock %}

{% block content %}
<div class="container mt-4">
    <div class="row">
        <div class="col-12">
            <div class="d-flex justify-content-between align-items-center mb-4">
                <h2>📋 {{ current_user.username }}さんのタスク</h2>
                <a href="{{ url_for('project.list_projects') }}" class="btn btn-outline-primary">
                    <i class="fas fa-folder"></i> プロジェクト一覧
                </a>
            </div>

            {% if overdue_tasks %}
            <!-- 期限切れタスク（緊急） -->
            <div class="alert alert-danger">
                <h5><i class="fas fa-exclamation-triangle"></i> 期限切れのタスクがあります！</h5>
                {% for task in overdue_tasks %}
                <div class="d-flex justify-content-between align-items-center">
                    <span>📋 {{ task.title }} （期限：{{ task.due_date.strftime('%m/%d') }}）</span>
                    <a href="{{ url_for('project.view_project', project_id=task.project_id) }}" 
                       class="btn btn-sm btn-danger">
                        すぐに確認
                    </a>
                </div>
                {% endfor %}
            </div>
            {% endif %}

            <div class="row">
                <!-- 未着手タスク -->
                <div class="col-md-4 mb-4">
                    <div class="card">
                        <div class="card-header bg-secondary text-white">
                            <h5 class="mb-0">📋 未着手 ({{ todo_tasks|length }})</h5>
                        </div>
                        <div class="card-body p-2">
                            {% for task in todo_tasks %}
                            <div class="card mb-2 border-left-secondary">
                                <div class="card-body p-3">
                                    <h6 class="card-title">{{ task.title }}</h6>
                                    <p class="card-text small text-muted">
                                        {{ task.description[:50] }}{% if task.description|length > 50 %}...{% endif %}
                                    </p>
                                    <div class="d-flex justify-content-between align-items-center">
                                        <span class="badge {{ task.priority_badge.class }}">
                                            {{ task.priority_badge.text }}
                                        </span>
                                        {% if task.due_date %}
                                        <small class="text-muted">
                                            <i class="fas fa-calendar"></i> {{ task.due_date.strftime('%m/%d') }}
                                        </small>
                                        {% endif %}
                                    </div>
                                    <div class="mt-2">
                                        <form method="POST" action="{{ url_for('task.update_task_status', task_id=task.id) }}" style="display: inline;">
                                            <input type="hidden" name="status" value="in_progress">
                                            <button type="submit" class="btn btn-sm btn-warning">
                                                ⚡ 開始
                                            </button>
                                        </form>
                                        <a href="{{ url_for('project.view_project', project_id=task.project_id) }}" 
                                           class="btn btn-sm btn-outline-primary">
                                            詳細
                                        </a>
                                    </div>
                                </div>
                            </div>
                            {% else %}
                            <p class="text-muted text-center">未着手のタスクはありません</p>
                            {% endfor %}
                        </div>
                    </div>
                </div>

                <!-- 進行中タスク -->
                <div class="col-md-4 mb-4">
                    <div class="card">
                        <div class="card-header bg-warning text-white">
                            <h5 class="mb-0">⚡ 進行中 ({{ in_progress_tasks|length }})</h5>
                        </div>
                        <div class="card-body p-2">
                            {% for task in in_progress_tasks %}
                            <div class="card mb-2 border-left-warning">
                                <div class="card-body p-3">
                                    <h6 class="card-title">{{ task.title }}</h6>
                                    <p class="card-text small text-muted">
                                        {{ task.description[:50] }}{% if task.description|length > 50 %}...{% endif %}
                                    </p>
                                    <div class="d-flex justify-content-between align-items-center">
                                        <span class="badge {{ task.priority_badge.class }}">
                                            {{ task.priority_badge.text }}
                                        </span>
                                        {% if task.due_date %}
                                        <small class="text-muted">
                                            <i class="fas fa-calendar"></i> {{ task.due_date.strftime('%m/%d') }}
                                        </small>
                                        {% endif %}
                                    </div>
                                    <div class="mt-2">
                                        <form method="POST" action="{{ url_for('task.update_task_status', task_id=task.id) }}" style="display: inline;">
                                            <input type="hidden" name="status" value="completed">
                                            <button type="submit" class="btn btn-sm btn-success">
                                                ✅ 完了
                                            </button>
                                        </form>
                                        <a href="{{ url_for('project.view_project', project_id=task.project_id) }}" 
                                           class="btn btn-sm btn-outline-primary">
                                            詳細
                                        </a>
                                    </div>
                                </div>
                            </div>
                            {% else %}
                            <p class="text-muted text-center">進行中のタスクはありません</p>
                            {% endfor %}
                        </div>
                    </div>
                </div>

                <!-- 完了タスク -->
                <div class="col-md-4 mb-4">
                    <div class="card">
                        <div class="card-header bg-success text-white">
                            <h5 class="mb-0">✅ 完了 ({{ completed_tasks|length }})</h5>
                        </div>
                        <div class="card-body p-2">
                            {% for task in completed_tasks[:5] %}
                            <div class="card mb-2 border-left-success">
                                <div class="card-body p-3">
                                    <h6 class="card-title">{{ task.title }}</h6>
                                    <p class="card-text small text-muted">
                                        完了日: {{ task.completed_at.strftime('%m/%d %H:%M') if task.completed_at else '不明' }}
                                    </p>
                                    <div class="mt-2">
                                        <form method="POST" action="{{ url_for('task.update_task_status', task_id=task.id) }}" style="display: inline;">
                                            <input type="hidden" name="status" value="in_progress">
                                            <button type="submit" class="btn btn-sm btn-outline-warning">
                                                ↶ 再開
                                            </button>
                                        </form>
                                        <a href="{{ url_for('project.view_project', project_id=task.project_id) }}" 
                                           class="btn btn-sm btn-outline-primary">
                                            詳細
                                        </a>
                                    </div>
                                </div>
                            </div>
                            {% else %}
                            <p class="text-muted text-center">完了したタスクはありません</p>
                            {% endfor %}
                            
                            {% if completed_tasks|length > 5 %}
                            <p class="text-center">
                                <small class="text-muted">他 {{ completed_tasks|length - 5 }} 件の完了タスク</small>
                            </p>
                            {% endif %}
                        </div>
                    </div>
                </div>
            </div>

            <!-- 統計情報 -->
            <div class="row mt-4">
                <div class="col-12">
                    <div class="card">
                        <div class="card-header">
                            <h5 class="mb-0">📊 今日の頑張り度</h5>
                        </div>
                        <div class="card-body">
                            <div class="row text-center">
                                <div class="col-md-3">
                                    <h3 class="text-primary">{{ todo_tasks|length }}</h3>
                                    <p class="text-muted">これからやること</p>
                                </div>
                                <div class="col-md-3">
                                    <h3 class="text-warning">{{ in_progress_tasks|length }}</h3>
                                    <p class="text-muted">いま頑張ってること</p>
                                </div>
                                <div class="col-md-3">
                                    <h3 class="text-success">{{ completed_tasks|length }}</h3>
                                    <p class="text-muted">やり遂げたこと</p>
                                </div>
                                <div class="col-md-3">
                                    <h3 class="text-danger">{{ overdue_tasks|length }}</h3>
                                    <p class="text-muted">急いでやること</p>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>

<style>
.border-left-secondary { border-left: 4px solid #6c757d !important; }
.border-left-warning { border-left: 4px solid #ffc107 !important; }
.border-left-success { border-left: 4px solid #28a745 !important; }

.card {
    transition: transform 0.2s ease-in-out;
}

.card:hover {
    transform: translateY(-2px);
}
</style>
{% endblock %}
```

---

## ポイント解説

### 1. 担当者機能の重要性

担当者機能は「責任の明確化」と「作業効率の向上」を実現します！

**メリット**:
- 🎯 **責任感の向上**: 「自分の仕事」だと認識する
- 📈 **進捗の可視化**: 誰が何をしているかが一目で分かる  
- 🔄 **作業の重複防止**: 同じ作業を複数人がやることを防ぐ
- 📊 **負荷の分散**: チーム全体の作業バランスを調整

### 2. ステータス管理の工夫

タスクに3つのステータスを持たせることで、進捗が分かりやすくなります：

```
📋 未着手 → ⚡ 進行中 → ✅ 完了
```

**ポイント**:
- 担当者が設定されると自動的に「進行中」になる
- 担当者解除で「未着手」に戻る
- 完了時に完了日時を記録

### 3. マイタスク画面の意義

**「自分専用の作業板」** を作ることで：

- 朝一番に「今日やること」が確認できる
- 期限切れタスクに気づける
- 達成感を感じられる（完了数が見える）

実際の業務でも、Trello、Asana、Jiraなどのツールが同じような画面構成を採用してるんです！

---

## 今日の成果

すごい！今日でこんなことができるようになったよ：

1. **タスク担当者機能**: 誰が何をやるかが明確
2. **ステータス管理**: 未着手→進行中→完了の流れ
3. **マイタスク画面**: 自分専用の作業ボード
4. **期限管理**: 期限切れタスクの警告表示
5. **チーム連携**: プロジェクトメンバー間での役割分担

### 動作確認の手順

```bash
# 1. アプリを起動
task run

# 2. ブラウザで確認
# ログイン → プロジェクト → タスク作成
# 担当者を設定して動作確認
# /my-tasks で自分のタスク一覧確認
```

**期待される結果**:
- タスクに担当者を設定できる
- ステータスが自動的に変わる
- マイタスク画面で整理された表示

---

## まとめ

- プロジェクト内でのタスク割り当て機能を実装した
- ステータス管理でタスクの進捗を可視化した  
- マイタスク画面で個人の作業を整理した
- 期限管理で緊急度を把握できるようにした

明日は「あと何日？」期限管理機能を強化して、より実用的なプロジェクト管理ツールに進化させよう！カレンダー表示や期限アラート機能で、デッドラインを見逃さないアプリが完成するよ！

**今日の君へ**: タスクに担当者を設定する機能は、個人用アプリからチーム用アプリへの重要な進化ポイントだ。これで君のアプリは本格的なプロジェクト管理ツールの仲間入り！明日からはさらに実用的な機能を追加していこう！ 🚀

---
