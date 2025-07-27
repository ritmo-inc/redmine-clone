# Day 18: 🔐 基本権限管理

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

**ロールベースの権限管理システムを実装し、適切なアクセス制御でセキュリティを強化する**

---

## なぜこれを学ぶのか？

<div class="concept-box">

**🔐 セキュリティの重要性**

実用的な Web アプリケーションには**適切な権限管理**が必須！

- 機密情報の保護
- 不正な操作の防止
- チーム間での責任分離
- コンプライアンス要件への対応

</div>

---

## 実装内容

### ステップ 1: 権限システムの設計

まず、包括的な権限管理システムを設計します。

```python
# app/models/permission.py
from enum import Enum
from dataclasses import dataclass
from typing import List, Dict

class Permission(Enum):
    # ユーザー管理
    USER_VIEW = "user:view"
    USER_CREATE = "user:create"
    USER_EDIT = "user:edit"
    USER_DELETE = "user:delete"
    USER_MANAGE_ROLES = "user:manage_roles"

    # プロジェクト管理
    PROJECT_VIEW = "project:view"
    PROJECT_CREATE = "project:create"
    PROJECT_EDIT = "project:edit"
    PROJECT_DELETE = "project:delete"
    PROJECT_MANAGE_MEMBERS = "project:manage_members"

    # タスク管理
    TASK_VIEW = "task:view"
    TASK_CREATE = "task:create"
    TASK_EDIT = "task:edit"
    TASK_DELETE = "task:delete"
    TASK_ASSIGN = "task:assign"
    TASK_CHANGE_STATUS = "task:change_status"

    # コメント
    COMMENT_VIEW = "comment:view"
    COMMENT_CREATE = "comment:create"
    COMMENT_EDIT = "comment:edit"
    COMMENT_DELETE = "comment:delete"

    # レポート
    REPORT_VIEW = "report:view"
    REPORT_EXPORT = "report:export"
    REPORT_VIEW_ALL_USERS = "report:view_all_users"

    # システム管理
    ADMIN_SETTINGS = "admin:settings"
    ADMIN_LOGS = "admin:logs"

@dataclass
class RolePermissions:
    """ロール別権限定義"""
    name: str
    description: str
    permissions: List[Permission]

    @property
    def permission_codes(self) -> List[str]:
        """権限コードのリストを返す"""
        return [perm.value for perm in self.permissions]

class PermissionManager:
    """権限管理マネージャー"""

    # ロール別権限定義
    ROLE_PERMISSIONS = {
        "管理者": RolePermissions(
            name="管理者",
            description="システム全体の管理権限",
            permissions=[
                # 全権限
                Permission.USER_VIEW, Permission.USER_CREATE, Permission.USER_EDIT,
                Permission.USER_DELETE, Permission.USER_MANAGE_ROLES,
                Permission.PROJECT_VIEW, Permission.PROJECT_CREATE, Permission.PROJECT_EDIT,
                Permission.PROJECT_DELETE, Permission.PROJECT_MANAGE_MEMBERS,
                Permission.TASK_VIEW, Permission.TASK_CREATE, Permission.TASK_EDIT,
                Permission.TASK_DELETE, Permission.TASK_ASSIGN, Permission.TASK_CHANGE_STATUS,
                Permission.COMMENT_VIEW, Permission.COMMENT_CREATE, Permission.COMMENT_EDIT,
                Permission.COMMENT_DELETE,
                Permission.REPORT_VIEW, Permission.REPORT_EXPORT, Permission.REPORT_VIEW_ALL_USERS,
                Permission.ADMIN_SETTINGS, Permission.ADMIN_LOGS
            ]
        ),

        "マネージャー": RolePermissions(
            name="マネージャー",
            description="プロジェクトとチームの管理権限",
            permissions=[
                Permission.USER_VIEW, Permission.USER_EDIT,  # 自分とチームメンバーのみ
                Permission.PROJECT_VIEW, Permission.PROJECT_CREATE, Permission.PROJECT_EDIT,
                Permission.PROJECT_MANAGE_MEMBERS,
                Permission.TASK_VIEW, Permission.TASK_CREATE, Permission.TASK_EDIT,
                Permission.TASK_DELETE, Permission.TASK_ASSIGN, Permission.TASK_CHANGE_STATUS,
                Permission.COMMENT_VIEW, Permission.COMMENT_CREATE, Permission.COMMENT_EDIT,
                Permission.REPORT_VIEW, Permission.REPORT_EXPORT, Permission.REPORT_VIEW_ALL_USERS
            ]
        ),

        "開発者": RolePermissions(
            name="開発者",
            description="自分のタスクとプロジェクトの作業権限",
            permissions=[
                Permission.USER_VIEW,  # 自分の情報のみ
                Permission.PROJECT_VIEW,
                Permission.TASK_VIEW, Permission.TASK_CREATE, Permission.TASK_EDIT,
                Permission.TASK_CHANGE_STATUS,  # 自分のタスクのみ
                Permission.COMMENT_VIEW, Permission.COMMENT_CREATE, Permission.COMMENT_EDIT,
                Permission.REPORT_VIEW  # 自分のレポートのみ
            ]
        ),

        "閲覧者": RolePermissions(
            name="閲覧者",
            description="読み取り専用権限",
            permissions=[
                Permission.USER_VIEW,  # 自分の情報のみ
                Permission.PROJECT_VIEW,
                Permission.TASK_VIEW,
                Permission.COMMENT_VIEW,
                Permission.REPORT_VIEW  # 自分のレポートのみ
            ]
        )
    }

    @classmethod
    def get_role_permissions(cls, role_name: str) -> RolePermissions:
        """ロールの権限を取得"""
        return cls.ROLE_PERMISSIONS.get(role_name, cls.ROLE_PERMISSIONS["閲覧者"])

    @classmethod
    def has_permission(cls, user_role: str, permission: Permission) -> bool:
        """ユーザーが特定の権限を持つかチェック"""
        role_perms = cls.get_role_permissions(user_role)
        return permission in role_perms.permissions

    @classmethod
    def get_all_roles(cls) -> List[str]:
        """すべてのロール名を取得"""
        return list(cls.ROLE_PERMISSIONS.keys())
```

