# Day 4: プロジェクト管理機能の実装

---

## 今日のゴール

現在のアプリケーションで使用されているプロジェクト管理機能を実装し、プロジェクトの作成・表示・編集・削除ができる状態を作る

---

## なぜこれを学ぶのか？

プロジェクト管理は、タスク管理システムの**「建物の設計図」**です。建物を建てる前に設計図が必要なように、タスクを管理する前にプロジェクトという枠組みが必要です。

プロジェクトがあることで、タスクを整理し、チームでの協力が可能になります。

---

## 実装内容

### 1. Projectモデルの作成

```python
# app/models/project.py
"""Project model"""

from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app import db

if TYPE_CHECKING:
    from app.models.task import Task
    from app.models.user import User

# プロジェクトメンバーの中間テーブル
project_members = db.Table(
    'project_members',
    db.Column('project_id', db.Integer, db.ForeignKey('project.id'), primary_key=True),
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True)
)


class Project(db.Model):
    """プロジェクトモデル"""
    __tablename__ = 'project'

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    title: Mapped[str] = mapped_column(db.String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(db.Text, nullable=True)
    status: Mapped[str] = mapped_column(db.String(20), default='active')
    created_by: Mapped[int] = mapped_column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at: Mapped[datetime] = mapped_column(db.DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # リレーションシップ
    creator = relationship('User', foreign_keys=[created_by], back_populates='created_projects')
    members = relationship(
        'User',
        secondary=project_members,
        lazy='subquery',
        back_populates='member_projects'
    )
    tasks = relationship('Task', back_populates='project', cascade='all, delete-orphan')

    def __repr__(self) -> str:
        return f'Project({self.title})'

    @property
    def task_count(self) -> int:
        """プロジェクトのタスク数"""
        return len(self.tasks)

    @property
    def completed_task_count(self) -> int:
        """完了済みタスク数"""
        return len([task for task in self.tasks if task.status == '完了'])

    @property
    def progress_percentage(self) -> float:
        """進捗率（%）"""
        if self.task_count == 0:
            return 0.0
        return round((self.completed_task_count / self.task_count) * 100, 1)

    @property
    def is_completed(self) -> bool:
        """プロジェクトが完了しているか"""
        return self.status == 'completed'

    def can_be_accessed_by(self, user) -> bool:
        """ユーザーがこのプロジェクトにアクセスできるか"""
        if user.is_admin:
            return True
        if self.created_by == user.id:
            return True
        return user in self.members

    def can_be_managed_by(self, user) -> bool:
        """ユーザーがこのプロジェクトを管理できるか"""
        if user.is_admin:
            return True
        return self.created_by == user.id
```

### 2. プロジェクト用フォームの作成

```python
# app/forms/project.py
"""プロジェクト関連フォーム"""

from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SelectMultipleField, SubmitField
from wtforms.validators import DataRequired, Length
from wtforms.widgets import CheckboxInput, ListWidget

from app.models.user import User


class MultiCheckboxField(SelectMultipleField):
    """複数選択チェックボックスフィールド"""
    widget = ListWidget(prefix_label=False)
    option_widget = CheckboxInput()


class ProjectForm(FlaskForm):
    """プロジェクト作成・編集フォーム"""
    title = StringField(
        'プロジェクト名',
        validators=[
            DataRequired(message='プロジェクト名は必須です'),
            Length(max=100, message='プロジェクト名は100文字以内で入力してください')
        ]
    )
    description = TextAreaField(
        '説明',
        validators=[Length(max=500, message='説明は500文字以内で入力してください')]
    )
    status = SelectField(
        'ステータス',
        choices=[('active', 'アクティブ'), ('completed', '完了')],
        default='active'
    )
    submit = SubmitField('保存')


class ProjectMemberForm(FlaskForm):
    """プロジェクトメンバー管理フォーム"""
    user_id = SelectField(
        'ユーザーを選択',
        coerce=int,
        validators=[DataRequired(message='ユーザーを選択してください')]
    )
    submit = SubmitField('メンバーを追加')

    def __init__(self, *args, **kwargs):
        super(ProjectMemberForm, self).__init__(*args, **kwargs)
        self.user_id.choices = [(0, 'ユーザーを選択')]
```

