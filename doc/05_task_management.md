# Day 5: タスク管理機能の基盤実装

---

## 今日のゴール

現在のアプリケーションで使用されているタスク管理機能の基盤となるTaskモデルを作成し、基本的なタスクの作成・表示・編集・削除機能を実装する

---

## なぜこれを学ぶのか？

タスク管理は、プロジェクト管理システムの**「心臓部」**です。プロジェクトという「建物」があっても、実際の作業を管理するタスクがなければ何も進みません。

タスクは、**料理のレシピの手順**のようなものです。大きな料理（プロジェクト）を作るために、小さな手順（タスク）に分解して、一つずつ確実に進めていきます。

---

## 実装内容

### 1. TaskモデルとEnumクラスの作成

```python
# app/models/task.py
"""Task model"""

from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app import db

if TYPE_CHECKING:
    from app.models.project import Project
    from app.models.user import User


class TaskStatus(Enum):
    """タスクステータス"""
    NEW = "新規"
    IN_PROGRESS = "進行中"
    COMPLETED = "完了"
    CANCELLED = "キャンセル"

    @property
    def label(self) -> str:
        return self.value

    @property
    def badge_color(self) -> str:
        """Bootstrap用のバッジカラー"""
        color_map = {
            TaskStatus.NEW: "secondary",
            TaskStatus.IN_PROGRESS: "primary", 
            TaskStatus.COMPLETED: "success",
            TaskStatus.CANCELLED: "danger"
        }
        return color_map.get(self, "secondary")


class TaskPriority(Enum):
    """タスク優先度"""
    LOW = "低"
    NORMAL = "普通"
    HIGH = "高"
    URGENT = "緊急"

    @property
    def label(self) -> str:
        return self.value

    @property
    def badge_color(self) -> str:
        """Bootstrap用のバッジカラー"""
        color_map = {
            TaskPriority.LOW: "secondary",
            TaskPriority.NORMAL: "info",
            TaskPriority.HIGH: "warning", 
            TaskPriority.URGENT: "danger"
        }
        return color_map.get(self, "info")


class Task(db.Model):
    """タスクモデル"""
    __tablename__ = 'task'

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    title: Mapped[str] = mapped_column(db.String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(db.Text, nullable=True)
    status: Mapped[str] = mapped_column(db.String(20), default=TaskStatus.NEW.value)
    priority: Mapped[str] = mapped_column(db.String(20), default=TaskPriority.NORMAL.value)
    
    # 関連付け
    project_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey('project.id'), nullable=True
    )
    assignee_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey('user.id'), nullable=True
    )
    created_by: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey('user.id'), nullable=False
    )
    
    # 日時
    due_at: Mapped[Optional[datetime]] = mapped_column(db.DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(db.DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # リレーションシップ
    project = relationship('Project', back_populates='tasks')
    assignee = relationship('User', foreign_keys=[assignee_id], back_populates='assigned_tasks')
    creator = relationship('User', foreign_keys=[created_by], back_populates='created_tasks')
    
    def __repr__(self) -> str:
        return f'Task({self.title})'

    @property
    def status_enum(self) -> TaskStatus:
        """ステータスをEnum型で取得"""
        for status in TaskStatus:
            if status.value == self.status:
                return status
        return TaskStatus.NEW

    @property
    def priority_enum(self) -> TaskPriority:
        """優先度をEnum型で取得"""
        for priority in TaskPriority:
            if priority.value == self.priority:
                return priority
        return TaskPriority.NORMAL

    @property
    def is_completed(self) -> bool:
        """タスクが完了しているか"""
        return self.status == TaskStatus.COMPLETED.value

    @property
    def is_overdue(self) -> bool:
        """期限切れかどうか"""
        if not self.due_at:
            return False
        return not self.is_completed and self.due_at < datetime.utcnow()

    @property
    def days_until_due(self) -> Optional[int]:
        """期限までの日数"""
        if not self.due_at:
            return None
        delta = self.due_at - datetime.utcnow()
        return delta.days

    def can_be_accessed_by(self, user) -> bool:
        """ユーザーがこのタスクにアクセスできるか"""
        if user.is_admin:
            return True
        if self.created_by == user.id:
            return True
        if self.assignee_id == user.id:
            return True
        if self.project and self.project.can_be_accessed_by(user):
            return True
        return False

    def can_be_edited_by(self, user) -> bool:
        """ユーザーがこのタスクを編集できるか"""
        if user.is_admin:
            return True
        if self.created_by == user.id:
            return True
        if self.assignee_id == user.id:
            return True
        if self.project and self.project.can_be_managed_by(user):
            return True
        return False
```