---

<div class="concept-box">

**🎯 権限システムの設計思想**

**階層的アクセス制御**:

- 管理者: システム全体の完全制御
- マネージャー: プロジェクト単位での管理
- 開発者: 自分の作業範囲での実行
- 閲覧者: 必要最小限の読み取り

**細粒度権限**: 機能ごとに詳細な権限を設定し、セキュリティリスクを最小化

</div>

---

### ステップ 2: ユーザーモデルの権限機能拡張

```python
# app/models/user.py の権限機能を拡張
from app.models.permission import PermissionManager, Permission

class User(UserMixin, db.Model):
    # ... 既存のフィールド ...

    def has_permission(self, permission):
        """権限チェック"""
        if isinstance(permission, str):
            # 文字列の場合はレガシー権限チェック
            return self._legacy_permission_check(permission)
        elif isinstance(permission, Permission):
            # 新しい権限システム
            return PermissionManager.has_permission(self.role, permission)
        else:
            return False

    def _legacy_permission_check(self, permission):
        """レガシー権限チェック（既存コードとの互換性）"""
        legacy_map = {
            'user_manage': Permission.USER_EDIT,
            'project_manage': Permission.PROJECT_EDIT,
            'task_manage': Permission.TASK_EDIT,
            'all': Permission.ADMIN_SETTINGS
        }

        if permission in legacy_map:
            return self.has_permission(legacy_map[permission])

        return False

    def get_permissions(self):
        """ユーザーの全権限を取得"""
        role_perms = PermissionManager.get_role_permissions(self.role)
        return role_perms.permissions

    def can_access_user(self, target_user_id):
        """特定のユーザー情報にアクセス可能かチェック"""
        if self.has_permission(Permission.USER_MANAGE_ROLES):
            return True  # 管理者は全ユーザーアクセス可能
        elif self.has_permission(Permission.USER_EDIT):
            # マネージャーは同じプロジェクトのメンバーのみ
            return self._can_access_team_member(target_user_id)
        else:
            return self.id == target_user_id  # 自分のみ

    def can_access_project(self, project_id):
        """特定のプロジェクトにアクセス可能かチェック"""
        if self.has_permission(Permission.PROJECT_DELETE):
            return True  # 管理者・マネージャーは全プロジェクトアクセス可能

        # 開発者・閲覧者は参加プロジェクトのみ
        from app.models.project import Project
        project = Project.query.get(project_id)
        return project and self in project.members

    def can_edit_task(self, task):
        """特定のタスクを編集可能かチェック"""
        if self.has_permission(Permission.TASK_DELETE):
            return True  # 管理者・マネージャーは全タスク編集可能
        elif self.has_permission(Permission.TASK_EDIT):
            # 作成者または担当者のみ
            return task.created_by == self.id or task.assignee_id == self.id
        else:
            return False

    def _can_access_team_member(self, target_user_id):
        """チームメンバーにアクセス可能かチェック（マネージャー用）"""
        # 同じプロジェクトに参加しているかチェック
        from app.models.project import Project

        my_projects = Project.query.filter(Project.members.contains(self)).all()
        target_user = User.query.get(target_user_id)

        if not target_user:
            return False

        target_projects = Project.query.filter(Project.members.contains(target_user)).all()

        # 共通のプロジェクトがあるかチェック
        common_projects = set(my_projects) & set(target_projects)
        return len(common_projects) > 0
```

