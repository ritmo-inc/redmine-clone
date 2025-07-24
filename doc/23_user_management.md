# Day 23: 👥 「チームの仲間！」ユーザー管理の基礎

---

## 今日のゴール

ユーザー一覧表示と基本的なユーザー情報管理機能を完成させ、「チームメンバーが見える化される」システムを作る

---

## なぜこれを学ぶのか？

チームで作業をする際に「誰がいるのか」「誰がどのプロジェクトに参加しているか」を把握することは重要です。メンバーの顔が見えることで、コミュニケーションが生まれやすくなります。

**例え話**: 学校のクラス名簿のように、チームメンバーの一覧があることで「あの人に頼もう」「このプロジェクトには誰が参加してるんだっけ？」がすぐにわかります。

---

## 実装内容

### 1. ユーザー一覧ページの作成

```html
<!-- app/templates/user/index.html -->
{% extends "base.html" %}
{% block title %}👥 ユーザー一覧{% endblock %}

{% block content %}
<div class="container py-4">
  <div class="d-flex justify-content-between align-items-center mb-4">
    <h1>👥 チームメンバー</h1>
    {% if current_user.is_admin %}
    <a href="{{ url_for('user.register') }}" class="btn btn-primary">
      ➕ 新しいメンバーを追加
    </a>
    {% endif %}
  </div>

  <!-- 検索・フィルター -->
  <div class="card mb-4">
    <div class="card-body">
      <form method="GET" class="row g-3">
        <div class="col-md-6">
          <label class="form-label">メンバー検索</label>
          <div class="input-group">
            <input type="text" class="form-control" name="search"
                   value="{{ request.args.get('search', '') }}"
                   placeholder="名前またはメールアドレスで検索...">
            <button class="btn btn-outline-secondary" type="submit">
              🔍 検索
            </button>
          </div>
        </div>
        <div class="col-md-3">
          <label class="form-label">状態</label>
          <select class="form-select" name="status">
            <option value="">すべて</option>
            <option value="active"
                    {% if request.args.get('status') == 'active' %}selected{% endif %}>
              アクティブ
            </option>
            <option value="inactive"
                    {% if request.args.get('status') == 'inactive' %}selected{% endif %}>
              非アクティブ
            </option>
          </select>
        </div>
        <div class="col-md-3 d-flex align-items-end">
          <button type="submit" class="btn btn-primary me-2">適用</button>
          <a href="{{ url_for('user.index') }}" class="btn btn-outline-secondary">
            リセット
          </a>
        </div>
      </form>
    </div>
  </div>

  <!-- 統計情報 -->
  <div class="row mb-4">
    <div class="col-md-3">
      <div class="card text-center">
        <div class="card-body">
          <h3 class="text-primary">{{ stats.total_users }}</h3>
          <small class="text-muted">総メンバー数</small>
        </div>
      </div>
    </div>
    <div class="col-md-3">
      <div class="card text-center">
        <div class="card-body">
          <h3 class="text-success">{{ stats.active_users }}</h3>
          <small class="text-muted">アクティブ</small>
        </div>
      </div>
    </div>
    <div class="col-md-3">
      <div class="card text-center">
        <div class="card-body">
          <h3 class="text-info">{{ stats.recent_logins }}</h3>
          <small class="text-muted">最近ログイン</small>
        </div>
      </div>
    </div>
    <div class="col-md-3">
      <div class="card text-center">
        <div class="card-body">
          <h3 class="text-warning">{{ stats.admin_users }}</h3>
          <small class="text-muted">管理者</small>
        </div>
      </div>
    </div>
  </div>

  <!-- ユーザー一覧 -->
  <div class="row">
    {% for user in users %}
    <div class="col-lg-6 mb-4">
      <div class="card h-100">
        <div class="card-body">
          <div class="d-flex align-items-start">
            <!-- プロフィール画像エリア -->
            <div class="me-3">
              <div class="bg-primary text-white rounded-circle d-flex align-items-center justify-content-center"
                   style="width: 60px; height: 60px; font-size: 24px;">
                {{ user.name[0].upper() }}
              </div>
            </div>

            <!-- ユーザー情報 -->
            <div class="flex-grow-1">
              <div class="d-flex justify-content-between align-items-start mb-2">
                <h5 class="mb-0">
                  <a href="{{ url_for('user.profile', user_id=user.id) }}"
                     class="text-decoration-none">
                    {{ user.name }}
                  </a>
                </h5>

                <!-- ステータスバッジ -->
                <div>
                  {% if user.is_admin %}
                    <span class="badge bg-danger">管理者</span>
                  {% endif %}
                  {% if user.is_active %}
                    <span class="badge bg-success">アクティブ</span>
                  {% else %}
                    <span class="badge bg-secondary">非アクティブ</span>
                  {% endif %}
                </div>
              </div>

              <p class="text-muted mb-2">📧 {{ user.email }}</p>

              <!-- アクティビティ情報 -->
              <div class="row text-center">
                <div class="col-4">
                  <small class="text-muted d-block">参加プロジェクト</small>
                  <strong class="text-primary">{{ user.project_count }}</strong>
                </div>
                <div class="col-4">
                  <small class="text-muted d-block">担当タスク</small>
                  <strong class="text-info">{{ user.task_count }}</strong>
                </div>
                <div class="col-4">
                  <small class="text-muted d-block">最終ログイン</small>
                  <strong class="text-success">
                    {% if user.last_login_at %}
                      {{ format_last_login(user.last_login_at) }}
                    {% else %}
                      未ログイン
                    {% endif %}
                  </strong>
                </div>
              </div>

              <!-- 最近の活動 -->
              {% if user.recent_activity %}
              <div class="mt-3">
                <small class="text-muted">最近の活動:</small>
                <div class="text-truncate">
                  <small>{{ user.recent_activity }}</small>
                </div>
              </div>
              {% endif %}
            </div>
          </div>
        </div>

        <!-- アクションボタン -->
        <div class="card-footer bg-transparent">
          <div class="d-flex justify-content-between">
            <a href="{{ url_for('user.profile', user_id=user.id) }}"
               class="btn btn-outline-primary btn-sm">
              👤 プロフィール
            </a>

            {% if current_user.is_admin and user != current_user %}
            <div class="btn-group">
              <button type="button" class="btn btn-outline-secondary btn-sm dropdown-toggle"
                      data-bs-toggle="dropdown">
                ⚙️ 管理
              </button>
              <ul class="dropdown-menu">
                <li>
                  <a class="dropdown-item"
                     href="{{ url_for('user.edit', user_id=user.id) }}">
                    ✏️ 編集
                  </a>
                </li>
                <li><hr class="dropdown-divider"></li>
                <li>
                  <form method="POST"
                        action="{{ url_for('user.toggle_status', user_id=user.id) }}"
                        class="d-inline">
                    <button type="submit" class="dropdown-item">
                      {% if user.is_active %}
                        🚫 非アクティブにする
                      {% else %}
                        ✅ アクティブにする
                      {% endif %}
                    </button>
                  </form>
                </li>
              </ul>
            </div>
            {% endif %}
          </div>
        </div>
      </div>
    </div>
    {% endfor %}
  </div>

  <!-- ページネーション -->
  {% if pagination.pages > 1 %}
  <nav class="mt-4">
    <ul class="pagination justify-content-center">
      {% if pagination.has_prev %}
      <li class="page-item">
        <a class="page-link"
           href="{{ url_for('user.index', page=pagination.prev_num, **request.args) }}">
          前へ
        </a>
      </li>
      {% endif %}

      {% for page_num in pagination.iter_pages() %}
        {% if page_num %}
          {% if page_num != pagination.page %}
          <li class="page-item">
            <a class="page-link"
               href="{{ url_for('user.index', page=page_num, **request.args) }}">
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

      {% if pagination.has_next %}
      <li class="page-item">
        <a class="page-link"
           href="{{ url_for('user.index', page=pagination.next_num, **request.args) }}">
          次へ
        </a>
      </li>
      {% endif %}
    </ul>
  </nav>
  {% endif %}

  {% if not users %}
  <div class="text-center py-5">
    <div class="text-muted mb-3">
      <i class="fas fa-users fa-3x"></i>
    </div>
    <h5 class="text-muted">検索条件に一致するメンバーが見つかりません</h5>
    <a href="{{ url_for('user.index') }}" class="btn btn-outline-primary">
      すべてのメンバーを表示
    </a>
  </div>
  {% endif %}
</div>
{% endblock %}
```