### 2. タスク用フォームの作成

```python
# app/forms/task.py
"""タスク関連フォーム"""

from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, DateField, SubmitField
from wtforms.validators import DataRequired, Length, Optional

from app.models.task import TaskStatus, TaskPriority


class TaskForm(FlaskForm):
    """タスク作成・編集フォーム"""
    title = StringField(
        'タスク名',
        validators=[
            DataRequired(message='タスク名は必須です'),
            Length(max=200, message='タスク名は200文字以内で入力してください')
        ]
    )
    description = TextAreaField(
        '説明',
        validators=[Length(max=1000, message='説明は1000文字以内で入力してください')]
    )
    project_id = SelectField(
        'プロジェクト',
        coerce=int,
        validators=[Optional()]
    )
    assignee_id = SelectField(
        '担当者',
        coerce=int,
        validators=[Optional()]
    )
    status = SelectField(
        'ステータス',
        choices=[(status.value, status.label) for status in TaskStatus],
        default=TaskStatus.NEW.value
    )
    priority = SelectField(
        '優先度',
        choices=[(priority.value, priority.label) for priority in TaskPriority],
        default=TaskPriority.NORMAL.value
    )
    due_date = DateField(
        '期限日',
        validators=[Optional()]
    )
    submit = SubmitField('保存')

    def __init__(self, *args, **kwargs):
        super(TaskForm, self).__init__(*args, **kwargs)
        # プロジェクトと担当者の選択肢は動的に設定
        self.project_id.choices = [(0, 'プロジェクトを選択')]
        self.assignee_id.choices = [(0, '担当者を選択')]


class TaskFilterForm(FlaskForm):
    """タスクフィルタフォーム"""
    keyword = StringField('キーワード')
    project_id = SelectField('プロジェクト', coerce=int)
    assignee_id = SelectField('担当者', coerce=int)
    status = SelectField('ステータス')
    priority = SelectField('優先度')

    def __init__(self, *args, **kwargs):
        super(TaskFilterForm, self).__init__(*args, **kwargs)
        # 選択肢は動的に設定
        self.project_id.choices = [(0, 'すべてのプロジェクト')]
        self.assignee_id.choices = [(0, 'すべての担当者')]
        self.status.choices = [('', 'すべてのステータス')] + [(s.value, s.label) for s in TaskStatus]
        self.priority.choices = [('', 'すべての優先度')] + [(p.value, p.label) for p in TaskPriority]
```

### 3. タスクルートの実装

