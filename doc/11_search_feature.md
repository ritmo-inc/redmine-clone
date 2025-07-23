# Day 11: 🔍 「あのタスクどこ？」検索機能

---

## 今日のゴール

キーワードでタスクを探す検索機能を完成させ、Google 検索みたいな機能を実現する

---

## なぜこれを学ぶのか？

プロジェクトが大きくなると、タスクの数も増えてきます。「あのタスクどこだっけ？」となった時に、素早く見つけられる検索機能は必須です。

**例え話**: 図書館で本を探すときの検索システムのように、タイトル、内容、担当者などで絞り込みできる仕組みを作ります。

---

## 実装内容

### 1. 検索フォームの作成

```python
# app/forms/search.py
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, SubmitField
from wtforms.validators import Optional

class TaskSearchForm(FlaskForm):
    """タスク検索フォーム"""
    keyword = StringField(
        'キーワード',
        validators=[Optional()],
        render_kw={'placeholder': 'タスク名や説明で検索...'}
    )

    project_id = SelectField(
        'プロジェクト',
        choices=[('', 'すべてのプロジェクト')],
        validators=[Optional()]
    )

    assignee_id = SelectField(
        '担当者',
        choices=[('', 'すべての担当者')],
        validators=[Optional()]
    )

    status = SelectField(
        'ステータス',
        choices=[
            ('', 'すべてのステータス'),
            ('todo', '📋 未着手'),
            ('in_progress', '🔄 進行中'),
            ('done', '✅ 完了')
        ],
        validators=[Optional()]
    )

    priority = SelectField(
        '優先度',
        choices=[
            ('', 'すべての優先度'),
            ('high', '🔴 高'),
            ('medium', '🟡 中'),
            ('low', '🟢 低')
        ],
        validators=[Optional()]
    )

    submit = SubmitField('🔍 検索')

    def __init__(self, projects=None, users=None, *args, **kwargs):
        super(TaskSearchForm, self).__init__(*args, **kwargs)

        # プロジェクトの選択肢を設定
        if projects:
            project_choices = [('', 'すべてのプロジェクト')]
            project_choices.extend([(str(p.id), p.name) for p in projects])
            self.project_id.choices = project_choices

        # ユーザーの選択肢を設定
        if users:
            user_choices = [('', 'すべての担当者')]
            user_choices.extend([(str(u.id), u.name) for u in users])
            self.assignee_id.choices = user_choices
```

### 2. 検索機能ルートの実装

