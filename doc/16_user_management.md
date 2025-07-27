# Day 16: 👥 ユーザー管理

---

marp: true
theme: default
class:

- lead
- invert

style: |
.concept-box {
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
color: white;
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

## 今日のゴール

**チームメンバーの管理機能を実装し、ユーザーの追加・編集・一覧表示ができるようにする**

---

## なぜこれを学ぶのか？

<div class="concept-box">

**👥 チーム管理の重要性**

実用的なプロジェクト管理には**メンバー管理**が必須！

- 新しいメンバーの招待・追加
- メンバー情報の編集・更新
- プロジェクトへのメンバー割り当て
- チーム全体の見える化

</div>

---

## 実装内容

### ステップ 1: ユーザーモデルの拡張

プロフィール情報やロール管理を追加します。

```python
# app/models/user.py の拡張
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from enum import Enum

class UserRole(Enum):
    ADMIN = "管理者"
    MANAGER = "マネージャー"
    DEVELOPER = "開発者"
    VIEWER = "閲覧者"

    @classmethod
    def get_all_choices(cls):
        return [(role.value, role.value) for role in cls]

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)

    # 基本情報
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

    # プロフィール情報
    display_name = db.Column(db.String(100))  # 表示名
    department = db.Column(db.String(50))     # 部署
    position = db.Column(db.String(50))       # 役職
    phone = db.Column(db.String(20))          # 電話番号
    bio = db.Column(db.Text)                  # 自己紹介

    # システム情報
    role = db.Column(db.String(20), default=UserRole.DEVELOPER.value)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)

    # リレーション
    created_tasks = db.relationship('Task', foreign_keys='Task.created_by', backref='creator')
    assigned_tasks = db.relationship('Task', foreign_keys='Task.assignee_id', backref='assignee')
    comments = db.relationship('Comment', backref='author', lazy='dynamic')

    def set_password(self, password):
        """パスワードをハッシュ化して保存"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """パスワードを検証"""
        return check_password_hash(self.password_hash, password)

    @property
    def role_enum(self):
        """ロールをEnumとして返す"""
        try:
            return UserRole(self.role)
        except ValueError:
            return UserRole.DEVELOPER

    @property
    def name(self):
        """表示名またはユーザー名を返す"""
        return self.display_name or self.username

    def has_permission(self, permission):
        """権限チェック（簡易版）"""
        admin_permissions = ['user_manage', 'project_manage', 'all']
        manager_permissions = ['project_manage', 'task_manage']

        if self.role == UserRole.ADMIN.value:
            return permission in admin_permissions or permission in manager_permissions
        elif self.role == UserRole.MANAGER.value:
            return permission in manager_permissions

        return False

    @property
    def task_summary(self):
        """タスク統計を返す"""
        from app.models.task import Task, TaskStatus

        assigned = self.assigned_tasks
        return {
            'total': len(assigned),
            'completed': len([t for t in assigned if t.status == TaskStatus.COMPLETED.value]),
            'in_progress': len([t for t in assigned if t.status == TaskStatus.IN_PROGRESS.value]),
            'overdue': len([t for t in assigned if t.is_overdue and t.is_active])
        }
```

---

<div class="concept-box">

**🎯 ユーザー管理の設計思想**

**階層的なロール管理**:

- 管理者: 全権限
- マネージャー: プロジェクト・タスク管理
- 開発者: 自分のタスク管理
- 閲覧者: 読み取りのみ

実際のチーム構成に即した権限設計です！

</div>

---

### ステップ 2: ユーザー管理フォーム

```python
# app/forms/user.py
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, BooleanField, PasswordField
from wtforms.validators import DataRequired, Email, Length, Optional, EqualTo
from wtforms.widgets import TextArea
from app.models.user import UserRole, User

class UserForm(FlaskForm):
    """ユーザー作成・編集フォーム"""
    username = StringField('ユーザー名', validators=[
        DataRequired(message='ユーザー名は必須です'),
        Length(min=3, max=20, message='ユーザー名は3〜20文字で入力してください')
    ])

    email = StringField('メールアドレス', validators=[
        DataRequired(message='メールアドレスは必須です'),
        Email(message='正しいメールアドレスを入力してください')
    ])

    display_name = StringField('表示名', validators=[
        Optional(),
        Length(max=50, message='表示名は50文字以内で入力してください')
    ])

    department = StringField('部署', validators=[
        Optional(),
        Length(max=50, message='部署名は50文字以内で入力してください')
    ])

    position = StringField('役職', validators=[
        Optional(),
        Length(max=50, message='役職名は50文字以内で入力してください')
    ])

    phone = StringField('電話番号', validators=[
        Optional(),
        Length(max=20, message='電話番号は20文字以内で入力してください')
    ])

    bio = TextAreaField('自己紹介', validators=[
        Optional(),
        Length(max=500, message='自己紹介は500文字以内で入力してください')
    ])

    role = SelectField('ロール',
                      choices=UserRole.get_all_choices(),
                      validators=[DataRequired()])

    is_active = BooleanField('アクティブ', default=True)

    submit = SubmitField('保存')

    def __init__(self, user=None, *args, **kwargs):
        super(UserForm, self).__init__(*args, **kwargs)
        self.user = user

    def validate_username(self, username):
        """ユーザー名の重複チェック"""
        user = User.query.filter_by(username=username.data).first()
        if user and (not self.user or user.id != self.user.id):
            raise ValidationError('このユーザー名は既に使用されています')

    def validate_email(self, email):
        """メールアドレスの重複チェック"""
        user = User.query.filter_by(email=email.data).first()
        if user and (not self.user or user.id != self.user.id):
            raise ValidationError('このメールアドレスは既に使用されています')

class UserCreateForm(UserForm):
    """新規ユーザー作成フォーム（パスワード付き）"""
    password = PasswordField('パスワード', validators=[
        DataRequired(message='パスワードは必須です'),
        Length(min=6, message='パスワードは6文字以上で入力してください')
    ])

    password_confirm = PasswordField('パスワード確認', validators=[
        DataRequired(message='パスワード確認は必須です'),
        EqualTo('password', message='パスワードが一致しません')
    ])

class PasswordChangeForm(FlaskForm):
    """パスワード変更フォーム"""
    current_password = PasswordField('現在のパスワード', validators=[
        DataRequired(message='現在のパスワードは必須です')
    ])

    new_password = PasswordField('新しいパスワード', validators=[
        DataRequired(message='新しいパスワードは必須です'),
        Length(min=6, message='パスワードは6文字以上で入力してください')
    ])

    new_password_confirm = PasswordField('新しいパスワード確認', validators=[
        DataRequired(message='パスワード確認は必須です'),
        EqualTo('new_password', message='パスワードが一致しません')
    ])

    submit = SubmitField('パスワードを変更')
```

---

### ステップ 3: ユーザー管理ルート

```python
# app/routes/user.py
from flask import Blueprint, render_template, flash, redirect, url_for, request, abort
from flask_login import login_required, current_user
from app import db
from app.models.user import User, UserRole
from app.forms.user import UserForm, UserCreateForm, PasswordChangeForm
from app.core.decorators import admin_required

user_bp = Blueprint('user', __name__, url_prefix='/users')

@user_bp.route('/')
@login_required
def index():
    """ユーザー一覧"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    role_filter = request.args.get('role', '')
    status_filter = request.args.get('status', '')

    query = User.query

    # 検索フィルター
    if search:
        search_filter = f'%{search}%'
        query = query.filter(
            db.or_(
                User.username.ilike(search_filter),
                User.display_name.ilike(search_filter),
                User.email.ilike(search_filter),
                User.department.ilike(search_filter)
            )
        )

    # ロールフィルター
    if role_filter:
        query = query.filter(User.role == role_filter)

    # ステータスフィルター
    if status_filter == 'active':
        query = query.filter(User.is_active == True)
    elif status_filter == 'inactive':
        query = query.filter(User.is_active == False)

    # 並び順
    query = query.order_by(User.username.asc())

    # ページネーション
    users = query.paginate(page=page, per_page=12, error_out=False)

    return render_template('user/index.html',
                         users=users,
                         search=search,
                         role_filter=role_filter,
                         status_filter=status_filter,
                         user_roles=UserRole.get_all_choices())

@user_bp.route('/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create():
    """新規ユーザー作成"""
    form = UserCreateForm()

    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            display_name=form.display_name.data,
            department=form.department.data,
            position=form.position.data,
            phone=form.phone.data,
            bio=form.bio.data,
            role=form.role.data,
            is_active=form.is_active.data
        )
        user.set_password(form.password.data)

        db.session.add(user)
        db.session.commit()

        flash(f'ユーザー「{user.username}」を作成しました', 'success')
        return redirect(url_for('user.index'))

    return render_template('user/create.html', form=form)

@user_bp.route('/<int:id>')
@login_required
def detail(id):
    """ユーザー詳細"""
    user = User.query.get_or_404(id)

    # タスク統計を取得
    task_stats = user.task_summary

    # 最近のアクティビティ（コメントや作成したタスクなど）
    recent_comments = user.comments.order_by(Comment.created_at.desc()).limit(5).all()
    recent_tasks = user.created_tasks.order_by(Task.created_at.desc()).limit(5).all()

    return render_template('user/detail.html',
                         user=user,
                         task_stats=task_stats,
                         recent_comments=recent_comments,
                         recent_tasks=recent_tasks)

@user_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    """ユーザー編集"""
    user = User.query.get_or_404(id)

    # 権限チェック（管理者または本人のみ）
    if not current_user.has_permission('user_manage') and current_user.id != user.id:
        flash('このユーザーを編集する権限がありません', 'danger')
        return redirect(url_for('user.detail', id=id))

    form = UserForm(user=user, obj=user)

    # 一般ユーザーは自分のロールを変更できない
    if not current_user.has_permission('user_manage'):
        form.role.render_kw = {'readonly': True}
        form.is_active.render_kw = {'readonly': True}

    if form.validate_on_submit():
        user.username = form.username.data
        user.email = form.email.data
        user.display_name = form.display_name.data
        user.department = form.department.data
        user.position = form.position.data
        user.phone = form.phone.data
        user.bio = form.bio.data

        # 管理者のみロールと状態を変更可能
        if current_user.has_permission('user_manage'):
            user.role = form.role.data
            user.is_active = form.is_active.data

        db.session.commit()
        flash('ユーザー情報を更新しました', 'success')
        return redirect(url_for('user.detail', id=id))

    return render_template('user/edit.html', form=form, user=user)

@user_bp.route('/<int:id>/password', methods=['GET', 'POST'])
@login_required
def change_password(id):
    """パスワード変更"""
    user = User.query.get_or_404(id)

    # 本人または管理者のみ
    if current_user.id != user.id and not current_user.has_permission('user_manage'):
        flash('パスワードを変更する権限がありません', 'danger')
        return redirect(url_for('user.detail', id=id))

    form = PasswordChangeForm()

    if form.validate_on_submit():
        # 現在のパスワード確認（管理者は不要）
        if current_user.id == user.id and not user.check_password(form.current_password.data):
            flash('現在のパスワードが正しくありません', 'danger')
            return render_template('user/change_password.html', form=form, user=user)

        user.set_password(form.new_password.data)
        db.session.commit()

        flash('パスワードを変更しました', 'success')
        return redirect(url_for('user.detail', id=id))

    return render_template('user/change_password.html', form=form, user=user)

@user_bp.route('/<int:id>/toggle_status', methods=['POST'])
@login_required
@admin_required
def toggle_status(id):
    """ユーザーのアクティブ状態を切り替え"""
    user = User.query.get_or_404(id)

    if user.id == current_user.id:
        flash('自分のアカウントは無効化できません', 'danger')
        return redirect(url_for('user.detail', id=id))

    user.is_active = not user.is_active
    db.session.commit()

    status = 'アクティブ' if user.is_active else '無効'
    flash(f'ユーザー「{user.username}」を{status}にしました', 'success')

    return redirect(url_for('user.detail', id=id))
```

---

<div class="example-box">

**🏇 磯貝さんなら理解しやすい例え**

ユーザー管理は**厩舎のスタッフ管理**と同じですな！

- 調教師（管理者）: 全体統括
- 調教助手（マネージャー）: 担当馬管理
- 厩務員（開発者）: 実作業担当
- 見学者（閲覧者）: 見るだけ

それぞれに適切な権限を与えることで、チームが円滑に機能します！

</div>

---

### ステップ 4: 権限管理デコレータ

```python
# app/core/decorators.py
from functools import wraps
from flask import flash, redirect, url_for, abort
from flask_login import current_user

def admin_required(f):
    """管理者権限が必要"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('ログインが必要です', 'warning')
            return redirect(url_for('auth.login'))

        if not current_user.has_permission('user_manage'):
            flash('管理者権限が必要です', 'danger')
            return redirect(url_for('dashboard.index'))

        return f(*args, **kwargs)
    return decorated_function

def permission_required(permission):
    """指定した権限が必要"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('ログインが必要です', 'warning')
                return redirect(url_for('auth.login'))

            if not current_user.has_permission(permission):
                flash('この操作を行う権限がありません', 'danger')
                return redirect(url_for('dashboard.index'))

            return f(*args, **kwargs)
        return decorated_function
    return decorator
```

---

### ステップ 5: ユーザー一覧テンプレート

```html
<!-- app/templates/user/index.html -->
{% extends "base.html" %}

{% block content %}
<div class="container mt-4">
    <!-- ヘッダー -->
    <div class="d-flex justify-content-between align-items-center mb-4">
        <h2>👥 ユーザー管理</h2>
        {% if current_user.has_permission('user_manage') %}
        <a href="{{ url_for('user.create') }}" class="btn btn-primary">
            <i class="fas fa-plus"></i> 新規ユーザー
        </a>
        {% endif %}
    </div>

    <!-- 検索・フィルター -->
    <div class="card mb-4">
        <div class="card-header">
            <h6 class="mb-0">🔍 検索・フィルター</h6>
        </div>
        <div class="card-body">
            <form method="GET" class="row g-3">
                <div class="col-md-4">
                    <label for="search" class="form-label">キーワード</label>
                    <input type="text" name="search" id="search" class="form-control"
                           value="{{ search }}" placeholder="名前、メール、部署で検索...">
                </div>

                <div class="col-md-3">
                    <label for="role" class="form-label">ロール</label>
                    <select name="role" id="role" class="form-select">
                        <option value="">すべて</option>
                        {% for value, label in user_roles %}
                        <option value="{{ value }}" {% if role_filter == value %}selected{% endif %}>
                            {{ label }}
                        </option>
                        {% endfor %}
                    </select>
                </div>

                <div class="col-md-3">
                    <label for="status" class="form-label">ステータス</label>
                    <select name="status" id="status" class="form-select">
                        <option value="">すべて</option>
                        <option value="active" {% if status_filter == 'active' %}selected{% endif %}>アクティブ</option>
                        <option value="inactive" {% if status_filter == 'inactive' %}selected{% endif %}>無効</option>
                    </select>
                </div>

                <div class="col-md-2 d-flex align-items-end">
                    <button type="submit" class="btn btn-outline-primary w-100">
                        <i class="fas fa-search"></i> 検索
                    </button>
                </div>
            </form>
        </div>
    </div>

    <!-- ユーザー一覧 -->
    {% if users.items %}
    <div class="row">
        {% for user in users.items %}
        <div class="col-md-6 col-lg-4 mb-4">
            <div class="card h-100">
                <div class="card-body">
                    <div class="d-flex justify-content-between align-items-start mb-3">
                        <div>
                            <h5 class="card-title mb-1">{{ user.name }}</h5>
                            <p class="text-muted small mb-0">@{{ user.username }}</p>
                        </div>
                        <div class="text-end">
                            <span class="badge bg-{{ 'success' if user.is_active else 'secondary' }}">
                                {{ 'アクティブ' if user.is_active else '無効' }}
                            </span>
                            <div class="small text-muted mt-1">{{ user.role }}</div>
                        </div>
                    </div>

                    <div class="mb-3">
                        <div class="small text-muted">
                            <i class="fas fa-envelope me-1"></i>{{ user.email }}
                        </div>
                        {% if user.department %}
                        <div class="small text-muted">
                            <i class="fas fa-building me-1"></i>{{ user.department }}
                        </div>
                        {% endif %}
                        {% if user.position %}
                        <div class="small text-muted">
                            <i class="fas fa-user-tie me-1"></i>{{ user.position }}
                        </div>
                        {% endif %}
                    </div>

                    <!-- タスク統計 -->
                    <div class="row text-center mb-3">
                        <div class="col-4">
                            <div class="small text-muted">総タスク</div>
                            <div class="fw-bold">{{ user.task_summary.total }}</div>
                        </div>
                        <div class="col-4">
                            <div class="small text-muted">完了</div>
                            <div class="fw-bold text-success">{{ user.task_summary.completed }}</div>
                        </div>
                        <div class="col-4">
                            <div class="small text-muted">期限切れ</div>
                            <div class="fw-bold text-danger">{{ user.task_summary.overdue }}</div>
                        </div>
                    </div>
                </div>

                <div class="card-footer bg-transparent">
                    <div class="d-flex gap-2">
                        <a href="{{ url_for('user.detail', id=user.id) }}"
                           class="btn btn-sm btn-outline-primary flex-fill">
                            <i class="fas fa-eye"></i> 詳細
                        </a>
                        {% if current_user.has_permission('user_manage') or current_user.id == user.id %}
                        <a href="{{ url_for('user.edit', id=user.id) }}"
                           class="btn btn-sm btn-outline-secondary">
                            <i class="fas fa-edit"></i>
                        </a>
                        {% endif %}
                    </div>
                </div>
            </div>
        </div>
        {% endfor %}
    </div>

    <!-- ページネーション -->
    {% if users.pages > 1 %}
    <nav aria-label="ユーザー一覧ページネーション">
        <ul class="pagination justify-content-center">
            {% for page_num in users.iter_pages() %}
                {% if page_num %}
                    {% if page_num != users.page %}
                    <li class="page-item">
                        <a class="page-link" href="{{ url_for('user.index', page=page_num, search=search, role=role_filter, status=status_filter) }}">
                            {{ page_num }}
                        </a>
                    </li>
                    {% else %}
                    <li class="page-item active">
                        <span class="page-link">{{ page_num }}</span>
                    </li>
                    {% endif %}
                {% else %}
                <li class="page-item disabled">
                    <span class="page-link">…</span>
                </li>
                {% endif %}
            {% endfor %}
        </ul>
    </nav>
    {% endif %}

    {% else %}
    <div class="text-center py-5">
        <div class="display-1 mb-4">👥</div>
        <h3 class="text-muted mb-3">ユーザーが見つかりません</h3>
        <p class="text-muted mb-4">検索条件を変更するか、新しいユーザーを追加してください</p>
        {% if current_user.has_permission('user_manage') %}
        <a href="{{ url_for('user.create') }}" class="btn btn-primary">
            <i class="fas fa-plus"></i> 新規ユーザー追加
        </a>
        {% endif %}
    </div>
    {% endif %}
</div>
{% endblock %}
```

---

### ステップ 6: ユーザー詳細テンプレート

```html
<!-- app/templates/user/detail.html -->
{% extends "base.html" %} {% block content %}
<div class="container mt-4">
  <!-- ユーザー情報ヘッダー -->
  <div class="card mb-4">
    <div class="card-body">
      <div class="row">
        <div class="col-md-8">
          <div class="d-flex align-items-center mb-3">
            <div class="me-3">
              <div
                class="bg-primary rounded-circle d-flex align-items-center justify-content-center"
                style="width: 60px; height: 60px;"
              >
                <span class="text-white fw-bold fs-4">
                  {{ user.name[0].upper() }}
                </span>
              </div>
            </div>
            <div>
              <h2 class="mb-1">{{ user.name }}</h2>
              <p class="text-muted mb-1">@{{ user.username }}</p>
              <div class="d-flex gap-2">
                <span
                  class="badge bg-{{ 'success' if user.is_active else 'secondary' }}"
                >
                  {{ 'アクティブ' if user.is_active else '無効' }}
                </span>
                <span class="badge bg-info">{{ user.role }}</span>
              </div>
            </div>
          </div>

          {% if user.bio %}
          <p class="text-muted">{{ user.bio }}</p>
          {% endif %}
        </div>

        <div class="col-md-4 text-end">
          <div class="d-flex flex-column gap-2">
            {% if current_user.has_permission('user_manage') or current_user.id
            == user.id %}
            <a
              href="{{ url_for('user.edit', id=user.id) }}"
              class="btn btn-outline-primary"
            >
              <i class="fas fa-edit"></i> 編集
            </a>
            {% endif %} {% if current_user.id == user.id or
            current_user.has_permission('user_manage') %}
            <a
              href="{{ url_for('user.change_password', id=user.id) }}"
              class="btn btn-outline-secondary"
            >
              <i class="fas fa-key"></i> パスワード変更
            </a>
            {% endif %} {% if current_user.has_permission('user_manage') and
            current_user.id != user.id %}
            <form
              method="POST"
              action="{{ url_for('user.toggle_status', id=user.id) }}"
              onsubmit="return confirm('ユーザーのステータスを変更しますか？')"
            >
              <button type="submit" class="btn btn-outline-warning w-100">
                <i
                  class="fas fa-toggle-{{ 'off' if user.is_active else 'on' }}"
                ></i>
                {{ '無効化' if user.is_active else '有効化' }}
              </button>
            </form>
            {% endif %}
          </div>
        </div>
      </div>
    </div>
  </div>

  <div class="row">
    <!-- 基本情報 -->
    <div class="col-md-6">
      <div class="card mb-4">
        <div class="card-header">
          <h5 class="mb-0">👤 基本情報</h5>
        </div>
        <div class="card-body">
          <div class="row mb-2">
            <div class="col-4 text-muted">メール:</div>
            <div class="col-8">{{ user.email }}</div>
          </div>
          {% if user.department %}
          <div class="row mb-2">
            <div class="col-4 text-muted">部署:</div>
            <div class="col-8">{{ user.department }}</div>
          </div>
          {% endif %} {% if user.position %}
          <div class="row mb-2">
            <div class="col-4 text-muted">役職:</div>
            <div class="col-8">{{ user.position }}</div>
          </div>
          {% endif %} {% if user.phone %}
          <div class="row mb-2">
            <div class="col-4 text-muted">電話:</div>
            <div class="col-8">{{ user.phone }}</div>
          </div>
          {% endif %}
          <div class="row mb-2">
            <div class="col-4 text-muted">登録日:</div>
            <div class="col-8">
              {{ user.created_at.strftime('%Y年%m月%d日') }}
            </div>
          </div>
          {% if user.last_login %}
          <div class="row">
            <div class="col-4 text-muted">最終ログイン:</div>
            <div class="col-8">
              {{ user.last_login.strftime('%Y年%m月%d日 %H:%M') }}
            </div>
          </div>
          {% endif %}
        </div>
      </div>
    </div>

    <!-- タスク統計 -->
    <div class="col-md-6">
      <div class="card mb-4">
        <div class="card-header">
          <h5 class="mb-0">📊 タスク統計</h5>
        </div>
        <div class="card-body">
          <div class="row text-center">
            <div class="col-6 mb-3">
              <div class="h3 mb-0">{{ task_stats.total }}</div>
              <div class="text-muted">総タスク数</div>
            </div>
            <div class="col-6 mb-3">
              <div class="h3 mb-0 text-success">{{ task_stats.completed }}</div>
              <div class="text-muted">完了済み</div>
            </div>
            <div class="col-6">
              <div class="h3 mb-0 text-primary">
                {{ task_stats.in_progress }}
              </div>
              <div class="text-muted">進行中</div>
            </div>
            <div class="col-6">
              <div class="h3 mb-0 text-danger">{{ task_stats.overdue }}</div>
              <div class="text-muted">期限切れ</div>
            </div>
          </div>

          {% if task_stats.total > 0 %}
          <div class="progress mt-3">
            {% set completion_rate = (task_stats.completed / task_stats.total *
            100) | round(1) %}
            <div
              class="progress-bar bg-success"
              style="width: {{ completion_rate }}%"
            >
              {{ completion_rate }}%
            </div>
          </div>
          <div class="text-center mt-2">
            <small class="text-muted">完了率</small>
          </div>
          {% endif %}
        </div>
      </div>
    </div>
  </div>

  <!-- 最近のアクティビティ -->
  <div class="row">
    <div class="col-md-6">
      <div class="card">
        <div class="card-header">
          <h6 class="mb-0">💬 最近のコメント</h6>
        </div>
        <div class="card-body">
          {% if recent_comments %} {% for comment in recent_comments %}
          <div class="border-bottom pb-2 mb-2">
            <div class="small text-muted mb-1">
              {{ comment.created_at.strftime('%m/%d %H:%M') }} -
              <a href="{{ url_for('task.detail', id=comment.task_id) }}"
                >{{ comment.task.title }}</a
              >
            </div>
            <div>
              {{ comment.content[:100] }}{% if comment.content|length > 100
              %}...{% endif %}
            </div>
          </div>
          {% endfor %} {% else %}
          <p class="text-muted">最近のコメントはありません</p>
          {% endif %}
        </div>
      </div>
    </div>

    <div class="col-md-6">
      <div class="card">
        <div class="card-header">
          <h6 class="mb-0">📝 最近作成したタスク</h6>
        </div>
        <div class="card-body">
          {% if recent_tasks %} {% for task in recent_tasks %}
          <div class="border-bottom pb-2 mb-2">
            <div class="d-flex justify-content-between align-items-start">
              <div>
                <a
                  href="{{ url_for('task.detail', id=task.id) }}"
                  class="text-decoration-none"
                >
                  {{ task.title }}
                </a>
                <div class="small text-muted">
                  {{ task.created_at.strftime('%m/%d %H:%M') }}
                </div>
              </div>
              <span class="badge bg-{{ task.status_enum.color_class }}">
                {{ task.status }}
              </span>
            </div>
          </div>
          {% endfor %} {% else %}
          <p class="text-muted">最近作成したタスクはありません</p>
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

<div class="concept-box">

**👥 ユーザー管理システムの核心機能**

1. **階層的権限管理**: ロールベースの適切な権限分離
2. **プロフィール機能**: 詳細な個人情報管理
3. **アクティビティ追跡**: ユーザーの作業状況可視化
4. **セキュリティ機能**: パスワード管理と権限制御

</div>

---

<div class="checkpoint">

**✅ 動作確認のチェックポイント**

1. ユーザー一覧表示と検索機能が動作するか
2. 新規ユーザー作成が正常に動作するか
3. 権限に応じた機能制限が効いているか
4. ユーザー詳細情報が正しく表示されるか

</div>

---

## 今日の成果

```bash
# サーバー起動
task run
```

**確認すること:**

1. http://localhost:5000/users でユーザー一覧が表示される
2. 新規ユーザー作成、編集が正常に動作する
3. 権限に応じた機能制限が効いている
4. ユーザー詳細でタスク統計が表示される

---

## まとめ

- **チーム管理**: 包括的なユーザー管理機能の実装
- **権限制御**: ロールベースの適切な権限分離
- **使いやすさ**: 直感的な UI/UX での管理機能
- **セキュリティ**: 適切な権限チェックとパスワード管理

**明日**: 作業レポート機能でプロジェクトの進捗を詳細に分析！

---

**✅ ユーザー管理機能完成！チームメンバーの管理が簡単になりました！**