### 3. プロジェクトルートの実装

```python
# app/routes/project.py
"""プロジェクト管理機能"""

from flask import Blueprint, flash, redirect, render_template, url_for, abort
from flask_login import current_user, login_required

from app import db
from app.forms.project import ProjectForm, ProjectMemberForm
from app.models.project import Project
from app.models.user import User

project_bp = Blueprint('project', __name__, url_prefix='/projects')


@project_bp.route('/')
@login_required
def list_projects():
    """プロジェクト一覧表示"""
    if current_user.is_admin:
        # 管理者は全プロジェクトを表示
        projects = Project.query.order_by(Project.created_at.desc()).all()
    else:
        # 一般ユーザーは自分が作成したか参加しているプロジェクトのみ
        projects = Project.query.filter(
            (Project.created_by == current_user.id) |
            (Project.members.contains(current_user))
        ).order_by(Project.created_at.desc()).all()
    
    return render_template('project/list.html', projects=projects)


@project_bp.route('/<int:project_id>')
@login_required
def detail(project_id):
    """プロジェクト詳細表示"""
    project = Project.query.get_or_404(project_id)
    
    # アクセス権限チェック
    if not project.can_be_accessed_by(current_user):
        abort(403)
    
    return render_template('project/detail.html', project=project)


@project_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """新規プロジェクト作成"""
    form = ProjectForm()
    
    if form.validate_on_submit():
        project = Project(
            title=form.title.data,
            description=form.description.data,
            status=form.status.data,
            created_by=current_user.id
        )
        
        # 作成者を自動的にメンバーに追加
        project.members.append(current_user)
        
        db.session.add(project)
        db.session.commit()
        
        flash(f'プロジェクト「{project.title}」を作成しました。', 'success')
        return redirect(url_for('project.detail', project_id=project.id))
    
    return render_template('project/create.html', form=form)


@project_bp.route('/<int:project_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(project_id):
    """プロジェクトの編集"""
    project = Project.query.get_or_404(project_id)
    
    # 管理権限チェック
    if not project.can_be_managed_by(current_user):
        abort(403)
    
    form = ProjectForm(obj=project)
    
    if form.validate_on_submit():
        project.title = form.title.data
        project.description = form.description.data
        project.status = form.status.data
        
        db.session.commit()
        
        flash(f'プロジェクト「{project.title}」を更新しました。', 'success')
        return redirect(url_for('project.detail', project_id=project.id))
    
    return render_template('project/edit.html', form=form, project=project)


@project_bp.route('/<int:project_id>/delete', methods=['POST'])
@login_required
def delete(project_id):
    """プロジェクトの削除"""
    project = Project.query.get_or_404(project_id)
    
    # 管理権限チェック
    if not project.can_be_managed_by(current_user):
        abort(403)
    
    project_title = project.title
    db.session.delete(project)
    db.session.commit()
    
    flash(f'プロジェクト「{project_title}」を削除しました。', 'info')
    return redirect(url_for('project.list_projects'))


@project_bp.route('/<int:project_id>/members', methods=['GET', 'POST'])
@login_required
def members(project_id):
    """プロジェクトメンバー管理"""
    project = Project.query.get_or_404(project_id)
    
    # 管理権限チェック
    if not project.can_be_managed_by(current_user):
        abort(403)
    
    form = ProjectMemberForm()
    
    # メンバーではないユーザーを選択肢に設定
    current_member_ids = [member.id for member in project.members]
    eligible_users = User.query.filter(
        User.is_active == True,
        User.id.notin_(current_member_ids)
    ).all()
    
    form.user_id.choices = [(0, 'ユーザーを選択')] + [
        (user.id, f'{user.name} ({user.email})') for user in eligible_users
    ]
    
    if form.validate_on_submit() and form.user_id.data != 0:
        user = User.query.get(form.user_id.data)
        if user and user not in project.members:
            project.members.append(user)
            db.session.commit()
            flash(f'{user.name}をプロジェクトメンバーに追加しました。', 'success')
            return redirect(url_for('project.members', project_id=project.id))
    
    return render_template('project/members.html', project=project, form=form)


@project_bp.route('/<int:project_id>/remove_member/<int:user_id>', methods=['POST'])
@login_required
def remove_member(project_id, user_id):
    """プロジェクトメンバーの削除"""
    project = Project.query.get_or_404(project_id)
    user = User.query.get_or_404(user_id)
    
    # 管理権限チェック
    if not project.can_be_managed_by(current_user):
        abort(403)
    
    # 作成者は削除できない
    if user.id == project.created_by:
        flash('プロジェクト作成者をメンバーから削除することはできません。', 'error')
    elif user in project.members:
        project.members.remove(user)
        db.session.commit()
        flash(f'{user.name}をプロジェクトメンバーから削除しました。', 'info')
    
    return redirect(url_for('project.members', project_id=project.id))
```