```python
# app/routes/task.py
"""タスク管理機能"""

from datetime import datetime
from flask import Blueprint, flash, redirect, render_template, request, url_for, abort
from flask_login import current_user, login_required

from app import db
from app.forms.task import TaskForm, TaskFilterForm
from app.models.project import Project
from app.models.task import Task, TaskStatus, TaskPriority
from app.models.user import User

task_bp = Blueprint('task', __name__, url_prefix='/tasks')


@task_bp.route('/')
@login_required
def list_tasks():
    """タスク一覧表示"""
    # フィルタフォームの設定
    filter_form = TaskFilterForm()
    
    # ユーザーがアクセス可能なプロジェクトを取得
    if current_user.is_admin:
        user_projects = Project.query.all()
    else:
        user_projects = Project.query.filter(
            (Project.created_by == current_user.id) |
            (Project.members.contains(current_user))
        ).all()
    
    filter_form.project_id.choices = [(0, 'すべてのプロジェクト')] + [
        (p.id, p.title) for p in user_projects
    ]
    
    # アクティブユーザーを取得
    users = User.query.filter_by(is_active=True).all()
    filter_form.assignee_id.choices = [(0, 'すべての担当者')] + [
        (u.id, u.name) for u in users
    ]
    
    # タスクのクエリ構築
    query = Task.query
    
    # アクセス権限でフィルタ
    if not current_user.is_admin:
        accessible_project_ids = [p.id for p in user_projects]
        query = query.filter(
            (Task.created_by == current_user.id) |
            (Task.assignee_id == current_user.id) |
            (Task.project_id.in_(accessible_project_ids))
        )
    
    # フィルタ適用
    keyword = request.args.get('keyword', '').strip()
    project_id = request.args.get('project_id', type=int)
    assignee_id = request.args.get('assignee_id', type=int)
    status = request.args.get('status', '').strip()
    priority = request.args.get('priority', '').strip()
    
    if keyword:
        query = query.filter(
            (Task.title.contains(keyword)) |
            (Task.description.contains(keyword))
        )
    
    if project_id and project_id != 0:
        query = query.filter(Task.project_id == project_id)
    
    if assignee_id and assignee_id != 0:
        query = query.filter(Task.assignee_id == assignee_id)
    
    if status:
        query = query.filter(Task.status == status)
    
    if priority:
        query = query.filter(Task.priority == priority)
    
    # ソート
    tasks = query.order_by(Task.created_at.desc()).all()
    
    return render_template(
        'task/list.html',
        tasks=tasks,
        filter_form=filter_form,
        filters={
            'keyword': keyword,
            'project_id': project_id or 0,
            'assignee_id': assignee_id or 0,
            'status': status,
            'priority': priority
        }
    )


@task_bp.route('/<int:task_id>')
@login_required
def detail(task_id):
    """タスク詳細表示"""
    task = Task.query.get_or_404(task_id)
    
    # アクセス権限チェック
    if not task.can_be_accessed_by(current_user):
        abort(403)
    
    return render_template('task/detail.html', task=task)


@task_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """新規タスク作成"""
    form = TaskForm()
    
    # プロジェクト選択肢を設定
    if current_user.is_admin:
        projects = Project.query.filter_by(status='active').all()
    else:
        projects = Project.query.filter(
            (Project.created_by == current_user.id) |
            (Project.members.contains(current_user)),
            Project.status == 'active'
        ).all()
    
    form.project_id.choices = [(0, 'プロジェクトを選択')] + [
        (p.id, p.title) for p in projects
    ]
    
    # 担当者選択肢を設定
    users = User.query.filter_by(is_active=True).all()
    form.assignee_id.choices = [(0, '担当者を選択')] + [
        (u.id, u.name) for u in users
    ]
    
    if form.validate_on_submit():
        task = Task(
            title=form.title.data,
            description=form.description.data,
            status=form.status.data,
            priority=form.priority.data,
            created_by=current_user.id
        )
        
        # プロジェクトの設定
        if form.project_id.data and form.project_id.data != 0:
            project = Project.query.get(form.project_id.data)
            if project and project.can_be_accessed_by(current_user):
                task.project_id = form.project_id.data
        
        # 担当者の設定
        if form.assignee_id.data and form.assignee_id.data != 0:
            assignee = User.query.get(form.assignee_id.data)
            if assignee and assignee.is_active:
                task.assignee_id = form.assignee_id.data
        
        # 期限日の設定
        if form.due_date.data:
            task.due_at = datetime.combine(form.due_date.data, datetime.min.time())
        
        db.session.add(task)
        db.session.commit()
        
        flash(f'タスク「{task.title}」を作成しました。', 'success')
        return redirect(url_for('task.detail', task_id=task.id))
    
    return render_template('task/create.html', form=form)


@task_bp.route('/<int:task_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(task_id):
    """タスクの編集"""
    task = Task.query.get_or_404(task_id)
    
    # 編集権限チェック
    if not task.can_be_edited_by(current_user):
        abort(403)
    
    form = TaskForm(obj=task)
    
    # 期限日の設定
    if task.due_at:
        form.due_date.data = task.due_at.date()
    
    # プロジェクト選択肢を設定
    if current_user.is_admin:
        projects = Project.query.filter_by(status='active').all()
    else:
        projects = Project.query.filter(
            (Project.created_by == current_user.id) |
            (Project.members.contains(current_user)),
            Project.status == 'active'
        ).all()
    
    form.project_id.choices = [(0, 'プロジェクトを選択')] + [
        (p.id, p.title) for p in projects
    ]
    
    # 担当者選択肢を設定
    users = User.query.filter_by(is_active=True).all()
    form.assignee_id.choices = [(0, '担当者を選択')] + [
        (u.id, u.name) for u in users
    ]
    
    if form.validate_on_submit():
        task.title = form.title.data
        task.description = form.description.data
        task.status = form.status.data
        task.priority = form.priority.data
        
        # プロジェクトの更新
        if form.project_id.data and form.project_id.data != 0:
            project = Project.query.get(form.project_id.data)
            if project and project.can_be_accessed_by(current_user):
                task.project_id = form.project_id.data
        else:
            task.project_id = None
        
        # 担当者の更新
        if form.assignee_id.data and form.assignee_id.data != 0:
            assignee = User.query.get(form.assignee_id.data)
            if assignee and assignee.is_active:
                task.assignee_id = form.assignee_id.data
        else:
            task.assignee_id = None
        
        # 期限日の更新
        if form.due_date.data:
            task.due_at = datetime.combine(form.due_date.data, datetime.min.time())
        else:
            task.due_at = None
        
        db.session.commit()
        
        flash(f'タスク「{task.title}」を更新しました。', 'success')
        return redirect(url_for('task.detail', task_id=task.id))
    
    return render_template('task/edit.html', form=form, task=task)


@task_bp.route('/<int:task_id>/delete', methods=['POST'])
@login_required
def delete(task_id):
    """タスクの削除"""
    task = Task.query.get_or_404(task_id)
    
    # 削除権限チェック（作成者または管理者のみ）
    if not (current_user.is_admin or task.created_by == current_user.id):
        abort(403)
    
    task_title = task.title
    db.session.delete(task)
    db.session.commit()
    
    flash(f'タスク「{task_title}」を削除しました。', 'info')
    return redirect(url_for('task.list_tasks'))


@task_bp.route('/my_tasks')
@login_required
def my_tasks():
    """自分のタスク一覧"""
    tasks = Task.query.filter(
        (Task.assignee_id == current_user.id) |
        (Task.created_by == current_user.id)
    ).order_by(Task.created_at.desc()).all()
    
    return render_template('task/my_tasks.html', tasks=tasks)
```

