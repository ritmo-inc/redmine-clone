# Day 7: 🏠 自分だけのダッシュボード

---

## 今日のゴール

今日の作業完了時には、**ログイン後に表示される美しいダッシュボード**が完成し、自分のタスクの状況が一目で分かるようになります！

---

## なぜこれを学ぶのか？

ダッシュボードは、まるで車のメーターパネルのようなもので、大切な情報を一箇所で確認できる「司令塔」です。

### 🎯 今日作るもの

- 今日のタスク数
- 完了済みタスク数
- 進行中タスク数
- 今週の進捗状況
- 最近のタスク一覧

### 🚀 実用度：★★★★★

完成すると、毎朝ログインして「今日は何をすればいいかな？」がすぐに分かります！

---

## 実装内容

### 1. ダッシュボード用テンプレートの作成

```html
<!-- app/templates/dashboard/index.html -->
{% extends "base.html" %} {% block title %}ダッシュボード{% endblock %} {% block
content %}
<div class="container-fluid mt-4">
  <div class="row">
    <div class="col-12">
      <h1 class="mb-4">
        <i class="fas fa-tachometer-alt me-2"></i>
        {{ current_user.display_name or current_user.name }}さんのダッシュボード
      </h1>
    </div>
  </div>

  <!-- 統計カード -->
  <div class="row mb-4">
    <div class="col-md-3 mb-3">
      <div class="card bg-primary text-white">
        <div class="card-body">
          <div class="d-flex align-items-center">
            <div class="flex-grow-1">
              <h4 class="mb-0">{{ stats.total_tasks }}</h4>
              <p class="mb-0">総タスク数</p>
            </div>
            <div class="fs-1">
              <i class="fas fa-tasks"></i>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="col-md-3 mb-3">
      <div class="card bg-success text-white">
        <div class="card-body">
          <div class="d-flex align-items-center">
            <div class="flex-grow-1">
              <h4 class="mb-0">{{ stats.completed_tasks }}</h4>
              <p class="mb-0">完了済み</p>
            </div>
            <div class="fs-1">
              <i class="fas fa-check-circle"></i>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="col-md-3 mb-3">
      <div class="card bg-warning text-white">
        <div class="card-body">
          <div class="d-flex align-items-center">
            <div class="flex-grow-1">
              <h4 class="mb-0">{{ stats.in_progress_tasks }}</h4>
              <p class="mb-0">進行中</p>
            </div>
            <div class="fs-1">
              <i class="fas fa-clock"></i>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="col-md-3 mb-3">
      <div class="card bg-info text-white">
        <div class="card-body">
          <div class="d-flex align-items-center">
            <div class="flex-grow-1">
              <h4 class="mb-0">{{ completion_rate }}%</h4>
              <p class="mb-0">完了率</p>
            </div>
            <div class="fs-1">
              <i class="fas fa-chart-pie"></i>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- 最近のタスク -->
  <div class="row">
    <div class="col-lg-8 mb-4">
      <div class="card">
        <div class="card-header">
          <h5 class="mb-0">
            <i class="fas fa-list me-2"></i>
            最近のタスク
          </h5>
        </div>
        <div class="card-body">
          {% if recent_tasks %} {% for task in recent_tasks %}
          <div class="d-flex align-items-center border-bottom py-2">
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
                {{ task.project.title if task.project }}
              </small>
            </div>
            <div class="text-end">
              {% if task.status == 'done' %}
              <span class="badge bg-success">完了</span>
              {% elif task.status == 'in_progress' %}
              <span class="badge bg-warning">進行中</span>
              {% else %}
              <span class="badge bg-secondary">未着手</span>
              {% endif %}
            </div>
          </div>
          {% endfor %} {% else %}
          <p class="text-muted text-center py-4">
            まだタスクがありません。
            <a href="{{ url_for('task.create') }}">新しいタスクを作成</a
            >してみましょう！
          </p>
          {% endif %}
        </div>
      </div>
    </div>

    <!-- クイックアクション -->
    <div class="col-lg-4 mb-4">
      <div class="card">
        <div class="card-header">
          <h5 class="mb-0">
            <i class="fas fa-bolt me-2"></i>
            クイックアクション
          </h5>
        </div>
        <div class="card-body">
          <div class="d-grid gap-2">
            <a href="{{ url_for('task.create') }}" class="btn btn-primary">
              <i class="fas fa-plus me-2"></i>
              新しいタスク
            </a>
            <a
              href="{{ url_for('project.create') }}"
              class="btn btn-outline-primary"
            >
              <i class="fas fa-folder-plus me-2"></i>
              新しいプロジェクト
            </a>
            <a
              href="{{ url_for('task.list_tasks') }}"
              class="btn btn-outline-secondary"
            >
              <i class="fas fa-list me-2"></i>
              全タスク表示
            </a>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

### 2. ダッシュボードルートの拡張

```python
# app/routes/main.py の修正
@main_bp.route("/")
@main_bp.route("/home")
@main_bp.route("/dashboard")
def home():
    """
    Day 7: 改良されたダッシュボード
    ユーザーのタスク統計と最近のタスクを表示
    """
    if not current_user.is_authenticated:
        # 未ログインユーザーには Hello World を表示
        return render_template(
            "main/hello_world.html",
            current_time=datetime.now().strftime("%Y年%m月%d日 %H:%M"),
            explanation={
                "what_this_is": "あなたが初めて作った Web アプリケーションです！",
                "how_it_works": "Flask が Python のコードを HTML に変換しています",
                "next_step": "明日は本格的なデータベース機能を作ります"
            },
            achievement={
                "completed": "Flask 環境構築",
                "learned": "Web アプリの基本構造",
                "next": "データベース連携"
            }
        )

    # ログイン済みユーザーにはダッシュボードを表示
    from app.models.task import Task
    from app.models.project import Project
    from sqlalchemy import func

    # 現在のユーザーのタスク統計を計算
    user_tasks = Task.query.filter_by(user_id=current_user.id)

    stats = {
        'total_tasks': user_tasks.count(),
        'completed_tasks': user_tasks.filter_by(status='done').count(),
        'in_progress_tasks': user_tasks.filter_by(status='in_progress').count(),
    }

    # 完了率を計算
    if stats['total_tasks'] > 0:
        completion_rate = round((stats['completed_tasks'] / stats['total_tasks']) * 100)
    else:
        completion_rate = 0

    # 最近のタスク（最新5件）
    recent_tasks = user_tasks.order_by(Task.updated_at.desc()).limit(5).all()

    return render_template(
        "dashboard/index.html",
        stats=stats,
        completion_rate=completion_rate,
        recent_tasks=recent_tasks
    )
