# Day 8: 👥 チーム機能の基盤 - プロジェクト管理システム

---

## 今日のゴール

今日からは「個人用アプリ」から「チーム用アプリ」へと進化させます。プロジェクト機能を追加して、複数の人で一緒にタスクを管理できるシステムの基盤を作ります。

---

## なぜこれを学ぶのか？

実際の仕事では、一人でタスクを完結することは少なく、チームで協力してプロジェクトを進めることがほとんどです。プロジェクト管理システムは、現代のビジネスに不可欠な機能です。

**例え話**: 今まで「個人の日記帳」だったものを、「チームの掲示板」に拡張するイメージです。

---

## 実装内容

### 1. プロジェクトモデルの作成

```python
# app/models/project_models.py（新規作成）
from datetime import datetime
from sqlalchemy.orm import relationship
from app import db

class Project(db.Model):
    """プロジェクトモデル"""
    __tablename__ = 'projects'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False, index=True)
    description = db.Column(db.Text)
    color = db.Column(db.String(7), default='#3498db')  # HEXカラーコード

    # ステータス管理
    status = db.Column(db.String(20), default='active')  # active, paused, completed

    # 作成者と権限
    owner_id = db.Column(db.Integer, db.ForeignKey('simple_users.id'), nullable=False)

    # 日時管理
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 関連性定義
    owner = relationship('SimpleUser', backref='owned_projects')
    tasks = relationship('ProjectTask', backref='project', cascade='all, delete-orphan')
    members = relationship('ProjectMember', backref='project', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Project {self.name}>'

    @property
    def member_count(self):
        """プロジェクトメンバー数"""
        return len(self.members)

    @property
    def task_count(self):
        """プロジェクト内タスク数"""
        return len(self.tasks)

    @property
    def completed_task_count(self):
        """完了タスク数"""
        return len([task for task in self.tasks if task.is_completed])

    @property
    def progress_percentage(self):
        """進捗率（パーセント）"""
        if self.task_count == 0:
            return 0
        return round((self.completed_task_count / self.task_count) * 100, 1)

    def is_member(self, user):
        """ユーザーがプロジェクトメンバーかどうか"""
        if self.owner_id == user.id:
            return True
        return any(member.user_id == user.id for member in self.members)

class ProjectMember(db.Model):
    """プロジェクトメンバー"""
    __tablename__ = 'project_members'

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('simple_users.id'), nullable=False)
    role = db.Column(db.String(20), default='member')  # member, admin
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 関連性定義
    user = relationship('SimpleUser', backref='project_memberships')

    __table_args__ = (db.UniqueConstraint('project_id', 'user_id'),)

class ProjectTask(db.Model):
    """プロジェクト用タスクモデル"""
    __tablename__ = 'project_tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)

    # プロジェクト関連
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)

    # 担当者
    assigned_to_id = db.Column(db.Integer, db.ForeignKey('simple_users.id'))
    assigned_by_id = db.Column(db.Integer, db.ForeignKey('simple_users.id'))

    # ステータス管理
    status = db.Column(db.String(20), default='todo')  # todo, in_progress, completed
    priority = db.Column(db.String(10), default='medium')  # low, medium, high

    # 期限管理
    due_date = db.Column(db.Date)

    # 日時管理
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = db.Column(db.DateTime)

    # 関連性定義
    assigned_to = relationship('SimpleUser', foreign_keys=[assigned_to_id], backref='assigned_tasks')
    assigned_by = relationship('SimpleUser', foreign_keys=[assigned_by_id], backref='created_tasks')

    @property
    def is_completed(self):
        return self.status == 'completed'

    @property
    def is_overdue(self):
        if not self.due_date or self.is_completed:
            return False
        return self.due_date < datetime.now().date()

    @property
    def priority_badge_class(self):
        """優先度に応じたBootstrapクラス"""
        priority_classes = {
            'low': 'badge-secondary',
            'medium': 'badge-warning',
            'high': 'badge-danger'
        }
        return priority_classes.get(self.priority, 'badge-secondary')

    @property
    def status_badge_class(self):
        """ステータスに応じたBootstrapクラス"""
        status_classes = {
            'todo': 'badge-secondary',
            'in_progress': 'badge-primary',
            'completed': 'badge-success'
        }
        return status_classes.get(self.status, 'badge-secondary')
```

