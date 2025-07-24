# Day 24: 🔑 「役割分担！」権限管理システム

---

## 今日のゴール

プロジェクト管理者とメンバーの基本的な権限設定システムを完成させ、「管理者」という特別感を味わえる機能を作る

---

## なぜこれを学ぶのか？

チームで作業する際に「誰が何をできるのか」を明確にすることは重要です。プロジェクトリーダーには編集権限を、メンバーには閲覧権限を与えることで、責任の所在が明確になり、誤操作を防げます。

**例え話**: 会社の組織図のように、「部長は承認権限あり」「一般社員は提案のみ」といった役割分担があることで、スムーズな業務運営が可能になります。

---

## 実装内容

### 1. 権限管理の基本概念実装

```python
# app/models/permission.py
"""
Day 24: 権限管理システム

【初心者向け解説】
プロジェクトやタスクに対する操作権限を管理します。

基本的な権限レベル:
- ADMIN: システム管理者（すべて可能）
- PROJECT_OWNER: プロジェクト作成者（そのプロジェクト内はすべて可能）
- PROJECT_MEMBER: プロジェクトメンバー（タスク編集可能）
- VIEWER: 閲覧のみ（読み取り専用）
"""

from enum import Enum
from typing import Optional

class PermissionLevel(Enum):
    """権限レベルの定義"""
    ADMIN = "admin"              # システム管理者
    PROJECT_OWNER = "owner"      # プロジェクト管理者
    PROJECT_MEMBER = "member"    # プロジェクトメンバー
    VIEWER = "viewer"            # 閲覧者

    @property
    def label(self):
        """権限レベルの表示名"""
        labels = {
            self.ADMIN: "システム管理者",
            self.PROJECT_OWNER: "プロジェクト管理者",
            self.PROJECT_MEMBER: "メンバー",
            self.VIEWER: "閲覧者"
        }
        return labels.get(self, "不明")

    @property
    def badge_color(self):
        """権限レベルのバッジ色"""
        colors = {
            self.ADMIN: "danger",
            self.PROJECT_OWNER: "warning",
            self.PROJECT_MEMBER: "primary",
            self.VIEWER: "secondary"
        }
        return colors.get(self, "secondary")


class Permission:
    """権限チェック用のヘルパークラス"""

    @staticmethod
    def can_view_project(user, project) -> bool:
        """プロジェクトを閲覧できるか"""
        if not user or not user.is_authenticated:
            return False

        # システム管理者は全て閲覧可能
        if user.is_admin:
            return True

        # プロジェクト作成者は閲覧可能
        if project.created_by == user.id:
            return True

        # プロジェクトメンバーは閲覧可能
        if user in project.members:
            return True

        return False

    @staticmethod
    def can_edit_project(user, project) -> bool:
        """プロジェクトを編集できるか"""
        if not user or not user.is_authenticated:
            return False

        # システム管理者は全て編集可能
        if user.is_admin:
            return True

        # プロジェクト作成者は編集可能
        if project.created_by == user.id:
            return True

        return False

    @staticmethod
    def can_manage_project_members(user, project) -> bool:
        """プロジェクトメンバーを管理できるか"""
        if not user or not user.is_authenticated:
            return False

        # システム管理者とプロジェクト作成者のみ
        return user.is_admin or project.created_by == user.id

    @staticmethod
    def can_create_task(user, project) -> bool:
        """プロジェクト内でタスクを作成できるか"""
        if not user or not user.is_authenticated:
            return False

        # プロジェクトを閲覧できる場合はタスク作成も可能
        return Permission.can_view_project(user, project)

    @staticmethod
    def can_edit_task(user, task) -> bool:
        """タスクを編集できるか"""
        if not user or not user.is_authenticated:
            return False

        # システム管理者は全て編集可能
        if user.is_admin:
            return True

        # プロジェクト作成者は編集可能
        if task.project.created_by == user.id:
            return True

        # タスクの担当者は編集可能
        if task.assignee_id == user.id:
            return True

        # プロジェクトメンバーは編集可能
        if user in task.project.members:
            return True

        return False

    @staticmethod
    def get_user_permission_level(user, project) -> Optional[PermissionLevel]:
        """ユーザーのプロジェクトに対する権限レベルを取得"""
        if not user or not user.is_authenticated:
            return None

        if user.is_admin:
            return PermissionLevel.ADMIN

        if project.created_by == user.id:
            return PermissionLevel.PROJECT_OWNER

        if user in project.members:
            return PermissionLevel.PROJECT_MEMBER

        return PermissionLevel.VIEWER
```

### 2. プロジェクトメンバー管理ページの作成