### 4. メインダッシュボードの更新

```python
# app/routes/main.py の更新
from app.models.project import Project

@main_bp.route('/')
@main_bp.route('/home')
@main_bp.route('/dashboard')
@login_required
def home():
    """ダッシュボード（ホーム画面）"""
    # ユーザーのプロジェクト数を取得
    if current_user.is_admin:
        user_projects = Project.query.all()
    else:
        user_projects = Project.query.filter(
            (Project.created_by == current_user.id) |
            (Project.members.contains(current_user))
        ).all()
    
    dashboard_data = {
        'user': current_user,
        'total_projects': len(user_projects),
        'total_tasks': 0,  # 明日実装
        'completed_tasks': 0,  # 明日実装
        'user_projects': user_projects[:5],  # 最新5プロジェクトのみ表示
    }
    
    return render_template('main/dashboard.html', **dashboard_data)
```

### 5. models パッケージの更新

```python
# app/models/__init__.py
"""Models package initialization"""

from app.models.user import User
from app.models.project import Project

__all__ = ['User', 'Project']
```

### 6. forms パッケージの更新

```python
# app/forms/__init__.py
"""Forms package initialization"""

from app.forms.user import LoginForm, RegistrationForm, ChangePasswordForm
from app.forms.project import ProjectForm, ProjectMemberForm

__all__ = ['LoginForm', 'RegistrationForm', 'ChangePasswordForm', 'ProjectForm', 'ProjectMemberForm']
```

### 7. テンプレートファイルの作成