### 2. データベースマイグレーション

```python
# プロジェクト関連テーブルを既存のDBに追加する処理を app/__init__.py に追加
def create_project_tables():
    """プロジェクト関連テーブルの作成"""
    from app.models.project_models import Project, ProjectMember, ProjectTask

    with app.app_context():
        # テーブルが存在しない場合のみ作成
        db.create_all()
        print("プロジェクト関連テーブルが作成されました")

# アプリケーション初期化時に呼び出し
create_project_tables()
```

### 3. プロジェクト管理のルート

```python
# app/routes/projects.py（新規作成）
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from sqlalchemy import or_

from app import db
from app.models.project_models import Project, ProjectMember, ProjectTask
from app.models.simple_models import SimpleUser

projects_bp = Blueprint('projects', __name__, url_prefix='/projects')

@projects_bp.route('/')
@login_required
def index():
    """プロジェクト一覧"""
    # 自分が関わっているプロジェクト
    owned_projects = Project.query.filter_by(owner_id=current_user.id).all()

    # メンバーとして参加しているプロジェクト
    member_projects = db.session.query(Project).join(ProjectMember).filter(
        ProjectMember.user_id == current_user.id
    ).all()

    # 重複を除去
    all_projects = []
    project_ids = set()

    for project in owned_projects + member_projects:
        if project.id not in project_ids:
            all_projects.append(project)
            project_ids.add(project.id)

    # 最近のタスク
    recent_tasks = ProjectTask.query.filter_by(
        assigned_to_id=current_user.id
    ).order_by(ProjectTask.updated_at.desc()).limit(5).all()

    return render_template('projects/index.html',
                         projects=all_projects,
                         recent_tasks=recent_tasks)

@projects_bp.route('/new', methods=['GET', 'POST'])
@login_required
def new():
    """新しいプロジェクト作成"""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        color = request.form.get('color', '#3498db')

        if not name:
            flash('プロジェクト名は必須です', 'error')
            return render_template('projects/new.html')

        # プロジェクト作成
        project = Project(
            name=name,
            description=description,
            color=color,
            owner_id=current_user.id
        )

        try:
            db.session.add(project)
            db.session.commit()
            flash(f'プロジェクト「{name}」を作成しました！', 'success')
            return redirect(url_for('projects.detail', id=project.id))
        except Exception as e:
            db.session.rollback()
            flash('プロジェクトの作成に失敗しました', 'error')
            return render_template('projects/new.html')

    return render_template('projects/new.html')

@projects_bp.route('/<int:id>')
@login_required
def detail(id):
    """プロジェクト詳細"""
    project = Project.query.get_or_404(id)

    # アクセス権限チェック
    if not project.is_member(current_user):
        flash('このプロジェクトにアクセスする権限がありません', 'error')
        return redirect(url_for('projects.index'))

    # タスクを取得（ステータス別）
    todo_tasks = ProjectTask.query.filter_by(
        project_id=id, status='todo'
    ).order_by(ProjectTask.created_at.desc()).all()

    in_progress_tasks = ProjectTask.query.filter_by(
        project_id=id, status='in_progress'
    ).order_by(ProjectTask.updated_at.desc()).all()

    completed_tasks = ProjectTask.query.filter_by(
        project_id=id, status='completed'
    ).order_by(ProjectTask.completed_at.desc()).limit(10).all()

    return render_template('projects/detail.html',
                         project=project,
                         todo_tasks=todo_tasks,
                         in_progress_tasks=in_progress_tasks,
                         completed_tasks=completed_tasks)

@projects_bp.route('/<int:id>/tasks/new', methods=['GET', 'POST'])
@login_required
def new_task(id):
    """新しいタスク作成"""
    project = Project.query.get_or_404(id)

    # アクセス権限チェック
    if not project.is_member(current_user):
        flash('このプロジェクトにアクセスする権限がありません', 'error')
        return redirect(url_for('projects.index'))

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        priority = request.form.get('priority', 'medium')
        assigned_to_id = request.form.get('assigned_to_id', type=int)
        due_date_str = request.form.get('due_date', '').strip()

        if not title:
            flash('タスクタイトルは必須です', 'error')
            return render_template('projects/new_task.html', project=project)

        # 期限の処理
        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('正しい日付形式で入力してください', 'error')
                return render_template('projects/new_task.html', project=project)

        # 担当者チェック
        assigned_to = None
        if assigned_to_id:
            assigned_to = SimpleUser.query.get(assigned_to_id)
            if assigned_to and not project.is_member(assigned_to):
                flash('選択したユーザーはプロジェクトメンバーではありません', 'error')
                return render_template('projects/new_task.html', project=project)

        # タスク作成
        task = ProjectTask(
            title=title,
            description=description,
            priority=priority,
            project_id=project.id,
            assigned_to_id=assigned_to_id,
            assigned_by_id=current_user.id,
            due_date=due_date
        )

        try:
            db.session.add(task)
            db.session.commit()
            flash(f'タスク「{title}」を作成しました！', 'success')
            return redirect(url_for('projects.detail', id=project.id))
        except Exception as e:
            db.session.rollback()
            flash('タスクの作成に失敗しました', 'error')

    # プロジェクトメンバー一覧（担当者選択用）
    members = [project.owner] + [member.user for member in project.members]

    return render_template('projects/new_task.html',
                         project=project,
                         members=members)

@projects_bp.route('/tasks/<int:task_id>/update_status', methods=['POST'])
@login_required
def update_task_status(task_id):
    """タスクステータス更新（Ajax用）"""
    task = ProjectTask.query.get_or_404(task_id)

    # 権限チェック
    if not task.project.is_member(current_user):
        return jsonify({'success': False, 'message': 'アクセス権限がありません'}), 403

    new_status = request.json.get('status')
    if new_status not in ['todo', 'in_progress', 'completed']:
        return jsonify({'success': False, 'message': '無効なステータスです'}), 400

    # ステータス更新
    task.status = new_status
    if new_status == 'completed':
        task.completed_at = datetime.utcnow()
    else:
        task.completed_at = None

    task.updated_at = datetime.utcnow()

    try:
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'ステータスを更新しました',
            'new_status': new_status,
            'progress': task.project.progress_percentage
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'ステータス更新に失敗しました'}), 500
```