---

### ステップ 3: 権限チェックデコレータの拡張

```python
# app/core/decorators.py の拡張
from functools import wraps
from flask import flash, redirect, url_for, abort, request
from flask_login import current_user
from app.models.permission import Permission

def requires_permission(permission):
    """指定した権限が必要"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('ログインが必要です', 'warning')
                return redirect(url_for('auth.login'))

            if not current_user.has_permission(permission):
                flash('この操作を行う権限がありません', 'danger')
                return redirect(request.referrer or url_for('dashboard.index'))

            return f(*args, **kwargs)
        return decorated_function
    return decorator

def requires_any_permission(*permissions):
    """指定した権限のいずれかが必要"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('ログインが必要です', 'warning')
                return redirect(url_for('auth.login'))

            has_any_permission = any(
                current_user.has_permission(perm) for perm in permissions
            )

            if not has_any_permission:
                flash('この操作を行う権限がありません', 'danger')
                return redirect(request.referrer or url_for('dashboard.index'))

            return f(*args, **kwargs)
        return decorated_function
    return decorator

def owner_or_permission_required(permission, get_owner_id):
    """所有者または指定権限が必要"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('ログインが必要です', 'warning')
                return redirect(url_for('auth.login'))

            # 所有者チェック
            owner_id = get_owner_id(*args, **kwargs)
            if current_user.id == owner_id:
                return f(*args, **kwargs)

            # 権限チェック
            if not current_user.has_permission(permission):
                flash('この操作を行う権限がありません', 'danger')
                return redirect(request.referrer or url_for('dashboard.index'))

            return f(*args, **kwargs)
        return decorated_function
    return decorator

# レガシーデコレータとの互換性維持
admin_required = requires_permission(Permission.USER_MANAGE_ROLES)
```

---

<div class="example-box">

**🏇 磯貝さんなら理解しやすい例え**

権限管理は**厩舎での役割分担**そのものですな！

- 調教師（管理者）: 全ての馬・設備・人員を管理
- 調教助手（マネージャー）: 担当エリアの馬と厩務員を管理
- 厩務員（開発者）: 自分が担当する馬のケアのみ
- 見学者（閲覧者）: 決められた場所から見学のみ