```python
# app/routes/search.py
from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from sqlalchemy import or_, and_

from app.models.task import Task
from app.models.project import Project
from app.models.user import User
from app.forms.search import TaskSearchForm

search_bp = Blueprint('search', __name__, url_prefix='/search')

@search_bp.route('/')
@search_bp.route('/tasks')
@login_required
def search_tasks():
    """
    Day 11: タスク検索機能

    複数条件でタスクを検索できる高度な機能
    """
    # 自分がアクセスできるプロジェクトを取得
    user_projects = []
    if current_user.is_admin:
        user_projects = Project.query.filter_by(is_active=True).all()
    else:
        # 作成したプロジェクト + 参加しているプロジェクト
        created_projects = Project.query.filter_by(
            created_by=current_user.id,
            is_active=True
        ).all()

        member_projects = Project.query.join(ProjectMember).filter(
            ProjectMember.user_id == current_user.id,
            Project.is_active == True
        ).all()

        user_projects = list(set(created_projects + member_projects))

    # 検索対象となるプロジェクトIDのリスト
    project_ids = [p.id for p in user_projects]

    # 検索フォームの初期化
    all_users = User.query.filter_by(is_active=True).all()
    form = TaskSearchForm(projects=user_projects, users=all_users)

    # 検索条件の取得
    keyword = request.args.get('keyword', '').strip()
    project_id = request.args.get('project_id', '')
    assignee_id = request.args.get('assignee_id', '')
    status = request.args.get('status', '')
    priority = request.args.get('priority', '')

    # フォームに検索条件を設定
    form.keyword.data = keyword
    form.project_id.data = project_id
    form.assignee_id.data = assignee_id
    form.status.data = status
    form.priority.data = priority

    # 基本クエリ（アクセス可能なプロジェクトのタスクのみ）
    query = Task.query.filter(Task.project_id.in_(project_ids))

    # 検索条件の適用
    if keyword:
        # タイトルまたは説明にキーワードが含まれる
        query = query.filter(
            or_(
                Task.title.ilike(f'%{keyword}%'),
                Task.description.ilike(f'%{keyword}%')
            )
        )

    if project_id:
        query = query.filter(Task.project_id == int(project_id))

    if assignee_id:
        query = query.filter(Task.assigned_to == int(assignee_id))

    if status:
        query = query.filter(Task.status == status)

    if priority:
        query = query.filter(Task.priority == priority)

    # 結果の取得（関連データも一緒に取得）
    tasks = query.order_by(Task.updated_at.desc()).all()

    # 検索結果の統計
    search_stats = {
        'total_results': len(tasks),
        'has_conditions': bool(keyword or project_id or assignee_id or status or priority),
        'keyword': keyword,
        'project_name': next((p.name for p in user_projects if str(p.id) == project_id), '') if project_id else '',
        'assignee_name': next((u.name for u in all_users if str(u.id) == assignee_id), '') if assignee_id else '',
        'status_display': dict(form.status.choices).get(status, '') if status else '',
        'priority_display': dict(form.priority.choices).get(priority, '') if priority else ''
    }

    return render_template(
        'search/tasks.html',
        form=form,
        tasks=tasks,
        search_stats=search_stats,
        projects=user_projects,
        users=all_users
    )

@search_bp.route('/api/suggestions')
@login_required
def api_search_suggestions():
    """
    Day 11: 検索候補API（上級者向け）

    オートコンプリート機能のためのAPI
    """
    keyword = request.args.get('q', '').strip()

    if len(keyword) < 2:
        return {'suggestions': []}

    # アクセス可能なプロジェクトのタスクを検索
    user_projects = get_user_accessible_projects(current_user)
    project_ids = [p.id for p in user_projects]

    # タイトルから候補を取得
    title_suggestions = Task.query.filter(
        Task.project_id.in_(project_ids),
        Task.title.ilike(f'%{keyword}%')
    ).with_entities(Task.title).distinct().limit(10).all()

    suggestions = [{'text': t[0], 'type': 'title'} for t in title_suggestions]

    return {'suggestions': suggestions}

def get_user_accessible_projects(user):
    """ユーザーがアクセス可能なプロジェクトを取得"""
    if user.is_admin:
        return Project.query.filter_by(is_active=True).all()

    # 作成したプロジェクト + 参加しているプロジェクト
    created_projects = Project.query.filter_by(
        created_by=user.id,
        is_active=True
    ).all()

    from app.models.project import ProjectMember
    member_projects = Project.query.join(ProjectMember).filter(
        ProjectMember.user_id == user.id,
        Project.is_active == True
    ).all()

    return list(set(created_projects + member_projects))
```

### 3. 検索結果表示テンプレート