```html
<!-- app/templates/project/list.html -->
{% extends "base.html" %}

{% block title %}プロジェクト一覧 - Redmine Clone{% endblock %}

{% block content %}
<div class="d-flex justify-content-between align-items-center mb-4">
    <h1><i class="bi bi-folder-fill"></i> プロジェクト一覧</h1>
    <a href="{{ url_for('project.create') }}" class="btn btn-primary">
        <i class="bi bi-plus-circle"></i> 新規プロジェクト
    </a>
</div>

{% if projects %}
<div class="row">
    {% for project in projects %}
    <div class="col-md-6 col-lg-4 mb-4">
        <div class="card h-100">
            <div class="card-body">
                <h5 class="card-title">
                    <a href="{{ url_for('project.detail', project_id=project.id) }}" class="text-decoration-none">
                        {{ project.title }}
                    </a>
                </h5>
                
                {% if project.description %}
                <p class="card-text text-muted">
                    {{ project.description[:100] }}{% if project.description|length > 100 %}...{% endif %}
                </p>
                {% endif %}
                
                <div class="mb-2">
                    {% if project.status == 'active' %}
                        <span class="badge bg-success">アクティブ</span>
                    {% else %}
                        <span class="badge bg-secondary">完了</span>
                    {% endif %}
                </div>
                
                <div class="progress mb-2">
                    <div class="progress-bar" role="progressbar" 
                         style="width: {{ project.progress_percentage }}%"
                         aria-valuenow="{{ project.progress_percentage }}" 
                         aria-valuemin="0" aria-valuemax="100">
                        {{ project.progress_percentage }}%
                    </div>
                </div>
                
                <small class="text-muted">
                    <i class="bi bi-list-task"></i> {{ project.task_count }}タスク
                    <i class="bi bi-people ms-2"></i> {{ project.members|length }}メンバー
                </small>
            </div>
            
            <div class="card-footer bg-transparent">
                <small class="text-muted">
                    作成者: {{ project.creator.name }} | 
                    {{ project.created_at.strftime('%Y/%m/%d') }}
                </small>
            </div>
        </div>
    </div>
    {% endfor %}
</div>
{% else %}
<div class="text-center py-5">
    <i class="bi bi-folder text-muted" style="font-size: 4rem;"></i>
    <h3 class="text-muted mt-3">プロジェクトがありません</h3>
    <p class="text-muted">最初のプロジェクトを作成してみましょう！</p>
    <a href="{{ url_for('project.create') }}" class="btn btn-primary">
        <i class="bi bi-plus-circle"></i> 新規プロジェクト作成
    </a>
</div>
{% endif %}
{% endblock %}
```

### 8. ナビゲーションの更新

```html
<!-- app/templates/base.html のナビゲーション部分を更新 -->
{% if current_user.is_authenticated %}
<div class="navbar-nav me-auto">
    <a class="nav-link" href="{{ url_for('main.home') }}">
        <i class="bi bi-house"></i> ダッシュボード
    </a>
    <a class="nav-link" href="{{ url_for('project.list_projects') }}">
        <i class="bi bi-folder"></i> プロジェクト
    </a>
</div>
{% endif %}
```

---

## ポイント解説

### 1. 多対多の関係（Many-to-Many）

プロジェクトとユーザーの関係は多対多です：
- 1つのプロジェクトに複数のユーザーが参加可能
- 1人のユーザーが複数のプロジェクトに参加可能

```python
# 中間テーブルで関係を管理
project_members = db.Table(
    'project_members',
    db.Column('project_id', db.Integer, db.ForeignKey('project.id'), primary_key=True),
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True)
)
```

### 2. アクセス権限制御

```python
def can_be_accessed_by(self, user) -> bool:
    """ユーザーがこのプロジェクトにアクセスできるか"""
    if user.is_admin:
        return True
    if self.created_by == user.id:
        return True
    return user in self.members
```

### 3. プロパティを使った動的な値計算

```python
@property
def progress_percentage(self) -> float:
    """進捗率（%）"""
    if self.task_count == 0:
        return 0.0
    return round((self.completed_task_count / self.task_count) * 100, 1)
```

---

## 今日の成果

以下の手順で動作確認をしてください：

```bash
# 1. マイグレーションの作成・適用
poetry run flask db migrate -m "Add Project model"
poetry run flask db upgrade

# 2. サーバーの起動
task run

# 3. ブラウザでの確認
# - プロジェクト一覧: http://localhost:5000/projects/
# - 新規プロジェクト作成
# - プロジェクト詳細表示
# - メンバー管理機能
```

**動作確認項目:**
- プロジェクトの作成・編集・削除
- プロジェクト一覧・詳細表示
- メンバー管理（追加・削除）
- アクセス権限制御

---

## まとめ

- 多対多の関係を持つProjectモデルを実装
- アクセス権限制御による安全なプロジェクト管理
- Bootstrap 5による現代的なUI/UX
- プロジェクトの作成・編集・削除・メンバー管理が完成

---

**明日は**: タスク管理機能の基盤となるTaskモデルを作成し、プロジェクト内でのタスク管理機能を実装します！
