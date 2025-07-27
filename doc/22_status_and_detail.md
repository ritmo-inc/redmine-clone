# Day 22: ✅ 「状態を管理！」ステータス機能とタスク詳細

---

## 今日のゴール

タスクのステータス管理機能とタスク詳細ページを一緒に実装し、「進捗が一目でわかり、詳細も管理できる」完成度の高いタスク管理システムを作る

---

## なぜこれを学ぶのか？

ステータス管理と詳細ページは密接に関連しています。「今どんな状態で、詳しい情報はどこで確認できるか」が分かることで、実用的なタスク管理アプリになります。

**例え話**: 荷物の配送状況を追跡するアプリのように、「今どこにある？」（ステータス）と「詳しい情報」（詳細ページ）が一緒にわかると安心ですよね。

---

## 実装内容

### 1. ステータス管理機能の強化

```python
# app/models/task.py の既存コードを確認・活用
# TaskStatusクラスが既に実装されているので、それを活用

# ステータス変更のヘルパーメソッドを追加
def can_change_status(self, new_status, user):
    """ステータス変更が可能かチェック"""
    # 基本的なルール
    if not self.can_edit(user):
        return False

    # ビジネスロジック（簡単なルール）
    current = self.status

    # 完了済みタスクは変更不可（シンプルルール）
    if current == TaskStatus.COMPLETED:
        return False

    return True

def update_status(self, new_status, user):
    """ステータスを更新"""
    if not self.can_change_status(new_status, user):
        raise ValueError("ステータスを変更する権限がありません")

    old_status = self.status
    self.status = new_status
    self.updated_at = datetime.utcnow()

    # 完了時の処理
    if new_status == TaskStatus.COMPLETED and old_status != TaskStatus.COMPLETED:
        self.completed_at = datetime.utcnow()
    elif new_status != TaskStatus.COMPLETED:
        self.completed_at = None
```

### 2. タスク詳細ページの改善