### 2. ユーザー管理ルートの実装

```python
# app/routes/user.py に追加

@user_bp.route("/")
@login_required
def index():
    """
    ユーザー一覧ページ
    """
    page = request.args.get('page', 1, type=int)
    per_page = 12  # 1ページあたりの表示数

    # 検索・フィルター条件
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '')

    # ベースクエリ
    query = User.query

    # 検索条件の適用
    if search:
        query = query.filter(
            (User.name.ilike(f'%{search}%')) |
            (User.email.ilike(f'%{search}%'))
        )

    # ステータス条件の適用
    if status == 'active':
        query = query.filter(User.is_active == True)
    elif status == 'inactive':
        query = query.filter(User.is_active == False)

    # ソート（管理者優先、その後は名前順）
    query = query.order_by(User.is_admin.desc(), User.name.asc())

    # ページネーション
    pagination = query.paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )
    users = pagination.items

    # 各ユーザーの統計情報を取得
    for user in users:
        # プロジェクト参加数
        user.project_count = Project.query.filter(
            (Project.created_by == user.id) |
            (Project.members.any(id=user.id))
        ).count()

        # 担当タスク数
        user.task_count = Task.query.filter_by(assignee_id=user.id).count()

        # 最近の活動（直近のタスク更新）
        recent_task = Task.query.filter_by(assignee_id=user.id)\
            .order_by(Task.updated_at.desc()).first()
        if recent_task:
            user.recent_activity = f"「{recent_task.title[:20]}...」を更新"
        else:
            user.recent_activity = None

    # 全体統計
    stats = {
        'total_users': User.query.count(),
        'active_users': User.query.filter_by(is_active=True).count(),
        'recent_logins': User.query.filter(
            User.last_login_at >= datetime.utcnow() - timedelta(days=7)
        ).count(),
        'admin_users': User.query.filter_by(is_admin=True).count()
    }

    return render_template(
        'user/index.html',
        users=users,
        pagination=pagination,
        stats=stats
    )


@user_bp.route("/<int:user_id>/profile")
@login_required
def profile(user_id):
    """
    ユーザープロフィールページ
    """
    user = User.query.get_or_404(user_id)

    # プライバシー設定のチェック
    # 自分自身または管理者のみ詳細プロフィールを閲覧可能
    can_view_details = (user == current_user) or current_user.is_admin

    # 基本統計の取得
    stats = {
        'total_tasks': Task.query.filter_by(assignee_id=user.id).count(),
        'completed_tasks': Task.query.filter_by(
            assignee_id=user.id,
            status=TaskStatus.COMPLETED
        ).count(),
        'active_projects': Project.query.filter(
            (Project.created_by == user.id) |
            (Project.members.any(id=user.id))
        ).count()
    }

    # 最近のタスク（直近10件）
    recent_tasks = Task.query.filter_by(assignee_id=user.id)\
        .order_by(Task.updated_at.desc())\
        .limit(10).all()

    # 参加プロジェクト
    projects = Project.query.filter(
        (Project.created_by == user.id) |
        (Project.members.any(id=user.id))
    ).all()

    return render_template(
        'user/profile.html',
        user=user,
        stats=stats,
        recent_tasks=recent_tasks,
        projects=projects,
        can_view_details=can_view_details
    )


@user_bp.route("/<int:user_id>/toggle-status", methods=["POST"])
@login_required
def toggle_status(user_id):
    """
    ユーザーのアクティブ状態を切り替え（管理者のみ）
    """
    if not current_user.is_admin:
        flash("この操作を実行する権限がありません", "danger")
        return redirect(url_for('user.index'))

    user = User.query.get_or_404(user_id)

    # 自分自身の状態は変更不可
    if user == current_user:
        flash("自分自身のステータスは変更できません", "warning")
        return redirect(url_for('user.index'))

    try:
        user.is_active = not user.is_active
        db.session.commit()

        status_text = "アクティブ" if user.is_active else "非アクティブ"
        flash(f"「{user.name}」を{status_text}に変更しました", "success")

    except Exception as e:
        db.session.rollback()
        flash("ステータスの変更に失敗しました", "danger")

    return redirect(url_for('user.index'))


def format_last_login(last_login):
    """最終ログイン時刻の相対表示"""
    if not last_login:
        return "未ログイン"

    now = datetime.utcnow()
    diff = now - last_login

    if diff.days > 30:
        return "1ヶ月以上前"
    elif diff.days > 7:
        return f"{diff.days}日前"
    elif diff.days > 0:
        return f"{diff.days}日前"
    elif diff.seconds > 3600:
        hours = diff.seconds // 3600
        return f"{hours}時間前"
    elif diff.seconds > 60:
        minutes = diff.seconds // 60
        return f"{minutes}分前"
    else:
        return "たった今"


# テンプレート関数として登録
@user_bp.app_template_global()
def format_last_login(last_login):
    return format_last_login(last_login)
```