```html
<!-- app/templates/project/members.html -->
{% extends "base.html" %} {% block title %}👥 {{ project.name }} -
メンバー管理{% endblock %} {% block content %}
<div class="container py-4">
  <!-- パンくずナビ -->
  <nav aria-label="breadcrumb" class="mb-4">
    <ol class="breadcrumb">
      <li class="breadcrumb-item">
        <a href="{{ url_for('main.home') }}">🏠 ホーム</a>
      </li>
      <li class="breadcrumb-item">
        <a href="{{ url_for('project.detail', project_id=project.id) }}">
          📁 {{ project.name }}
        </a>
      </li>
      <li class="breadcrumb-item active">メンバー管理</li>
    </ol>
  </nav>

  <div class="d-flex justify-content-between align-items-center mb-4">
    <h1>👥 {{ project.name }} - メンバー管理</h1>
    {% if can_manage_members %}
    <button
      type="button"
      class="btn btn-primary"
      data-bs-toggle="modal"
      data-bs-target="#addMemberModal"
    >
      ➕ メンバーを追加
    </button>
    {% endif %}
  </div>

  <!-- 権限説明 -->
  <div class="alert alert-info mb-4">
    <h6 class="alert-heading">💡 権限について</h6>
    <ul class="mb-0">
      <li>
        <strong>管理者</strong>:
        プロジェクトの全ての操作が可能（編集、削除、メンバー管理）
      </li>
      <li><strong>メンバー</strong>: タスクの作成、編集、コメント投稿が可能</li>
      <li><strong>閲覧者</strong>: プロジェクトとタスクの閲覧のみ可能</li>
    </ul>
  </div>

  <!-- メンバー一覧 -->
  <div class="row">
    <!-- プロジェクト管理者 -->
    <div class="col-12 mb-4">
      <div class="card">
        <div class="card-header bg-warning text-dark">
          <h5 class="mb-0">👑 プロジェクト管理者</h5>
        </div>
        <div class="card-body">
          <div class="d-flex align-items-center">
            <div class="me-3">
              <div
                class="bg-warning text-dark rounded-circle d-flex align-items-center justify-content-center"
                style="width: 50px; height: 50px; font-size: 20px;"
              >
                {{ project.owner.name[0].upper() }}
              </div>
            </div>
            <div class="flex-grow-1">
              <h6 class="mb-1">{{ project.owner.name }}</h6>
              <small class="text-muted">{{ project.owner.email }}</small>
            </div>
            <div>
              <span class="badge bg-warning text-dark">管理者</span>
              {% if project.owner == current_user %}
              <span class="badge bg-info">あなた</span>
              {% endif %}
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- プロジェクトメンバー -->
    {% if project.members %}
    <div class="col-12 mb-4">
      <div class="card">
        <div class="card-header bg-primary text-white">
          <h5 class="mb-0">👥 メンバー（{{ project.members|length }}人）</h5>
        </div>
        <div class="card-body">
          {% for member in project.members %}
          <div
            class="d-flex align-items-center justify-content-between border-bottom py-3 {% if loop.last %}border-0{% endif %}"
          >
            <div class="d-flex align-items-center">
              <div class="me-3">
                <div
                  class="bg-primary text-white rounded-circle d-flex align-items-center justify-content-center"
                  style="width: 45px; height: 45px; font-size: 18px;"
                >
                  {{ member.name[0].upper() }}
                </div>
              </div>
              <div>
                <h6 class="mb-1">{{ member.name }}</h6>
                <small class="text-muted">{{ member.email }}</small>
                {% if member.last_login_at %}
                <div>
                  <small class="text-success">
                    最終ログイン: {{ format_last_login(member.last_login_at) }}
                  </small>
                </div>
                {% endif %}
              </div>
            </div>
            <div class="d-flex align-items-center">
              <span class="badge bg-primary me-2">メンバー</span>
              {% if member == current_user %}
              <span class="badge bg-info me-2">あなた</span>
              {% endif %} {% if can_manage_members and member != current_user %}
              <div class="dropdown">
                <button
                  class="btn btn-outline-secondary btn-sm dropdown-toggle"
                  type="button"
                  data-bs-toggle="dropdown"
                >
                  ⚙️
                </button>
                <ul class="dropdown-menu">
                  <li>
                    <form
                      method="POST"
                      action="{{ url_for('project.remove_member', project_id=project.id, user_id=member.id) }}"
                      onsubmit="return confirm('{{ member.name }}をプロジェクトから除外しますか？')"
                    >
                      <button type="submit" class="dropdown-item text-danger">
                        🚫 プロジェクトから除外
                      </button>
                    </form>
                  </li>
                </ul>
              </div>
              {% endif %}
            </div>
          </div>
          {% endfor %}
        </div>
      </div>
    </div>
    {% endif %}

    <!-- メンバーがいない場合 -->
    {% if not project.members %}
    <div class="col-12">
      <div class="text-center py-5">
        <div class="text-muted mb-3">
          <i class="fas fa-users fa-3x"></i>
        </div>
        <h5 class="text-muted">まだメンバーが追加されていません</h5>
        <p class="text-muted">
          チームメンバーを追加してプロジェクトを始めましょう！
        </p>
        {% if can_manage_members %}
        <button
          type="button"
          class="btn btn-primary"
          data-bs-toggle="modal"
          data-bs-target="#addMemberModal"
        >
          ➕ 最初のメンバーを追加
        </button>
        {% endif %}
      </div>
    </div>
    {% endif %}
  </div>
</div>

<!-- メンバー追加モーダル -->
{% if can_manage_members %}
<div class="modal fade" id="addMemberModal" tabindex="-1">
  <div class="modal-dialog">
    <div class="modal-content">
      <div class="modal-header">
        <h5 class="modal-title">👥 メンバーを追加</h5>
        <button
          type="button"
          class="btn-close"
          data-bs-dismiss="modal"
        ></button>
      </div>
      <form
        method="POST"
        action="{{ url_for('project.add_member', project_id=project.id) }}"
      >
        <div class="modal-body">
          <div class="mb-3">
            <label class="form-label">追加するユーザー</label>
            <select class="form-select" name="user_id" required>
              <option value="">ユーザーを選択してください</option>
              {% for user in available_users %}
              <option value="{{ user.id }}">
                {{ user.name }} ({{ user.email }})
              </option>
              {% endfor %}
            </select>
            {% if not available_users %}
            <small class="text-muted">追加可能なユーザーがいません</small>
            {% endif %}
          </div>

          <div class="alert alert-info">
            <small>
              <strong>注意:</strong>
              追加されたユーザーは「メンバー」権限でプロジェクトに参加します。
              タスクの作成・編集・コメント投稿が可能になります。
            </small>
          </div>
        </div>
        <div class="modal-footer">
          <button
            type="button"
            class="btn btn-secondary"
            data-bs-dismiss="modal"
          >
            キャンセル
          </button>
          <button
            type="submit"
            class="btn btn-primary"
            {%
            if
            not
            available_users
            %}disabled{%
            endif
            %}
          >
            ➕ メンバーを追加
          </button>
        </div>
      </form>
    </div>
  </div>
</div>
{% endif %} {% endblock %}
```