```html
<!-- app/templates/task/detail.html の拡張 -->
{% extends "base.html" %} {% block title %}📋 {{ task.title }}{% endblock %} {%
block content %}
<div class="container py-4">
  <!-- パンくずナビ -->
  <nav aria-label="breadcrumb" class="mb-4">
    <ol class="breadcrumb">
      <li class="breadcrumb-item">
        <a href="{{ url_for('main.home') }}">🏠 ホーム</a>
      </li>
      <li class="breadcrumb-item">
        <a href="{{ url_for('project.detail', project_id=task.project.id) }}">
          📁 {{ task.project.name }}
        </a>
      </li>
      <li class="breadcrumb-item active">{{ task.title }}</li>
    </ol>
  </nav>

  <div class="row">
    <!-- メインコンテンツ -->
    <div class="col-lg-8">
      <!-- タスクヘッダー -->
      <div class="card mb-4">
        <div class="card-header">
          <div class="d-flex justify-content-between align-items-start">
            <div class="flex-grow-1">
              <h1 class="h3 mb-2">📋 {{ task.title }}</h1>
              <div class="d-flex align-items-center gap-2">
                <span class="badge bg-{{ task.status.badge_color }}">
                  {{ task.status.label }}
                </span>
                <span class="badge bg-{{ task.priority.badge_color }}">
                  {{ task.priority.label }}
                </span>
                {% if task.due_at %} {% set days_until_due = (task.due_at.date()
                - today().date()).days %} {% if days_until_due < 0 %}
                <span class="badge bg-danger">期限切れ</span>
                {% elif days_until_due == 0 %}
                <span class="badge bg-warning">今日が期限</span>
                {% elif days_until_due <= 3 %}
                <span class="badge bg-warning">期限間近</span>
                {% endif %} {% endif %}
              </div>
            </div>

            <!-- アクションボタン -->
            {% if task.can_edit(current_user) %}
            <div class="dropdown">
              <button
                class="btn btn-outline-secondary dropdown-toggle"
                type="button"
                data-bs-toggle="dropdown"
              >
                ⚙️ アクション
              </button>
              <ul class="dropdown-menu">
                <li>
                  <a
                    class="dropdown-item"
                    href="{{ url_for('task.edit', task_id=task.id) }}"
                  >
                    ✏️ 編集
                  </a>
                </li>
                <li><hr class="dropdown-divider" /></li>

                <!-- ステータス変更 -->
                {% for status in task_statuses %} {% if status != task.status %}
                <li>
                  <form
                    method="POST"
                    action="{{ url_for('task.change_status', task_id=task.id) }}"
                    class="d-inline"
                  >
                    <input
                      type="hidden"
                      name="new_status"
                      value="{{ status.value }}"
                    />
                    <button type="submit" class="dropdown-item">
                      {{ status.label }}に変更
                    </button>
                  </form>
                </li>
                {% endif %} {% endfor %}
              </ul>
            </div>
            {% endif %}
          </div>
        </div>

        <div class="card-body">
          <!-- タスク説明 -->
          {% if task.description %}
          <div class="mb-4">
            <h6 class="text-muted mb-2">📝 説明</h6>
            <div class="bg-light p-3 rounded">{{ task.description|nl2br }}</div>
          </div>
          {% endif %}

          <!-- 作業時間セクション -->
          {% if task.time_spent_minutes %}
          <div class="mb-3">
            <h6 class="text-muted mb-2">⏱️ 総作業時間</h6>
            <div class="d-flex align-items-center">
              <span class="h5 mb-0 text-primary">
                {{ format_time(task.time_spent_minutes) }}
              </span>
              {% if task.can_edit(current_user) %}
              <a
                href="{{ url_for('task.time_tracking', task_id=task.id) }}"
                class="btn btn-sm btn-outline-primary ms-3"
              >
                ⏰ 時間を記録
              </a>
              {% endif %}
            </div>
          </div>
          {% endif %}
        </div>
      </div>

      <!-- タスク詳細情報 -->
      <div class="card mb-4">
        <div class="card-header">
          <h5 class="mb-0">📊 詳細情報</h5>
        </div>
        <div class="card-body">
          <div class="row">
            <div class="col-md-6 mb-3">
              <h6 class="text-muted mb-2">👤 担当者</h6>
              {% if task.assignee %}
              <div class="d-flex align-items-center">
                <span class="badge bg-info me-2">{{ task.assignee.name }}</span>
                {% if task.assignee == current_user %}
                <small class="text-muted">（あなた）</small>
                {% endif %}
              </div>
              {% else %}
              <span class="text-muted">未割当</span>
              {% endif %}
            </div>

            <div class="col-md-6 mb-3">
              <h6 class="text-muted mb-2">📅 期限</h6>
              {% if task.due_at %} {{ task.due_at.strftime('%Y年%m月%d日') }}
              <small class="text-muted">
                （{{ format_due_date_relative(task.due_at) }}）
              </small>
              {% else %}
              <span class="text-muted">未設定</span>
              {% endif %}
            </div>

            <div class="col-md-6 mb-3">
              <h6 class="text-muted mb-2">📈 作成日</h6>
              {{ task.created_at.strftime('%Y年%m月%d日 %H:%M') }}
            </div>

            <div class="col-md-6 mb-3">
              <h6 class="text-muted mb-2">🔄 最終更新</h6>
              {{ task.updated_at.strftime('%Y年%m月%d日 %H:%M') }}
            </div>
          </div>
        </div>
      </div>

      <!-- コメントセクション -->
      <div class="card">
        <div class="card-header">
          <h5 class="mb-0">💬 コメント（{{ task.comments|length }}）</h5>
        </div>
        <div class="card-body">
          {% if task.comments %} {% for comment in task.comments %}
          <div class="border-bottom py-3 {% if not loop.last %}mb-3{% endif %}">
            <div class="d-flex justify-content-between align-items-start mb-2">
              <strong>{{ comment.user.name }}</strong>
              <small class="text-muted">
                {{ comment.created_at.strftime('%Y年%m月%d日 %H:%M') }}
              </small>
            </div>
            <div>{{ comment.content|nl2br }}</div>
          </div>
          {% endfor %} {% else %}
          <p class="text-muted mb-0">まだコメントはありません。</p>
          {% endif %}

          <!-- コメント投稿フォーム -->
          {% if current_user.is_authenticated %}
          <form
            method="POST"
            action="{{ url_for('task.add_comment', task_id=task.id) }}"
            class="mt-4"
          >
            <div class="mb-3">
              <textarea
                class="form-control"
                name="content"
                rows="3"
                placeholder="コメントを入力してください..."
                required
              ></textarea>
            </div>
            <button type="submit" class="btn btn-primary">
              💬 コメント投稿
            </button>
          </form>
          {% endif %}
        </div>
      </div>
    </div>

    <!-- サイドバー -->
    <div class="col-lg-4">
      <!-- プロジェクト情報 -->
      <div class="card mb-4">
        <div class="card-header">
          <h6 class="mb-0">📁 プロジェクト情報</h6>
        </div>
        <div class="card-body">
          <h6>
            <a
              href="{{ url_for('project.detail', project_id=task.project.id) }}"
              class="text-decoration-none"
            >
              {{ task.project.name }}
            </a>
          </h6>
          {% if task.project.description %}
          <small class="text-muted"
            >{{ task.project.description[:100] }}...</small
          >
          {% endif %}
        </div>
      </div>

      <!-- クイックアクション -->
      {% if task.can_edit(current_user) %}
      <div class="card mb-4">
        <div class="card-header">
          <h6 class="mb-0">⚡ クイックアクション</h6>
        </div>
        <div class="card-body">
          <!-- ステータス変更ボタン -->
          {% if task.status != TaskStatus.COMPLETED %}
          <form
            method="POST"
            action="{{ url_for('task.change_status', task_id=task.id) }}"
            class="mb-2"
          >
            <input
              type="hidden"
              name="new_status"
              value="{{ TaskStatus.COMPLETED.value }}"
            />
            <button type="submit" class="btn btn-success btn-sm w-100">
              ✅ 完了にする
            </button>
          </form>
          {% endif %} {% if task.status == TaskStatus.PENDING %}
          <form
            method="POST"
            action="{{ url_for('task.change_status', task_id=task.id) }}"
            class="mb-2"
          >
            <input
              type="hidden"
              name="new_status"
              value="{{ TaskStatus.IN_PROGRESS.value }}"
            />
            <button type="submit" class="btn btn-warning btn-sm w-100">
              🔄 進行中にする
            </button>
          </form>
          {% endif %}
        </div>
      </div>
      {% endif %}

      <!-- 関連タスク -->
      {% if related_tasks %}
      <div class="card">
        <div class="card-header">
          <h6 class="mb-0">🔗 関連タスク</h6>
        </div>
        <div class="card-body">
          {% for related_task in related_tasks %}
          <div class="d-flex justify-content-between align-items-center mb-2">
            <a
              href="{{ url_for('task.detail', task_id=related_task.id) }}"
              class="text-decoration-none small"
            >
              {{ related_task.title[:30] }}...
            </a>
            <span class="badge bg-{{ related_task.status.badge_color }} small">
              {{ related_task.status.label }}
            </span>
          </div>
          {% endfor %}
        </div>
      </div>
      {% endif %}
    </div>
  </div>
</div>
{% endblock %}
```