```html
<!-- app/templates/search/tasks.html -->
{% extends "base.html" %} {% block title %}🔍 タスク検索{% endblock %} {% block
content %}
<div class="container">
  <div class="row">
    <div class="col-md-3">
      <!-- 検索フォーム -->
      <div class="card">
        <div class="card-header">
          <h5>🔍 検索条件</h5>
        </div>
        <div class="card-body">
          <form method="GET" action="{{ url_for('search.search_tasks') }}">
            {{ form.hidden_tag() }}

            <div class="mb-3">
              {{ form.keyword.label(class="form-label") }} {{
              form.keyword(class="form-control") }}
              <small class="form-text text-muted">
                タスク名や説明で検索します
              </small>
            </div>

            <div class="mb-3">
              {{ form.project_id.label(class="form-label") }} {{
              form.project_id(class="form-select") }}
            </div>

            <div class="mb-3">
              {{ form.assignee_id.label(class="form-label") }} {{
              form.assignee_id(class="form-select") }}
            </div>

            <div class="mb-3">
              {{ form.status.label(class="form-label") }} {{
              form.status(class="form-select") }}
            </div>

            <div class="mb-3">
              {{ form.priority.label(class="form-label") }} {{
              form.priority(class="form-select") }}
            </div>

            <div class="d-grid gap-2">
              {{ form.submit(class="btn btn-primary") }}
              <a
                href="{{ url_for('search.search_tasks') }}"
                class="btn btn-outline-secondary"
              >
                🔄 条件をクリア
              </a>
            </div>
          </form>
        </div>
      </div>

      <!-- 検索のヒント -->
      <div class="card mt-3">
        <div class="card-header">
          <h6>💡 検索のヒント</h6>
        </div>
        <div class="card-body">
          <ul class="list-unstyled small">
            <li class="mb-2">
              <strong>キーワード検索</strong><br />
              <small class="text-muted">タスク名と説明を同時に検索</small>
            </li>
            <li class="mb-2">
              <strong>複数条件</strong><br />
              <small class="text-muted">条件を組み合わせて絞り込み</small>
            </li>
            <li class="mb-2">
              <strong>部分一致</strong><br />
              <small class="text-muted">一部のテキストでも検索可能</small>
            </li>
          </ul>
        </div>
      </div>
    </div>

    <div class="col-md-9">
      <!-- 検索結果ヘッダー -->
      <div class="d-flex justify-content-between align-items-center mb-3">
        <h1>🔍 検索結果</h1>
        {% if search_stats.has_conditions %}
        <span class="badge bg-info fs-6">
          {{ search_stats.total_results }}件 見つかりました
        </span>
        {% endif %}
      </div>

      <!-- 検索条件の表示 -->
      {% if search_stats.has_conditions %}
      <div class="alert alert-info">
        <h6>適用中の検索条件:</h6>
        <ul class="mb-0">
          {% if search_stats.keyword %}
          <li>キーワード: <strong>{{ search_stats.keyword }}</strong></li>
          {% endif %} {% if search_stats.project_name %}
          <li>
            プロジェクト: <strong>{{ search_stats.project_name }}</strong>
          </li>
          {% endif %} {% if search_stats.assignee_name %}
          <li>担当者: <strong>{{ search_stats.assignee_name }}</strong></li>
          {% endif %} {% if search_stats.status_display %}
          <li>
            ステータス: <strong>{{ search_stats.status_display }}</strong>
          </li>
          {% endif %} {% if search_stats.priority_display %}
          <li>優先度: <strong>{{ search_stats.priority_display }}</strong></li>
          {% endif %}
        </ul>
      </div>
      {% endif %}

      <!-- 検索結果 -->
      {% if tasks %}
      <div class="row">
        {% for task in tasks %}
        <div class="col-12 mb-3">
          <div class="card">
            <div class="card-body">
              <div class="row">
                <div class="col-md-8">
                  <h5 class="card-title">
                    <a
                      href="{{ url_for('task.detail', task_id=task.id) }}"
                      class="text-decoration-none"
                    >
                      {% if search_stats.keyword %} {{
                      task.title|highlight_keyword(search_stats.keyword)|safe }}
                      {% else %} {{ task.title }} {% endif %}
                    </a>
                  </h5>

                  {% if task.description %}
                  <p class="card-text text-muted">
                    {% if search_stats.keyword %} {{ (task.description[:150] +
                    '...' if task.description|length > 150 else
                    task.description)|highlight_keyword(search_stats.keyword)|safe
                    }} {% else %} {{ task.description[:150] }} {% if
                    task.description|length > 150 %}...{% endif %} {% endif %}
                  </p>
                  {% endif %}

                  <div class="d-flex flex-wrap gap-2 mt-2">
                    <span class="badge bg-secondary">
                      📁 {{ task.project.name }}
                    </span>

                    {% if task.assignee %}
                    <span class="badge bg-info">
                      👤 {{ task.assignee.name }}
                    </span>
                    {% endif %}

                    <span
                      class="badge
                                                {% if task.status == 'done' %}bg-success
                                                {% elif task.status == 'in_progress' %}bg-warning
                                                {% else %}bg-secondary{% endif %}"
                    >
                      {{ task.status_display }}
                    </span>

                    <span
                      class="badge
                                                {% if task.priority == 'high' %}bg-danger
                                                {% elif task.priority == 'medium' %}bg-warning
                                                {% else %}bg-success{% endif %}"
                    >
                      {{ task.priority_display }}
                    </span>
                  </div>
                </div>

                <div class="col-md-4 text-md-end">
                  {% if task.due_date %}
                  <small class="text-muted">
                    📅 期限: {{ task.due_date.strftime('%Y/%m/%d') }}
                  </small>
                  <br />
                  {% endif %}

                  <small class="text-muted">
                    更新: {{ task.updated_at.strftime('%Y/%m/%d %H:%M') }}
                  </small>

                  <div class="mt-2">
                    <a
                      href="{{ url_for('task.detail', task_id=task.id) }}"
                      class="btn btn-primary btn-sm"
                    >
                      👁️ 詳細
                    </a>
                    <a
                      href="{{ url_for('task.edit', task_id=task.id) }}"
                      class="btn btn-outline-secondary btn-sm"
                    >
                      ✏️ 編集
                    </a>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
        {% endfor %}
      </div>
      {% else %}
      <div class="text-center py-5">
        {% if search_stats.has_conditions %}
        <div class="display-1">🔍</div>
        <h3>検索結果が見つかりませんでした</h3>
        <p class="text-muted">検索条件を変更して再度お試しください</p>
        <a href="{{ url_for('search.search_tasks') }}" class="btn btn-primary">
          🔄 新しい検索
        </a>
        {% else %}
        <div class="display-1">🔍</div>
        <h3>タスクを検索しましょう</h3>
        <p class="text-muted">左の検索フォームで条件を指定してください</p>
        {% endif %}
      </div>
      {% endif %}
    </div>
  </div>
</div>

<!-- 検索結果のハイライト用JavaScript -->
<script>
  // キーワードハイライト機能
  function highlightKeyword(text, keyword) {
    if (!keyword) return text;

    const regex = new RegExp(`(${keyword})`, "gi");
    return text.replace(regex, "<mark>$1</mark>");
  }

  // リアルタイム検索候補（上級者向け）
  document.addEventListener("DOMContentLoaded", function () {
    const keywordInput = document.querySelector('input[name="keyword"]');

    if (keywordInput) {
      let timeout;
      keywordInput.addEventListener("input", function () {
        clearTimeout(timeout);
        timeout = setTimeout(() => {
          // 実装は次のステップで
          console.log("検索候補を取得:", this.value);
        }, 300);
      });
    }
  });
</script>
{% endblock %}
```