### 3. ユーザープロフィールページ

```html
<!-- app/templates/user/profile.html -->
{% extends "base.html" %} {% block title %}👤 {{ user.name }} のプロフィール{%
endblock %} {% block content %}
<div class="container py-4">
  <!-- パンくずナビ -->
  <nav aria-label="breadcrumb" class="mb-4">
    <ol class="breadcrumb">
      <li class="breadcrumb-item">
        <a href="{{ url_for('main.home') }}">🏠 ホーム</a>
      </li>
      <li class="breadcrumb-item">
        <a href="{{ url_for('user.index') }}">👥 メンバー</a>
      </li>
      <li class="breadcrumb-item active">{{ user.name }}</li>
    </ol>
  </nav>

  <div class="row">
    <!-- プロフィール情報 -->
    <div class="col-lg-4">
      <div class="card mb-4">
        <div class="card-body text-center">
          <!-- プロフィール画像 -->
          <div
            class="bg-primary text-white rounded-circle d-inline-flex align-items-center justify-content-center mb-3"
            style="width: 100px; height: 100px; font-size: 48px;"
          >
            {{ user.name[0].upper() }}
          </div>

          <h4>{{ user.name }}</h4>
          <p class="text-muted">{{ user.email }}</p>

          <!-- ステータスバッジ -->
          <div class="mb-3">
            {% if user.is_admin %}
            <span class="badge bg-danger">管理者</span>
            {% endif %} {% if user.is_active %}
            <span class="badge bg-success">アクティブ</span>
            {% else %}
            <span class="badge bg-secondary">非アクティブ</span>
            {% endif %}
          </div>

          <!-- アクションボタン -->
          {% if user == current_user %}
          <a href="{{ url_for('user.edit_profile') }}" class="btn btn-primary">
            ✏️ プロフィール編集
          </a>
          {% elif current_user.is_admin %}
          <a
            href="{{ url_for('user.edit', user_id=user.id) }}"
            class="btn btn-outline-primary"
          >
            ⚙️ 管理
          </a>
          {% endif %}
        </div>
      </div>

      <!-- 活動統計 -->
      <div class="card">
        <div class="card-header">
          <h6 class="mb-0">📊 活動統計</h6>
        </div>
        <div class="card-body">
          <div class="row text-center">
            <div class="col-12 mb-3">
              <h4 class="text-primary">{{ stats.total_tasks }}</h4>
              <small class="text-muted">総担当タスク</small>
            </div>
            <div class="col-6">
              <h5 class="text-success">{{ stats.completed_tasks }}</h5>
              <small class="text-muted">完了済み</small>
            </div>
            <div class="col-6">
              <h5 class="text-info">{{ stats.active_projects }}</h5>
              <small class="text-muted">参加プロジェクト</small>
            </div>
          </div>

          <!-- 完了率 -->
          {% if stats.total_tasks > 0 %}
          <div class="mt-3">
            {% set completion_rate = (stats.completed_tasks / stats.total_tasks
            * 100)|round(1) %}
            <div class="d-flex justify-content-between align-items-center mb-1">
              <small>完了率</small>
              <small>{{ completion_rate }}%</small>
            </div>
            <div class="progress">
              <div
                class="progress-bar bg-success"
                style="width: {{ completion_rate }}%"
              ></div>
            </div>
          </div>
          {% endif %}
        </div>
      </div>
    </div>

    <!-- メインコンテンツ -->
    <div class="col-lg-8">
      <!-- 最近のタスク -->
      <div class="card mb-4">
        <div class="card-header">
          <h5 class="mb-0">📋 最近のタスク</h5>
        </div>
        <div class="card-body">
          {% if recent_tasks %} {% for task in recent_tasks %}
          <div
            class="d-flex justify-content-between align-items-center border-bottom py-3 {% if loop.last %}border-0{% endif %}"
          >
            <div class="flex-grow-1">
              <h6 class="mb-1">
                <a
                  href="{{ url_for('task.detail', task_id=task.id) }}"
                  class="text-decoration-none"
                >
                  {{ task.title }}
                </a>
              </h6>
              <small class="text-muted">
                {{ task.project.name }} • {{
                task.updated_at.strftime('%Y年%m月%d日') }}
              </small>
            </div>
            <span class="badge bg-{{ task.status.badge_color }}">
              {{ task.status.label }}
            </span>
          </div>
          {% endfor %} {% else %}
          <p class="text-muted text-center py-3">担当タスクはありません</p>
          {% endif %}
        </div>
      </div>

      <!-- 参加プロジェクト -->
      <div class="card">
        <div class="card-header">
          <h5 class="mb-0">📁 参加プロジェクト</h5>
        </div>
        <div class="card-body">
          {% if projects %}
          <div class="row">
            {% for project in projects %}
            <div class="col-md-6 mb-3">
              <div class="card border">
                <div class="card-body">
                  <h6 class="card-title">
                    <a
                      href="{{ url_for('project.detail', project_id=project.id) }}"
                      class="text-decoration-none"
                    >
                      {{ project.name }}
                    </a>
                  </h6>
                  {% if project.description %}
                  <p class="card-text small text-muted">
                    {{ project.description[:80] }}...
                  </p>
                  {% endif %}
                  <div class="d-flex justify-content-between">
                    <small class="text-muted">
                      {% if project.created_by == user.id %} 管理者 {% else %}
                      メンバー {% endif %}
                    </small>
                    <small class="text-muted">
                      {{ project.tasks|length }}タスク
                    </small>
                  </div>
                </div>
              </div>
            </div>
            {% endfor %}
          </div>
          {% else %}
          <p class="text-muted text-center py-3">
            参加しているプロジェクトはありません
          </p>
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

### 1. ユーザー一覧の設計思想

**カード型レイアウト**: 各メンバーの情報を見やすくカード形式で表示し、プロフィール画像の代わりにイニシャルを使用。

**統計情報の可視化**: 参加プロジェクト数、担当タスク数などで各メンバーの活動レベルを把握可能。

### 2. 権限管理の基礎

**プライバシー配慮**: 詳細情報は本人と管理者のみが閲覧可能。

**段階的な権限**: 管理者には特別な操作（ステータス変更など）を提供。

### 3. 検索・フィルター機能

**実用的な検索**: 名前とメールアドレスでの検索で、大きなチームでもメンバーを素早く発見。

**状態管理**: アクティブ/非アクティブの切り替えで、現在活動中のメンバーを把握。

---

## 動作確認

### 1. ユーザー一覧の表示確認

1. `/users/` にアクセスしてメンバー一覧が表示されることを確認
2. 検索機能で特定のメンバーを検索できることを確認
3. 統計情報が正しく計算されていることを確認

### 2. プロフィールページの確認

1. メンバーのプロフィールページで基本情報が表示されることを確認
2. 権限に応じてアクションボタンが適切に表示されることを確認

---

## 今日の成果

🎉 **チーム管理の基盤が完成！**

**完成した機能**:

- ユーザー一覧とプロフィール表示
- 検索・フィルター機能
- 基本的な権限管理
- 活動統計の可視化

**実用性**: ★★★★☆ - チーム運営に必要な基本機能

**明日への期待**: Day 24 では権限管理システムを強化して、より柔軟なチーム運営が可能になります！

---

## まとめ

- ユーザー一覧でチームメンバーが可視化された
- プロフィールページで個人の活動状況が把握できるようになった
- 検索・フィルター機能で大きなチームにも対応
- 権限管理の基礎概念を実装した

**チームワークの促進**: メンバーの顔が見えることで、コミュニケーションと協力が生まれやすくなります！