### 3. ステータス変更ルートの実装

```python
# app/routes/task.py に追加

@task_bp.route("/<int:task_id>/change-status", methods=["POST"])
@login_required
def change_status(task_id):
    """
    タスクのステータスを変更
    """
    task = Task.query.get_or_404(task_id)

    # アクセス権チェック
    if not task.can_edit(current_user):
        flash("このタスクのステータスを変更する権限がありません", "danger")
        return redirect(url_for('task.detail', task_id=task_id))

    new_status_value = request.form.get('new_status')
    if not new_status_value:
        flash("変更するステータスが指定されていません", "danger")
        return redirect(url_for('task.detail', task_id=task_id))

    try:
        # ステータスの値を検証
        new_status = TaskStatus(new_status_value)

        # ステータス変更が可能かチェック
        if not task.can_change_status(new_status, current_user):
            flash("このステータスには変更できません", "warning")
            return redirect(url_for('task.detail', task_id=task_id))

        # ステータス更新
        old_status = task.status
        task.update_status(new_status, current_user)

        db.session.commit()

        # 成功メッセージ
        flash(f"ステータスを「{old_status.label}」から「{new_status.label}」に変更しました", "success")

        # 完了時の特別なメッセージ
        if new_status == TaskStatus.COMPLETED:
            flash("🎉 タスクが完了しました！お疲れさまでした！", "success")

    except ValueError:
        flash("無効なステータスが指定されました", "danger")
    except Exception as e:
        db.session.rollback()
        flash("ステータスの変更に失敗しました", "danger")

    return redirect(url_for('task.detail', task_id=task_id))


def format_due_date_relative(due_date):
    """期限日の相対表示"""
    if not due_date:
        return ""

    today = datetime.now().date()
    due_date = due_date.date() if hasattr(due_date, 'date') else due_date
    days_diff = (due_date - today).days

    if days_diff < 0:
        return f"{abs(days_diff)}日前に期限切れ"
    elif days_diff == 0:
        return "今日が期限"
    elif days_diff == 1:
        return "明日が期限"
    elif days_diff <= 7:
        return f"あと{days_diff}日"
    else:
        return f"あと{days_diff}日"


# テンプレート関数として登録
@task_bp.app_template_global()
def format_time(minutes):
    """分を時間:分形式に変換"""
    if not minutes:
        return "0分"

    hours = minutes // 60
    mins = minutes % 60

    if hours > 0:
        return f"{hours}時間{mins}分" if mins > 0 else f"{hours}時間"
    else:
        return f"{mins}分"
```