各役割に適切な権限を与えることで、厩舎の秩序と安全が保たれます！

</div>

---

### ステップ 4: ルートでの権限チェック実装

```python
# app/routes/user.py の権限チェック強化
from app.models.permission import Permission
from app.core.decorators import requires_permission, owner_or_permission_required

@user_bp.route('/')
@login_required
@requires_permission(Permission.USER_VIEW)
def index():
    """ユーザー一覧"""
    # 管理者・マネージャーは全ユーザー表示
    if current_user.has_permission(Permission.USER_MANAGE_ROLES):
        query = User.query
    elif current_user.has_permission(Permission.USER_EDIT):
        # マネージャーはチームメンバーのみ表示
        # 実装は簡略化（実際はプロジェクトメンバーベースでフィルタ）
        query = User.query
    else:
        # 開発者・閲覧者は自分のみ
        query = User.query.filter_by(id=current_user.id)

    # 既存のフィルタリング処理...
    # ...

@user_bp.route('/create', methods=['GET', 'POST'])
@login_required
@requires_permission(Permission.USER_CREATE)
def create():
    """新規ユーザー作成"""
    # 既存の実装...

@user_bp.route('/<int:id>')
@login_required
def detail(id):
    """ユーザー詳細"""
    user = User.query.get_or_404(id)

    # アクセス権限チェック
    if not current_user.can_access_user(id):
        flash('このユーザー情報を閲覧する権限がありません', 'danger')
        return redirect(url_for('user.index'))

    # 既存の実装...

def get_user_owner_id(id):
    """ユーザーの所有者ID取得（デコレータ用）"""
    return id

@user_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@owner_or_permission_required(Permission.USER_EDIT, get_user_owner_id)
def edit(id):
    """ユーザー編集"""
    user = User.query.get_or_404(id)

    # 追加のアクセス権限チェック
    if not current_user.can_access_user(id):
        flash('このユーザーを編集する権限がありません', 'danger')
        return redirect(url_for('user.detail', id=id))

    # 既存の実装...
```

---

### ステップ 5: タスク管理での権限チェック

```python
# app/routes/task.py の権限チェック強化
from app.models.permission import Permission

@task_bp.route('/')
@login_required
@requires_permission(Permission.TASK_VIEW)
def index():
    """タスク一覧"""
    # 権限に応じてフィルタリング
    if current_user.has_permission(Permission.TASK_DELETE):
        # 管理者・マネージャーは全タスク表示
        base_query = Task.query
    else:
        # 開発者・閲覧者は自分関連のタスクのみ
        base_query = Task.query.filter(
            db.or_(
                Task.created_by == current_user.id,
                Task.assignee_id == current_user.id
            )
        )

    # 既存のフィルタリング処理...

@task_bp.route('/create', methods=['GET', 'POST'])
@login_required
@requires_permission(Permission.TASK_CREATE)
def create():
    """タスク作成"""
    form = TaskForm()

    # プロジェクト選択肢の権限フィルタリング
    if current_user.has_permission(Permission.PROJECT_MANAGE_MEMBERS):
        # 管理者・マネージャーは全プロジェクト
        projects = Project.query.filter_by(is_active=True).all()
    else:
        # 開発者は参加プロジェクトのみ
        projects = Project.query.filter(
            Project.members.contains(current_user),
            Project.is_active == True
        ).all()

    form.project_id.choices = [(0, 'プロジェクトを選択')] + [
        (p.id, p.name) for p in projects
    ]

    # 担当者選択肢の権限フィルタリング
    if current_user.has_permission(Permission.TASK_ASSIGN):
        # 管理者・マネージャーは全ユーザー
        users = User.query.filter_by(is_active=True).all()
    else:
        # 開発者は自分のみ
        users = [current_user]

    form.assignee_id.choices = [(u.id, u.name) for u in users]

    # 既存の実装...

def get_task_owner_id(id):
    """タスクの所有者ID取得（作成者または担当者）"""
    task = Task.query.get(id)
    return task.created_by if task else None

@task_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@owner_or_permission_required(Permission.TASK_EDIT, get_task_owner_id)
def edit(id):
    """タスク編集"""
    task = Task.query.get_or_404(id)

    # 追加のアクセス権限チェック
    if not current_user.can_edit_task(task):
        flash('このタスクを編集する権限がありません', 'danger')
        return redirect(url_for('task.detail', id=id))

    # 既存の実装...

@task_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
@requires_permission(Permission.TASK_DELETE)
def delete(id):
    """タスク削除（管理者・マネージャーのみ）"""
    task = Task.query.get_or_404(id)

    db.session.delete(task)
    db.session.commit()

    flash(f'タスク「{task.title}」を削除しました', 'success')
    return redirect(url_for('task.index'))
```