### 4. Userモデルのリレーションシップ更新

```python
# app/models/user.py のリレーションシップ部分に追加
class User(UserMixin, db.Model):
    # ... 既存のフィールド ...
    
    # リレーションシップの追加
    assigned_tasks = relationship(
        'Task', 
        foreign_keys='Task.assignee_id', 
        back_populates='assignee'
    )
    created_tasks = relationship(
        'Task', 
        foreign_keys='Task.created_by', 
        back_populates='creator'
    )
```

### 5. メインダッシュボードの更新

```python
# app/routes/main.py の更新
from app.models.task import Task

@main_bp.route('/')
@main_bp.route('/home')
@main_bp.route('/dashboard')
@login_required
def home():
    """ダッシュボード（ホーム画面）"""
    # ユーザーのプロジェクト数を取得
    if current_user.is_admin:
        user_projects = Project.query.all()
        user_tasks = Task.query.all()
    else:
        user_projects = Project.query.filter(
            (Project.created_by == current_user.id) |
            (Project.members.contains(current_user))
        ).all()
        
        accessible_project_ids = [p.id for p in user_projects]
        user_tasks = Task.query.filter(
            (Task.created_by == current_user.id) |
            (Task.assignee_id == current_user.id) |
            (Task.project_id.in_(accessible_project_ids))
        ).all()
    
    # 完了タスク数を計算
    completed_tasks = [task for task in user_tasks if task.is_completed]
    
    # 自分に割り当てられたタスク
    my_tasks = Task.query.filter_by(assignee_id=current_user.id).limit(5).all()
    
    dashboard_data = {
        'user': current_user,
        'total_projects': len(user_projects),
        'total_tasks': len(user_tasks),
        'completed_tasks': len(completed_tasks),
        'my_tasks': my_tasks,
        'user_projects': user_projects[:5],  # 最新5プロジェクトのみ表示
    }
    
    return render_template('main/dashboard.html', **dashboard_data)
```