---

## ポイント解説

### 1. ステータス管理の重要性

**視覚的な進捗把握**: 色分けされたバッジで一目で状態がわかります。

**チームでの情報共有**: 「誰が何をしているか」が明確になり、重複作業を防げます。

### 2. 詳細ページの情報充実

**必要な情報を一箇所に**: 担当者、期限、作業時間、コメントなど、タスクに関するすべての情報が集約されます。

**アクションの簡素化**: よく使う操作（完了、進行中に変更）をワンクリックで実行可能。

### 3. ユーザー体験の向上

**直感的な操作**: ドロップダウンメニューとボタンで簡単にステータス変更。

**視覚的フィードバック**: 変更後の成功メッセージで操作結果が明確。

---

## 動作確認

### 1. ステータス変更のテスト

1. タスク詳細ページでステータス変更ボタンをクリック
2. 「進行中」から「完了」に変更して成功メッセージを確認
3. 完了後は「完了にする」ボタンが表示されないことを確認

### 2. 詳細情報の表示確認

1. 担当者、期限、作業時間が正しく表示されることを確認
2. 期限が近づいているタスクで警告バッジが表示されることを確認

---

## 今日の成果

🎉 **タスク管理の核心機能が完成！**

**完成した機能**:

- ステータス変更とビジネスルール
- 詳細ページの情報充実
- 期限管理と視覚的警告
- クイックアクション機能

**実用性**: ★★★★★ - 日常的なタスク管理に必須の機能

**明日への期待**: Day 23 ではユーザー管理機能を強化して、チーム運営がさらにスムーズになります！

---

## まとめ

- ステータス管理でタスクの進捗が可視化された
- 詳細ページで情報の一元管理が実現した
- 直感的な操作でユーザビリティが向上した
- ビジネスルールの実装方法を学んだ

**Week 4 の本格開始**: いよいよ最終週！機能の仕上げと実用性の向上に集中していきます。