### 4. プロジェクト一覧テンプレート

```html
<!-- app/templates/projects/index.html -->
{% extends "base.html" %} {% block title %}👥 プロジェクト一覧{% endblock %} {%
block extra_css %}
<style>
  .project-card {
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    border: none;
    border-left: 4px solid;
    cursor: pointer;
  }

  .project-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.15);
  }

  .project-stats {
    font-size: 0.9rem;
  }

  .create-project-card {
    border: 2px dashed #dee2e6;
    background: #f8f9fa;
    transition: all 0.2s ease;
  }

  .create-project-card:hover {
    border-color: #007bff;
    background: #e3f2fd;
  }

  .progress-circle {
    width: 60px;
    height: 60px;
  }

  .task-item {
    border-left: 3px solid #007bff;
    background: #f8f9fa;
    transition: background 0.2s ease;
  }

  .task-item:hover {
    background: #e9ecef;
  }
</style>
{% endblock %} {% block content %}
<div class="container-fluid">
  <!-- ヘッダー -->
  <div class="row mb-4">
    <div class="col-md-8">
      <h2>👥 プロジェクト管理</h2>
      <p class="text-muted">チームで協力してプロジェクトを成功させましょう</p>
    </div>
    <div class="col-md-4 text-end">
      <a href="{{ url_for('projects.new') }}" class="btn btn-primary btn-lg">
        ➕ 新しいプロジェクト
      </a>
    </div>
  </div>

  <div class="row">
    <!-- プロジェクト一覧 -->
    <div class="col-md-8">
      <h5 class="mb-3">📋 あなたのプロジェクト</h5>

      <div class="row g-3">
        <!-- 新規作成カード -->
        <div class="col-md-6">
          <a href="{{ url_for('projects.new') }}" class="text-decoration-none">
            <div class="card create-project-card h-100">
              <div
                class="card-body text-center d-flex flex-column justify-content-center"
              >
                <h1 class="text-primary mb-3">➕</h1>
                <h6 class="text-primary">新しいプロジェクトを開始</h6>
                <small class="text-muted">チームでタスクを管理しましょう</small>
              </div>
            </div>
          </a>
        </div>

        <!-- プロジェクトカード -->
        {% for project in projects %}
        <div class="col-md-6">
          <a
            href="{{ url_for('projects.detail', id=project.id) }}"
            class="text-decoration-none"
          >
            <div
              class="card project-card h-100"
              style="border-left-color: {{ project.color }}"
            >
              <div class="card-body">
                <div
                  class="d-flex justify-content-between align-items-start mb-3"
                >
                  <div class="flex-grow-1">
                    <h6 class="card-title mb-1">{{ project.name }}</h6>
                    {% if project.description %}
                    <small class="text-muted"
                      >{{ project.description[:50] }}{% if
                      project.description|length > 50 %}...{% endif %}</small
                    >
                    {% endif %}
                  </div>
                  <div class="progress-circle position-relative">
                    <svg width="60" height="60" class="progress-circle">
                      <circle
                        cx="30"
                        cy="30"
                        r="25"
                        fill="none"
                        stroke="#e9ecef"
                        stroke-width="4"
                      />
                      <circle
                        cx="30"
                        cy="30"
                        r="25"
                        fill="none"
                        stroke="{{ project.color }}"
                        stroke-width="4"
                        stroke-dasharray="{{ 157 * project.progress_percentage / 100 }} 157"
                        stroke-linecap="round"
                        transform="rotate(-90 30 30)"
                      />
                    </svg>
                    <div
                      class="position-absolute top-50 start-50 translate-middle text-center"
                    >
                      <small class="fw-bold"
                        >{{ project.progress_percentage }}%</small
                      >
                    </div>
                  </div>
                </div>

                <div class="project-stats row text-center">
                  <div class="col-4">
                    <small class="text-muted d-block">タスク</small>
                    <strong>{{ project.task_count }}</strong>
                  </div>
                  <div class="col-4">
                    <small class="text-muted d-block">完了</small>
                    <strong class="text-success"
                      >{{ project.completed_task_count }}</strong
                    >
                  </div>
                  <div class="col-4">
                    <small class="text-muted d-block">メンバー</small>
                    <strong class="text-info"
                      >{{ project.member_count + 1 }}</strong
                    >
                  </div>
                </div>

                <div class="mt-3">
                  {% if project.owner_id == current_user.id %}
                  <span class="badge bg-primary">オーナー</span>
                  {% else %}
                  <span class="badge bg-secondary">メンバー</span>
                  {% endif %} {% if project.status == 'active' %}
                  <span class="badge bg-success">進行中</span>
                  {% elif project.status == 'paused' %}
                  <span class="badge bg-warning">一時停止</span>
                  {% elif project.status == 'completed' %}
                  <span class="badge bg-info">完了</span>
                  {% endif %}
                </div>
              </div>
            </div>
          </a>
        </div>
        {% endfor %}
      </div>

      {% if not projects %}
      <div class="text-center mt-5">
        <h3 class="text-muted">🚀 最初のプロジェクトを作成しましょう！</h3>
        <p class="text-muted">
          プロジェクトを作成して、チームでタスクを管理してみましょう。
        </p>
        <a href="{{ url_for('projects.new') }}" class="btn btn-primary btn-lg">
          ➕ プロジェクトを作成
        </a>
      </div>
      {% endif %}
    </div>

    <!-- サイドバー: 最近のタスク -->
    <div class="col-md-4">
      <div class="card">
        <div class="card-header">
          <h6 class="mb-0">⚡ あなたの最近のタスク</h6>
        </div>
        <div class="card-body">
          {% if recent_tasks %} {% for task in recent_tasks %}
          <div class="task-item p-2 mb-2 rounded">
            <div class="d-flex justify-content-between align-items-start">
              <div class="flex-grow-1">
                <small class="text-muted">{{ task.project.name }}</small>
                <div class="fw-bold">
                  {{ task.title[:25] }}{% if task.title|length > 25 %}...{%
                  endif %}
                </div>
                <div class="d-flex align-items-center mt-1">
                  <span class="badge {{ task.status_badge_class }} me-1">
                    {% if task.status == 'todo' %}未着手 {% elif task.status ==
                    'in_progress' %}進行中 {% elif task.status == 'completed'
                    %}完了{% endif %}
                  </span>
                  <span class="badge {{ task.priority_badge_class }}">
                    {% if task.priority == 'low' %}低 {% elif task.priority ==
                    'medium' %}中 {% elif task.priority == 'high' %}高{% endif
                    %}
                  </span>
                </div>
              </div>
              <a
                href="{{ url_for('projects.detail', id=task.project_id) }}"
                class="btn btn-sm btn-outline-primary"
              >
                →
              </a>
            </div>
          </div>
          {% endfor %} {% else %}
          <div class="text-center text-muted">
            <p>割り当てられたタスクがありません</p>
          </div>
          {% endif %}
        </div>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

---

## ポイント解説

### 1. プロジェクト管理の設計原則

**データモデルの関係性**:

- `Project` (プロジェクト) ← 1 対多 → `ProjectTask` (タスク)
- `Project` (プロジェクト) ← 1 対多 → `ProjectMember` (メンバー)
- `SimpleUser` (ユーザー) ← 1 対多 → `ProjectTask` (担当タスク)

**例え話**: 学校のクラス（プロジェクト）に、生徒（メンバー）と宿題（タスク）があるイメージです。

### 2. 権限管理の基本

```python
def is_member(self, user):
    """ユーザーがプロジェクトメンバーかどうか"""
    if self.owner_id == user.id:
        return True
    return any(member.user_id == user.id for member in self.members)