---

## ポイント解説

### 1. Enumクラスの活用

```python
class TaskStatus(Enum):
    NEW = "新規"
    IN_PROGRESS = "進行中"
    COMPLETED = "完了"
    CANCELLED = "キャンセル"
```

Enumを使うことで：
- 定数の管理が容易
- 型安全性の向上
- IDEでの補完機能

### 2. プロパティによる動的計算

```python
@property
def is_overdue(self) -> bool:
    """期限切れかどうか"""
    if not self.due_at:
        return False
    return not self.is_completed and self.due_at < datetime.utcnow()
```

### 3. 複雑なアクセス権限制御

```python
def can_be_accessed_by(self, user) -> bool:
    """ユーザーがこのタスクにアクセスできるか"""
    if user.is_admin:
        return True
    if self.created_by == user.id:
        return True
    if self.assignee_id == user.id:
        return True
    if self.project and self.project.can_be_accessed_by(user):
        return True
    return False
```

---

## 今日の成果

以下の手順で動作確認をしてください：

```bash
# 1. マイグレーションの作成・適用
poetry run flask db migrate -m "Add Task model"
poetry run flask db upgrade

# 2. サーバーの起動
task run

# 3. ブラウザでの確認
# - タスク一覧: http://localhost:5000/tasks/
# - 新規タスク作成
# - タスク詳細表示
# - 自分のタスク: http://localhost:5000/tasks/my_tasks
```

**動作確認項目:**
- タスクの作成・編集・削除
- タスク一覧・詳細表示
- フィルタリング機能
- ステータス・優先度管理

---

## まとめ

- Enumを活用したTaskモデルを実装
- 複雑なアクセス権限制御による安全なタスク管理
- フィルタリング機能による効率的なタスク検索
- プロジェクトとタスクの関連付けが完成

---

**明日は**: タスクの詳細表示画面を改善し、タスクコメント機能とUI/UXの向上を実装します！

## 実装内容

### 1. タスクステータスの列挙型設計

タスクの状態を安全に管理するための Enum 型を実装します。

```python
# app/models/task.py
class TaskStatus(str, Enum):
    """Task status enum class"""

    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"

    @property
    def label(self) -> str:
        return {
            self.TODO: "未対応",
            self.IN_PROGRESS: "進行中",
            self.DONE: "完了",
        }[self]

    @property
    def badge_color(self) -> str:
        return {
            self.TODO: "secondary",
            self.IN_PROGRESS: "primary",
            self.DONE: "success",
        }[self]
```

**設計のポイント:**

- `str`を継承することでデータベースに文字列として保存
- `label`プロパティで日本語表示名を提供
- `badge_color`プロパティで UI 表示色を管理

### 2. タスク優先度の設計

タスクの重要度を管理するための Enum 型を実装します。

```python
# app/models/task.py
class TaskPriority(int, Enum):
    """タスク優先度の列挙型クラス"""

    LOW = 1
    MEDIUM = 2
    HIGH = 3

    @property
    def label(self) -> str:
        return {
            self.LOW: "低",
            self.MEDIUM: "中",
            self.HIGH: "高",
        }[self]

    @property
    def badge_color(self) -> str:
        return {
            self.LOW: "info",
            self.MEDIUM: "warning",
            self.HIGH: "danger",
        }[self]
```