```

---

## ポイント解説

### 1. 📊 統計情報の計算

SQLAlchemy を使って、データベースからタスクの件数を効率的に取得します：

```python
# タスクの総数
total_tasks = Task.query.filter_by(user_id=current_user.id).count()

# 完了済みタスク数
completed_tasks = Task.query.filter_by(user_id=current_user.id, status='done').count()
```

### 2. 🎨 Bootstrap のカードコンポーネント

美しい統計表示には Bootstrap のカードを活用：

```html
<div class="card bg-primary text-white">
  <div class="card-body">
    <!-- カードの中身 -->
  </div>
</div>
```

### 3. 🔄 条件分岐で動的表示

Jinja2 テンプレートで、状況に応じて表示を変える：

```html
{% if recent_tasks %}
<!-- タスクがある場合の表示 -->
{% else %}
<!-- タスクがない場合の表示 -->
{% endif %}
```

---

## 今日の成果

開発サーバーを起動して確認してみましょう：

```bash
task run
```

ブラウザで `http://localhost:5000` にアクセス

### ✅ 確認ポイント

1. **ログイン前**：Hello World ページが表示される
2. **ログイン後**：美しいダッシュボードが表示される
3. **統計カード**：タスク数が正しく表示される
4. **最近のタスク**：作成したタスクが一覧で見える
5. **クイックアクション**：各機能へのリンクが動作する

---

## まとめ

- ダッシュボードでユーザーの作業状況を可視化
- SQLAlchemy で効率的なデータ集計
- Bootstrap で美しい統計カード作成
- 条件分岐でユーザー体験を最適化

明日は**プロジェクト管理機能**で、タスクをグループ化して整理できるようにします！