### 3. 権限管理ルートの実装

```python
# app/routes/project.py に追加

@project_bp.route("/<int:project_id>/members")
@login_required
def members(project_id):
    """
    プロジェクトメンバー管理ページ
    """
    project = Project.query.get_or_404(project_id)

    # プロジェクトへのアクセス権チェック
    if not Permission.can_view_project(current_user, project):
        flash("このプロジェクトにアクセスする権限がありません", "danger")
        return redirect(url_for('main.home'))

    # メンバー管理権限の確認
    can_manage_members = Permission.can_manage_project_members(current_user, project)

    # 追加可能なユーザー一覧（既存メンバー以外）
    available_users = []
    if can_manage_members:
        existing_member_ids = [member.id for member in project.members]
        existing_member_ids.append(project.created_by)  # 管理者も除外

        available_users = User.query.filter(
            ~User.id.in_(existing_member_ids),
            User.is_active == True
        ).order_by(User.name).all()

    return render_template(
        'project/members.html',
        project=project,
        can_manage_members=can_manage_members,
        available_users=available_users
    )


@project_bp.route("/<int:project_id>/add-member", methods=["POST"])
@login_required
def add_member(project_id):
    """
    プロジェクトにメンバーを追加
    """
    project = Project.query.get_or_404(project_id)

    # メンバー管理権限チェック
    if not Permission.can_manage_project_members(current_user, project):
        flash("メンバーを管理する権限がありません", "danger")
        return redirect(url_for('project.detail', project_id=project_id))

    user_id = request.form.get('user_id', type=int)
    if not user_id:
        flash("追加するユーザーを選択してください", "warning")
        return redirect(url_for('project.members', project_id=project_id))

    user = User.query.get_or_404(user_id)

    # 既にメンバーかどうかチェック
    if user in project.members or user.id == project.created_by:
        flash(f"「{user.name}」は既にプロジェクトのメンバーです", "warning")
        return redirect(url_for('project.members', project_id=project_id))

    try:
        project.members.append(user)
        db.session.commit()

        flash(f"✅ 「{user.name}」をプロジェクトメンバーに追加しました", "success")

    except Exception as e:
        db.session.rollback()
        flash("メンバーの追加に失敗しました", "danger")

    return redirect(url_for('project.members', project_id=project_id))


@project_bp.route("/<int:project_id>/remove-member/<int:user_id>", methods=["POST"])
@login_required
def remove_member(project_id, user_id):
    """
    プロジェクトからメンバーを除外
    """
    project = Project.query.get_or_404(project_id)
    user = User.query.get_or_404(user_id)

    # メンバー管理権限チェック
    if not Permission.can_manage_project_members(current_user, project):
        flash("メンバーを管理する権限がありません", "danger")
        return redirect(url_for('project.detail', project_id=project_id))

    # 自分自身は除外不可
    if user == current_user:
        flash("自分自身をプロジェクトから除外することはできません", "warning")
        return redirect(url_for('project.members', project_id=project_id))

    # プロジェクト管理者は除外不可
    if user.id == project.created_by:
        flash("プロジェクト管理者を除外することはできません", "warning")
        return redirect(url_for('project.members', project_id=project_id))

    try:
        if user in project.members:
            project.members.remove(user)
            db.session.commit()

            flash(f"「{user.name}」をプロジェクトから除外しました", "info")
        else:
            flash(f"「{user.name}」はプロジェクトメンバーではありません", "warning")

    except Exception as e:
        db.session.rollback()
        flash("メンバーの除外に失敗しました", "danger")

    return redirect(url_for('project.members', project_id=project_id))


# プロジェクト詳細ページに権限情報を追加
@project_bp.route("/<int:project_id>/")
@login_required
def detail(project_id):
    """プロジェクト詳細ページ（権限情報付き）"""
    project = Project.query.get_or_404(project_id)

    # アクセス権チェック
    if not Permission.can_view_project(current_user, project):
        flash("このプロジェクトにアクセスする権限がありません", "danger")
        return redirect(url_for('main.home'))

    # ユーザーの権限レベルを取得
    user_permission = Permission.get_user_permission_level(current_user, project)

    # 各種権限フラグ
    permissions = {
        'can_edit': Permission.can_edit_project(current_user, project),
        'can_manage_members': Permission.can_manage_project_members(current_user, project),
        'can_create_task': Permission.can_create_task(current_user, project),
    }

    # タスク一覧（権限に応じてフィルタリング）
    tasks = Task.query.filter_by(project_id=project_id).order_by(Task.created_at.desc()).all()

    # 統計情報
    stats = {
        'total_tasks': len(tasks),
        'completed_tasks': len([t for t in tasks if t.status == TaskStatus.COMPLETED]),
        'in_progress_tasks': len([t for t in tasks if t.status == TaskStatus.IN_PROGRESS]),
        'total_members': len(project.members) + 1  # +1 for owner
    }

    return render_template(
        'project/detail.html',
        project=project,
        tasks=tasks,
        stats=stats,
        user_permission=user_permission,
        permissions=permissions
    )
```