**優先度設計の理由:**

- 数値として保存することで並び替えが容易
- 3 段階に限定することで選択の迷いを排除
- 色分けによる視覚的な判別を可能にする

### 3. タスクモデルの実装

タスクの全ての情報を管理するモデルを作成します。

```python
# app/models/task.py
class Task(db.Model):
    __tablename__ = "task"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    title: Mapped[str] = mapped_column(db.String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(db.Text)
    status: Mapped[TaskStatus] = mapped_column(
        SQLAlchemyEnum(TaskStatus), nullable=False, default=TaskStatus.TODO
    )
    priority: Mapped[int] = mapped_column(db.Integer, default=0)
    estimated_hours: Mapped[Optional[float]] = mapped_column(db.Float)
    user_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="SET NULL")
    )
    assignee_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="SET NULL")
    )
    project_id: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("project.id", ondelete="CASCADE"), nullable=False
    )
    created_by: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False
    )
    start_at: Mapped[Optional[datetime]] = mapped_column(db.DateTime, nullable=True)
    time_spent: Mapped[float] = mapped_column(db.Float, default=0)
```

**重要なリレーション:**

- `user_id`: タスクの作成者
- `assignee_id`: タスクの担当者（作成者と担当者は異なる場合がある）
- `project_id`: 所属するプロジェクト（必須）
- `created_by`: 作成者（削除時の整合性を保つため）

### 4. バリデーション機能の実装

データの整合性を保つための検証ロジックを実装します。

```python
# app/models/task.py
@validates("title")
def validate_title(self, key: str, value: str) -> str:
    """タイトルの妥当性を検証する"""
    if not value or len(value.strip()) == 0:
        raise ValidationError("タイトルは必須です")
    if len(value) > 100:
        raise ValidationError("タイトルは100文字以内で入力してください")
    return value.strip()

@validates("estimated_hours")
def validate_estimated_hours(self, key: str, value: Optional[float]) -> Optional[float]:
    """見積もり時間を検証する"""
    if value is not None and value < 0:
        raise ValidationError("見積もり時間は0以上の値を入力してください")
    if value is not None and value > 1000:
        raise ValidationError("見積もり時間は1000時間以内で入力してください")
    return value
```

**バリデーションの重要性:**

- データベースレベルでの整合性チェック
- ユーザー入力ミスの防止
- アプリケーションの信頼性向上

### 5. タスクフォームの実装

タスクの作成・編集に使用するフォームを実装します。

```python
# app/forms/task.py
class TaskForm(FlaskForm):
    title = StringField(
        "タイトル",
        validators=[
            DataRequired(message="タイトルは必須です"),
            Length(max=100, message="タイトルは100文字以内で入力してください"),
        ],
    )
    description = TextAreaField(
        "説明",
        validators=[Length(max=1000, message="説明は1000文字以内で入力してください")],
    )
    project_id = SelectField(
        "プロジェクト",
        coerce=int,
        validators=[DataRequired(message="プロジェクトを選択してください")]
    )
    assignee_id = SelectField(
        "担当者",
        coerce=int,
        validators=[Optional()]
    )
    priority = SelectField(
        "優先度",
        choices=[
            (TaskPriority.LOW.value, TaskPriority.LOW.label),
            (TaskPriority.MEDIUM.value, TaskPriority.MEDIUM.label),
            (TaskPriority.HIGH.value, TaskPriority.HIGH.label),
        ],
        coerce=int,
        default=TaskPriority.MEDIUM.value,
    )
    estimated_hours = FloatField(
        "見積もり時間",
        validators=[Optional(), NumberRange(min=0, max=1000)],
    )
    submit = SubmitField("保存")
```

**フォーム設計のポイント:**

- `coerce=int`でデータ型を明示
- `Optional()`で必須でないフィールドを指定
- `NumberRange`で数値の範囲を制限
- Enum の値を choices で使用

### 6. タスクルートの実装

タスクの CRUD 操作を処理するルートを実装します。