---

### ステップ 6: テンプレートでの権限による表示制御

```html
<!-- app/templates/base.html のナビゲーション権限制御 -->
<li class="nav-item dropdown">
  <a
    class="nav-link dropdown-toggle"
    href="#"
    role="button"
    data-bs-toggle="dropdown"
    aria-expanded="false"
  >
    👥 ユーザー
  </a>
  <ul class="dropdown-menu">
    {% if current_user.has_permission(permission.USER_VIEW) %}
    <li>
      <a class="dropdown-item" href="{{ url_for('user.index') }}">
        <i class="fas fa-users me-2"></i>ユーザー一覧
      </a>
    </li>
    {% endif %} {% if current_user.has_permission(permission.USER_CREATE) %}
    <li>
      <a class="dropdown-item" href="{{ url_for('user.create') }}">
        <i class="fas fa-user-plus me-2"></i>新規ユーザー
      </a>
    </li>
    {% endif %}

    <li><hr class="dropdown-divider" /></li>
    <li>
      <a
        class="dropdown-item"
        href="{{ url_for('user.detail', id=current_user.id) }}"
      >
        <i class="fas fa-user me-2"></i>マイプロフィール
      </a>
    </li>
  </ul>
</li>

<!-- プロジェクトメニュー -->
{% if current_user.has_permission(permission.PROJECT_VIEW) %}
<li class="nav-item dropdown">
  <a
    class="nav-link dropdown-toggle"
    href="#"
    role="button"
    data-bs-toggle="dropdown"
    aria-expanded="false"
  >
    📁 プロジェクト
  </a>
  <ul class="dropdown-menu">
    <li>
      <a class="dropdown-item" href="{{ url_for('project.index') }}">
        <i class="fas fa-folder me-2"></i>プロジェクト一覧
      </a>
    </li>

    {% if current_user.has_permission(permission.PROJECT_CREATE) %}
    <li>
      <a class="dropdown-item" href="{{ url_for('project.create') }}">
        <i class="fas fa-plus me-2"></i>新規プロジェクト
      </a>
    </li>
    {% endif %}
  </ul>
</li>
{% endif %}

<!-- レポートメニュー -->
{% if current_user.has_permission(permission.REPORT_VIEW) %}
<li class="nav-item dropdown">
  <a
    class="nav-link dropdown-toggle"
    href="#"
    role="button"
    data-bs-toggle="dropdown"
    aria-expanded="false"
  >
    📊 レポート
  </a>
  <ul class="dropdown-menu">
    <li>
      <a class="dropdown-item" href="{{ url_for('report.index') }}">
        <i class="fas fa-chart-line me-2"></i>ダッシュボード
      </a>
    </li>

    {% if current_user.has_permission(permission.REPORT_VIEW_ALL_USERS) %}
    <li>
      <a class="dropdown-item" href="{{ url_for('report.productivity') }}">
        <i class="fas fa-chart-bar me-2"></i>生産性レポート
      </a>
    </li>
    {% endif %} {% if current_user.has_permission(permission.REPORT_EXPORT) %}
    <li><hr class="dropdown-divider" /></li>
    <li>
      <a class="dropdown-item" href="{{ url_for('report.export') }}">
        <i class="fas fa-download me-2"></i>エクスポート
      </a>
    </li>
    {% endif %}
  </ul>
</li>
{% endif %}
```

