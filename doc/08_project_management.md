# Day 8: 👥 「みんなでやろう！」プロジェクト管理機能

---

## 今日のゴール

今日の作業完了時には、**プロジェクトを作成・管理**できるようになり、タスクをプロジェクトごとに整理できる実用的な機能が完成します！

---

## なぜこれを学ぶのか？

プロジェクト機能は、まるで「フォルダ」のようにタスクを整理する仕組みです。

### 🎯 今日作るもの

- プロジェクト一覧表示
- 新しいプロジェクト作成
- プロジェクト詳細ページ
- プロジェクト編集・削除機能

### 🚀 実用度：★★★★★

「仕事」「プライベート」「勉強」など、生活の様々な分野でタスクを整理できます！

---

## 実装内容

### 1. プロジェクト一覧ページの作成

```html
<!-- app/templates/project/list.html -->
{% extends "base.html" %} {% block title %}プロジェクト一覧{% endblock %} {%
block content %}
<div class="container mt-4">
  <div class="d-flex justify-content-between align-items-center mb-4">
    <h1>
      <i class="fas fa-folder me-2"></i>
      プロジェクト一覧
    </h1>
    <a href="{{ url_for('project.create') }}" class="btn btn-primary">
      <i class="fas fa-plus me-1"></i>
      新しいプロジェクト
    </a>
  </div>

  {% if projects %}
  <div class="row">
    {% for project in projects %}
    <div class="col-md-6 col-lg-4 mb-4">
      <div class="card h-100">
        <div class="card-body">
          <h5 class="card-title">
            <a
              href="{{ url_for('project.detail', project_id=project.id) }}"
              class="text-decoration-none"
            >
              {{ project.title }}
            </a>
          </h5>

          {% if project.description %}
          <p class="card-text text-muted">
            {{ project.description[:100] }} {% if project.description|length >
            100 %}...{% endif %}
          </p>
          {% endif %}

          <div class="row text-center">
            <div class="col-4">
              <small class="text-muted">タスク数</small><br />
              <strong>{{ project.task_count }}</strong>
            </div>
            <div class="col-4">
              <small class="text-muted">完了</small><br />
              <strong class="text-success"
                >{{ project.completed_tasks }}</strong
              >
            </div>
            <div class="col-4">
              <small class="text-muted">進捗</small><br />
              <strong class="text-info">{{ project.completion_rate }}%</strong>
            </div>
          </div>

          <!-- 進捗バー -->
          <div class="mt-3">
            <div class="progress">
              <div
                class="progress-bar"
                style="width: {{ project.completion_rate }}%"
                aria-valuenow="{{ project.completion_rate }}"
                aria-valuemin="0"
                aria-valuemax="100"
              ></div>
            </div>
          </div>
        </div>

        <div class="card-footer bg-transparent">
          <div class="d-flex justify-content-between">
            <small class="text-muted">
              作成: {{ project.created_at.strftime('%m/%d') }}
            </small>
            <div>
              <a
                href="{{ url_for('project.edit', project_id=project.id) }}"
                class="btn btn-sm btn-outline-primary"
              >
                <i class="fas fa-edit"></i>
              </a>
              <button
                class="btn btn-sm btn-outline-danger"
                onclick="confirmDelete({{ project.id }}, '{{ project.title }}')"
              >
                <i class="fas fa-trash"></i>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
    {% endfor %}
  </div>
  {% else %}
  <div class="text-center py-5">
    <i class="fas fa-folder-open fa-3x text-muted mb-3"></i>
    <h3 class="text-muted">プロジェクトがありません</h3>
    <p class="text-muted">
      最初のプロジェクトを作成して、タスクを整理しましょう！
    </p>
    <a href="{{ url_for('project.create') }}" class="btn btn-primary btn-lg">
      <i class="fas fa-plus me-2"></i>
      プロジェクトを作成
    </a>
  </div>
  {% endif %}
</div>

<!-- 削除確認モーダル -->
<div class="modal fade" id="deleteModal" tabindex="-1">
  <div class="modal-dialog">
    <div class="modal-content">
      <div class="modal-header">
        <h5 class="modal-title">プロジェクトの削除</h5>
        <button
          type="button"
          class="btn-close"
          data-bs-dismiss="modal"
        ></button>
      </div>
      <div class="modal-body">
        <p>本当に「<span id="deleteProjectName"></span>」を削除しますか？</p>
        <p class="text-warning">
          <i class="fas fa-exclamation-triangle me-1"></i>
          このプロジェクトに関連するタスクも削除されます。
        </p>
      </div>
      <div class="modal-footer">
        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
          キャンセル
        </button>
        <form id="deleteForm" method="POST" class="d-inline">
          <input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />
          <button type="submit" class="btn btn-danger">削除する</button>
        </form>
      </div>
    </div>
  </div>
</div>

<script>
  function confirmDelete(projectId, projectName) {
    document.getElementById("deleteProjectName").textContent = projectName;
    document.getElementById("deleteForm").action =
      "/projects/" + projectId + "/delete/";
    new bootstrap.Modal(document.getElementById("deleteModal")).show();
  }
</script>
{% endblock %}
```

### 2. プロジェクト作成フォーム