### 4. カスタムテンプレートフィルターの追加

```python
# app/core/template_filters.py
import re
from markupsafe import Markup

def highlight_keyword(text, keyword):
    """テキスト内のキーワードをハイライト"""
    if not keyword or not text:
        return text

    # 特殊文字をエスケープ
    escaped_keyword = re.escape(keyword)

    # 大文字小文字を区別しない置換
    pattern = re.compile(f'({escaped_keyword})', re.IGNORECASE)
    highlighted = pattern.sub(r'<mark>\1</mark>', str(text))

    return Markup(highlighted)

# app/__init__.py に追加
def register_template_filters(app):
    """カスタムテンプレートフィルターを登録"""
    from app.core.template_filters import highlight_keyword

    app.jinja_env.filters['highlight_keyword'] = highlight_keyword
```

---

## ポイント解説

### 1. 検索の仕組み

**例え話**: 図書館の検索システムのように、複数の条件で本を探す

```python
# LIKE演算子での部分一致検索
Task.title.ilike(f'%{keyword}%')  # 大文字小文字を区別しない

# OR条件での複数フィールド検索
or_(Task.title.ilike(f'%{keyword}%'), Task.description.ilike(f'%{keyword}%'))
```

### 2. パフォーマンスの考慮

- **インデックス**: よく検索されるフィールドにインデックスを作成
- **制限**: 結果数の上限設定でレスポンス時間を保証
- **関連データ**: `joinedload`で必要なデータを一度に取得

### 3. ユーザビリティの工夫

- **ハイライト**: 検索キーワードを強調表示
- **条件表示**: 現在の検索条件を明示
- **件数表示**: 結果数の表示で状況把握
- **クリア機能**: 条件リセットで新しい検索

---

## 確認とテスト

### 1. 基本検索の確認

1. キーワード検索が動作する
2. プロジェクト別絞り込みが動作する
3. 担当者別絞り込みが動作する
4. 複数条件の組み合わせが動作する

### 2. 結果表示の確認

- 検索結果が適切に表示される
- ハイライト機能が動作する
- 検索条件が正しく表示される
- 件数が正確に表示される

---

## 今日の達成感

🎉 **高度な検索機能が完成！**

今日あなたが身につけたスキル：

- 複数条件での検索機能実装
- SQL クエリの最適化
- ユーザビリティを考慮した UI 設計
- テンプレートフィルターの活用

**明日への期待**: 明日は基本統計機能を追加して、数字で成果を可視化できるようにします！

---

## 次のステップ

**Day 12**: 📊 「頑張りを見える化！」基本統計

- 完了タスク数の集計表示
- グラフィカルな統計表示
- 期間別の成果分析
- チーム別の実績比較