---

### ステップ 7: テンプレート用権限ヘルパー

```python
# app/__init__.py にテンプレート用権限ヘルパーを追加
from app.models.permission import Permission, PermissionManager

def create_app():
    # 既存の初期化処理...

    # テンプレート用のグローバル変数を追加
    @app.context_processor
    def inject_permissions():
        """テンプレートで権限チェックできるようにする"""
        return {
            'permission': Permission,
            'has_permission': lambda perm: current_user.is_authenticated and current_user.has_permission(perm)
        }

    return app
```

---

### ステップ 8: 権限管理画面の作成

```python
# app/routes/admin.py（新規作成）
from flask import Blueprint, render_template, flash, redirect, url_for, request
from flask_login import login_required, current_user
from app.models.permission import PermissionManager, Permission
from app.models.user import User
from app.core.decorators import requires_permission

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/permissions')
@login_required
@requires_permission(Permission.ADMIN_SETTINGS)
def permissions():
    """権限管理画面"""
    # すべてのロールと権限を取得
    roles = PermissionManager.get_all_roles()
    role_permissions = {}

    for role in roles:
        role_perms = PermissionManager.get_role_permissions(role)
        role_permissions[role] = {
            'description': role_perms.description,
            'permissions': role_perms.permissions
        }

    # ユーザー数をロール別に集計
    user_counts = {}
    for role in roles:
        user_counts[role] = User.query.filter_by(role=role, is_active=True).count()

    return render_template('admin/permissions.html',
                         role_permissions=role_permissions,
                         user_counts=user_counts,
                         all_permissions=Permission)

@admin_bp.route('/security-log')
@login_required
@requires_permission(Permission.ADMIN_LOGS)
def security_log():
    """セキュリティログ画面"""
    # 実装は簡略化（実際はログテーブルから取得）
    recent_activities = [
        {
            'timestamp': '2024-01-15 10:30:00',
            'user': 'admin',
            'action': 'ユーザー作成',
            'target': 'new_user@example.com',
            'result': 'success'
        },
        {
            'timestamp': '2024-01-15 09:15:00',
            'user': 'manager1',
            'action': 'プロジェクト編集',
            'target': 'Project Alpha',
            'result': 'success'
        }
    ]

    return render_template('admin/security_log.html',
                         activities=recent_activities)
```

---

### ステップ 9: 権限管理テンプレート