```python
# app/routes/task.py
@task_bp.route("/")
def index():
    # フィルタリングパラメータの取得
    status_filter = request.args.get("status", "")
    project_filter = request.args.get("project", "", type=int)

    # ベースクエリの作成
    query = Task.query

    # フィルタリングの適用
    if status_filter and status_filter != "all":
        query = query.filter(Task.status == status_filter)

    if project_filter:
        query = query.filter(Task.project_id == project_filter)

    # 結果の取得
    tasks = query.order_by(Task.created_at.desc()).all()

    # フォームとプロジェクト一覧の準備
    form = TaskForm()
    form.project_id.choices = [
        (p.id, p.title) for p in Project.query.filter_by(status="active").all()
    ]
    form.assignee_id.choices = [
        (u.id, u.display_name) for u in User.query.filter_by(is_active=True).all()
    ]

    projects = Project.query.filter_by(status="active").all()

    return render_template("task/index.html",
                         tasks=tasks,
                         form=form,
                         projects=projects,
                         status_filter=status_filter,
                         project_filter=project_filter)
```

**高度な機能:**

- **動的フィルタリング**: URL パラメータによるタスク絞り込み
- **動的フォーム**: アクティブなプロジェクトのみ選択肢に表示
- **複数条件検索**: ステータスとプロジェクトの組み合わせ検索

### 7. タスク詳細画面の実装

個別のタスク詳細と編集機能を実装します。

```python
# app/routes/task.py
@task_bp.route("/<int:task_id>")
def detail(task_id: int):
    task = Task.query.get_or_404(task_id)

    # タスクに関連するタイムログの取得
    time_logs = TimeLog.query.filter_by(task_id=task.id).order_by(TimeLog.created_at.desc()).all()

    # 合計作業時間の計算
    total_time = sum(log.duration for log in time_logs)

    return render_template("task/detail.html",
                         task=task,
                         time_logs=time_logs,
                         total_time=total_time)
```

## ポイント解説

### 1. Enum の活用メリット

Enum を使用することで以下のメリットが得られます：

```python
# 悪い例：文字列の直接使用
if task.status == "in_progress":  # タイプミスの可能性
    # 処理

# 良い例：Enumの使用
if task.status == TaskStatus.IN_PROGRESS:  # IDEの支援でタイプミス防止
    # 処理
```

これを料理に例えると、**「レシピ」（Enum）があることで、毎回同じ味（一貫性）を保つことができる**のと同じです。

### 2. リレーション設計の重要性

タスクは複数のエンティティと関連を持ちます：

```
Task ──┬── User (作成者)
       ├── User (担当者)
       ├── Project (所属プロジェクト)
       └── TimeLog (作業時間記録)
```

この設計により、「誰が」「何を」「どのプロジェクトで」「どのくらいの時間で」作業したかを完全に追跡できます。

### 3. フィルタリング機能の実装

URL パラメータを使用したフィルタリングにより、ユーザーは必要な情報を素早く見つけることができます：

```
/tasks?status=todo&project=1  # プロジェクト1の未完了タスク
/tasks?status=in_progress     # 進行中のタスク全て
```

## 今日の成果

完成した機能の動作確認を行います：

1. **タスク一覧の表示**

   - http://127.0.0.1:5000/tasks にアクセス
   - タスクが優先度別に色分けされて表示される
   - ステータスフィルタが機能する

2. **タスクの作成**

   - 新規タスクフォームで入力
   - プロジェクトと担当者の選択
   - 優先度と見積もり時間の設定

3. **タスクの詳細表示**
   - 個別タスクの詳細情報
   - 作業時間の履歴表示
   - 関連プロジェクトの情報

## まとめ

- タスク管理の完全な CRUD 機能を実装しました
- Enum を使用した安全なステータス管理を学びました
- 複雑なリレーションの設計と実装を体験しました
- フィルタリング機能によるユーザビリティの向上を実現しました
- バリデーション機能によるデータ整合性の確保を学びました

## 更新履歴

- Day 5: 初版作成