---

## ポイント解説

### 1. 権限システムの設計思想

**段階的な権限**: システム管理者 > プロジェクト管理者 > メンバー > 閲覧者の階層構造。

**最小権限の原則**: 必要最小限の権限のみを付与し、セキュリティを確保。

### 2. 実用的な権限管理

**直感的な権限名**: 「管理者」「メンバー」など、誰でも理解しやすい名称を使用。

**視覚的な権限表示**: バッジの色分けで権限レベルが一目でわかる。

### 3. ユーザビリティの配慮

**安全な操作**: 重要な操作（メンバー除外など）には確認ダイアログを表示。

**権限説明**: 各権限で何ができるかを明確に説明。

---

## 動作確認

### 1. 権限レベルの確認

1. プロジェクト管理者でログインしてメンバー管理ページにアクセス
2. メンバーを追加・除外できることを確認
3. 一般メンバーでは管理機能が表示されないことを確認

### 2. アクセス制御の確認

1. プロジェクトメンバー以外のユーザーでアクセスして、適切にブロックされることを確認
2. 権限に応じて表示される機能が変わることを確認

---

## 今日の成果

🎉 **権限管理システムが完成！**

**完成した機能**:

- 段階的な権限レベル設定
- プロジェクトメンバー管理
- アクセス制御とセキュリティ
- 権限に応じた UI 表示制御

**実用性**: ★★★★☆ - チーム運営に必要な基本的な権限管理

**明日への期待**: Day 25 ではエラーハンドリングを強化して、より安定したアプリケーションにします！

---

## まとめ

- 階層的な権限システムを実装した
- プロジェクトメンバーの管理機能を作成した
- セキュリティを考慮したアクセス制御を実現した
- 権限に応じた UI の表示制御を学んだ

**責任の明確化**: 権限システムにより、誰が何をできるかが明確になり、安全で効率的なチーム運営が可能になりました！