```html
<!-- app/templates/admin/permissions.html -->
{% extends "base.html" %} {% block content %}
<div class="container mt-4">
  <div class="d-flex justify-content-between align-items-center mb-4">
    <h2>🔐 権限管理</h2>
    <div>
      <a
        href="{{ url_for('admin.security_log') }}"
        class="btn btn-outline-info"
      >
        <i class="fas fa-history"></i> セキュリティログ
      </a>
    </div>
  </div>

  <!-- ロール概要 -->
  <div class="row mb-4">
    {% for role, count in user_counts.items() %}
    <div class="col-md-3">
      <div class="card">
        <div class="card-body text-center">
          <h5 class="card-title">{{ role }}</h5>
          <div class="h3 mb-0">{{ count }}</div>
          <div class="text-muted small">ユーザー</div>
        </div>
      </div>
    </div>
    {% endfor %}
  </div>

  <!-- 権限詳細 -->
  {% for role, info in role_permissions.items() %}
  <div class="card mb-4">
    <div class="card-header">
      <div class="d-flex justify-content-between align-items-center">
        <h5 class="mb-0">{{ role }}</h5>
        <span class="badge bg-secondary">{{ user_counts[role] }}名</span>
      </div>
      <small class="text-muted">{{ info.description }}</small>
    </div>
    <div class="card-body">
      <div class="row">
        {% set permission_groups = { 'ユーザー管理': ['USER_VIEW',
        'USER_CREATE', 'USER_EDIT', 'USER_DELETE', 'USER_MANAGE_ROLES'],
        'プロジェクト管理': ['PROJECT_VIEW', 'PROJECT_CREATE', 'PROJECT_EDIT',
        'PROJECT_DELETE', 'PROJECT_MANAGE_MEMBERS'], 'タスク管理': ['TASK_VIEW',
        'TASK_CREATE', 'TASK_EDIT', 'TASK_DELETE', 'TASK_ASSIGN',
        'TASK_CHANGE_STATUS'], 'コメント': ['COMMENT_VIEW', 'COMMENT_CREATE',
        'COMMENT_EDIT', 'COMMENT_DELETE'], 'レポート': ['REPORT_VIEW',
        'REPORT_EXPORT', 'REPORT_VIEW_ALL_USERS'], 'システム管理':
        ['ADMIN_SETTINGS', 'ADMIN_LOGS'] } %} {% for group_name, group_perms in
        permission_groups.items() %}
        <div class="col-md-4 mb-3">
          <h6 class="fw-bold">{{ group_name }}</h6>
          <ul class="list-unstyled">
            {% for perm_name in group_perms %} {% set perm =
            all_permissions[perm_name] %}
            <li class="small">
              {% if perm in info.permissions %}
              <i class="fas fa-check text-success me-1"></i>
              {% else %}
              <i class="fas fa-times text-muted me-1"></i>
              {% endif %} {{ perm.value.split(':')[1] | title }}
            </li>
            {% endfor %}
          </ul>
        </div>
        {% endfor %}
      </div>
    </div>
  </div>
  {% endfor %}

  <!-- セキュリティガイドライン -->
  <div class="card">
    <div class="card-header">
      <h5 class="mb-0">🛡️ セキュリティガイドライン</h5>
    </div>
    <div class="card-body">
      <div class="row">
        <div class="col-md-6">
          <h6>ベストプラクティス</h6>
          <ul>
            <li>最小権限の原則に従う</li>
            <li>定期的な権限監査の実施</li>
            <li>不要なアカウントの無効化</li>
            <li>強力なパスワードポリシーの適用</li>
          </ul>
        </div>
        <div class="col-md-6">
          <h6>リスク軽減策</h6>
          <ul>
            <li>管理者権限の複数人分散</li>
            <li>重要操作のログ記録</li>
            <li>異常アクセスの監視</li>
            <li>退職者のアカウント処理</li>
          </ul>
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

**🔐 権限管理システムの核心価値**

1. **セキュリティ強化**: 適切なアクセス制御でデータ保護
2. **責任の明確化**: ロールベースでの明確な責任分界
3. **監査可能性**: 操作履歴による透明性確保
4. **スケーラビリティ**: 組織拡大に対応できる柔軟な権限設計

</div>

---

<div class="checkpoint">

**✅ 動作確認のチェックポイント**

1. ロールに応じたメニュー表示制御が効いているか
2. 権限のないページへのアクセスが適切にブロックされるか
3. 所有者または権限者のみが編集できるか
4. 権限管理画面が正常に表示されるか

</div>

---

## 今日の成果

```bash
# サーバー起動
task run
```

**確認すること:**

1. 各ロールでログインしてアクセス制御を確認
2. 権限のない操作がブロックされることを確認
3. http://localhost:5000/admin/permissions で権限管理画面を確認
4. ナビゲーションメニューが権限に応じて表示されることを確認

---

## まとめ

- **アクセス制御**: ロールベースの包括的な権限管理
- **セキュリティ**: 適切な権限チェックによるデータ保護
- **ユーザビリティ**: 権限に応じた適切な UI 表示
- **管理機能**: 権限状況を可視化する管理画面

**明日**: デプロイ準備で本番環境への移行準備！

---

**✅ 基本権限管理完成！セキュアで実用的な権限システムが構築できました！**