```

プロジェクトオーナー（作成者）と、招待されたメンバーのみがアクセスできる仕組みです。

**例え話**: 家の鍵を持っている人（オーナー）と、招待された友達（メンバー）だけが入れる仕組みです。

### 3. 進捗の可視化

```python
@property
def progress_percentage(self):
    """進捗率（パーセント）"""
    if self.task_count == 0:
        return 0
    return round((self.completed_task_count / self.task_count) * 100, 1)
```

視覚的に分かりやすい円グラフで進捗を表示します。

**例え話**: ゲームの経験値バーのように、どれだけ進んだかが一目で分かります。

---

## 今日の成果

### 動作確認手順

1. **サーバーを起動**

   ```bash
   task run
   ```

2. **プロジェクト一覧の確認**

   - `/projects` にアクセス
   - 「新しいプロジェクト」カードが表示されることを確認

3. **プロジェクト作成の確認**

   - プロジェクト作成フォームで新しいプロジェクトを作成
   - プロジェクト名、説明、色を設定
   - 作成後にプロジェクト詳細画面に遷移することを確認

4. **データベースの確認**
   - 新しいテーブル（projects, project_members, project_tasks）が作成されている
   - 作成したプロジェクトが正しく保存されている

### 期待される結果

- ✅ プロジェクト一覧画面が表示される
- ✅ 新しいプロジェクトが作成できる
- ✅ プロジェクトカードに進捗が表示される
- ✅ レスポンシブデザインが適用される
- ✅ 権限管理が動作する

---

## まとめ

今日から「チーム機能」の基盤となるプロジェクト管理システムを導入しました！

**今日実装した機能**:

- ✅ プロジェクトの作成・管理
- ✅ プロジェクトメンバーシステム
- ✅ タスクとプロジェクトの紐付け
- ✅ 権限管理の基本
- ✅ 進捗の可視化

**明日の予告**: プロジェクト詳細画面とタスク管理機能を実装して、実際にチームでタスクを割り当てられるようにします！カンバン形式のタスクボードで、「To-Do」「進行中」「完了」を視覚的に管理できるようになりますよ。