```html
<!-- app/templates/project/new.html -->
{% extends "base.html" %} {% block title %}プロジェクト作成{% endblock %} {%
block content %}
<div class="container mt-4">
  <div class="row justify-content-center">
    <div class="col-md-8">
      <div class="card">
        <div class="card-header">
          <h3 class="mb-0">
            <i class="fas fa-folder-plus me-2"></i>
            新しいプロジェクト
          </h3>
        </div>
        <div class="card-body">
          <form method="POST">
            {{ form.hidden_tag() }}

            <div class="mb-3">
              {{ form.title.label(class="form-label") }} {{
              form.title(class="form-control") }} {% if form.title.errors %}
              <div class="text-danger">
                {% for error in form.title.errors %}
                <small>{{ error }}</small>
                {% endfor %}
              </div>
              {% endif %}
            </div>

            <div class="mb-3">
              {{ form.description.label(class="form-label") }} {{
              form.description(class="form-control", rows="4") }}
              <small class="form-text text-muted">
                プロジェクトの目的や内容を簡潔に説明してください（任意）
              </small>
            </div>

            <div class="mb-3">
              {{ form.status.label(class="form-label") }} {{
              form.status(class="form-select") }}
            </div>

            <div class="d-flex gap-2">
              <button type="submit" class="btn btn-primary">
                <i class="fas fa-save me-1"></i>
                作成する
              </button>
              <a
                href="{{ url_for('project.list_projects') }}"
                class="btn btn-secondary"
              >
                <i class="fas fa-arrow-left me-1"></i>
                戻る
              </a>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

### 3. プロジェクトルートの実装

```python
# app/routes/project.py の追加機能

@project_bp.route("/")
@login_required
def list_projects():
    """
    プロジェクト一覧表示
    ユーザーがアクセス可能な全プロジェクトを表示
    """
    # 基本的なプロジェクト取得（簡素化版）
    projects = Project.query.filter_by(created_by=current_user.id).all()

    # 各プロジェクトの統計情報を計算
    for project in projects:
        project.task_count = len(project.tasks)
        project.completed_tasks = len([t for t in project.tasks if t.status == 'done'])

        if project.task_count > 0:
            project.completion_rate = round((project.completed_tasks / project.task_count) * 100)
        else:
            project.completion_rate = 0

    return render_template("project/list.html", projects=projects)

@project_bp.route("/create/", methods=["GET", "POST"])
@login_required
def create():
    """
    新しいプロジェクト作成
    """
    form = ProjectForm()

    if form.validate_on_submit():
        project = Project(
            title=sanitize_input(form.title.data),
            description=sanitize_input(form.description.data),
            status=form.status.data,
            created_by=current_user.id
        )

        db.session.add(project)
        db.session.commit()

        flash(f"プロジェクト「{project.title}」を作成しました！", "success")
        return redirect(url_for("project.detail", project_id=project.id))

    return render_template("project/new.html", form=form)

@project_bp.route("/<int:project_id>/")
@login_required
def detail(project_id):
    """
    プロジェクト詳細表示
    """
    project = db.session.get(Project, project_id)
    if not project:
        flash("プロジェクトが見つかりません。", "error")
        return redirect(url_for("project.list_projects"))

    if not check_project_access(project):
        flash("このプロジェクトにアクセスする権限がありません。", "error")
        return redirect(url_for("project.list_projects"))

    # プロジェクトのタスク取得
    tasks = project.tasks

    # 統計情報計算
    stats = {
        'total': len(tasks),
        'completed': len([t for t in tasks if t.status == 'done']),
        'in_progress': len([t for t in tasks if t.status == 'in_progress']),
        'todo': len([t for t in tasks if t.status == 'todo'])
    }

    if stats['total'] > 0:
        stats['completion_rate'] = round((stats['completed'] / stats['total']) * 100)
    else:
        stats['completion_rate'] = 0

    return render_template(
        "project/detail.html",
        project=project,
        tasks=tasks,
        stats=stats
    )

@project_bp.route("/<int:project_id>/delete/", methods=["POST"])
@login_required
def delete(project_id):
    """
    プロジェクト削除
    """
    project = db.session.get(Project, project_id)
    if not project:
        flash("プロジェクトが見つかりません。", "error")
        return redirect(url_for("project.list_projects"))

    if not check_project_access(project):
        flash("このプロジェクトを削除する権限がありません。", "error")
        return redirect(url_for("project.list_projects"))

    project_title = project.title

    # 関連タスクも削除
    for task in project.tasks:
        db.session.delete(task)

    db.session.delete(project)
    db.session.commit()

    flash(f"プロジェクト「{project_title}」を削除しました。", "success")
    return redirect(url_for("project.list_projects"))
```

---

## ポイント解説

### 1. 📊 プロジェクト統計の計算

各プロジェクトの進捗を計算して、視覚的に分かりやすく表示：

```python
# 完了率の計算
if project.task_count > 0:
    completion_rate = round((completed_tasks / task_count) * 100)
else:
    completion_rate = 0
```

### 2. 🎨 Bootstrap の進捗バー

視覚的に進捗を表現：

```html
<div class="progress">
  <div class="progress-bar" style="width: {{ completion_rate }}%"></div>
</div>
```

### 3. 🔒 アクセス制御

プロジェクトの所有者のみがアクセス・編集できるようにセキュリティを確保：

```python
def check_project_access(project):
    """プロジェクトアクセス権限をチェック"""
    return project.created_by == current_user.id or current_user.is_admin
```

---

## 今日の成果

開発サーバーを起動して確認してみましょう：

```bash
task run
```

ブラウザで `http://localhost:5000/projects/` にアクセス

### ✅ 確認ポイント

1. **プロジェクト一覧**：美しいカード形式で表示される
2. **プロジェクト作成**：フォームから新規作成できる
3. **進捗表示**：タスクの完了率が視覚的に分かる
4. **詳細ページ**：プロジェクト内のタスクが確認できる
5. **削除機能**：確認ダイアログで安全に削除できる

---

## まとめ

- プロジェクト管理でタスクを整理・分類
- 統計情報で進捗を可視化
- セキュリティを考慮したアクセス制御
- ユーザビリティの高い UI 設計

明日は**担当者管理機能**で、チームメンバーにタスクを割り当てられるようにします！
