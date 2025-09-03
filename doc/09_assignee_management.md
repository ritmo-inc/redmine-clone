---
marp: true
theme: default
class:
  - lead
  - invert

style: |
  .assignee-hero {
    background: linear-gradient(135deg, #06b6d4 0%, #0891b2 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin: 20px 0;
    text-align: center;
    box-shadow: 0 8px 32px rgba(6, 182, 212, 0.3);
  }
  .concept-box {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 20px;
    border-radius: 10px;
    margin: 20px 0;
  }
  .feature-card {
    background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
    border: 2px solid #06b6d4;
    border-radius: 12px;
    padding: 20px;
    margin: 15px 0;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
  }
  .code-block {
    background: #0f172a;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 20px;
    margin: 15px 0;
    font-family: 'JetBrains Mono', monospace;
  }
---

# Day 9: 🎯 担当者機能

<div class="assignee-hero">
  <h2>👥 責任の明確化</h2>
  <p>誰が何を担当するかを管理しよう</p>
</div>

---

### 🎯 今日の学習目標

この1日の学習を完了すると、以下のスキルが身につきます：

| 学習目標 | 実務での活用場面 | 習得レベル |
|---------|---------------|----------|
| **担当者選択機能** | タスクアサインシステム | ✅ ユーザー選択のセレクトボックス実装 |
| **責任追跡システム** | ワークフロー管理ツール | ✅ 担当者別のタスク絞り込み |
| **通知システム連携** | アサイン通知機能 | ✅ 担当者変更時の自動通知 |
| **ロードバランシング** | チームリソース管理 | ✅ 担当者別のタスク数カウント |
| **権限管理連携** | 担当者限定アクセス制御 | ✅ 担当者のみ編集可能なセキュリティ |
| **ダッシュボード連携** | 個人パフォーマンス追跡 | ✅ 担当者別の統計情報表示 |

### 💼 実務での価値

**なぜ担当者機能を学ぶのか？**
- **アカウンタビリティ**（責任の明確化）はチーム管理の基本
- **リソース管理**（作業負荷の分散）スキルを習得
- **通知システム**との連携でコミュニケーション効率化
- **プロジェクト管理ツール**のコア機能を実装

---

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

## 今日のゴール 🎯

**タスクに担当者を割り当てて、チームでプロジェクトを進められるようにする**

<div class="highlight">
個人のタスク管理から、チーム全体のプロジェクト管理へステップアップ！
</div>

---

## なぜこれを学ぶのか？ 🤔

<div class="concept-box">

**🎯 チームワークの実現**

個人のタスク管理から、**チーム全体のプロジェクト管理**へステップアップ！

- 誰が何を担当しているか一目でわかる
- 責任の所在が明確になる
- プロジェクトの進捗管理が効率的に

</div>

---

## 実装内容 🛠️

### 📊 Day 9 実装ステップ一覧

| カテゴリ | 内容 | 所要時間 |
|---------|------|----------|
| **データベース設計** | 担当者フィールドの追加 | 30分 |
| **マイグレーション** | assignee_idカラム追加 | 20分 |
| **フォーム拡張** | 担当者選択機能の実装 | 35分 |
| **ルート更新** | 担当者対応のCRUD操作 | 40分 |
| **一覧表示** | 担当者バッジ・フィルタ機能 | 45分 |
| **権限管理** | 担当者権限・作成者権限の分離 | 30分 |
| **合計** | - | **約200分** |

### 👥 担当者管理機能概要

| 機能名 | 用途 | 実装方法 | 学習要素 |
|--------|------|----------|----------|
| **担当者設定** | タスクに責任者を割り当て | 外部キーリレーション | 複数外部キー設計 |
| **担当者選択UI** | ドロップダウンでユーザー選択 | SelectField + choices | 動的選択肢生成 |
| **担当者フィルタ** | 担当者別タスク絞り込み | クエリフィルタリング | 条件分岐クエリ |
| **担当者表示** | 視覚的な担当者識別 | バッジ表示・色分け | UI/UX設計 |
| **未割り当て管理** | 担当者未設定タスク管理 | NULL値対応 | データベース設計 |
| **権限分離** | 作成者と担当者の権限区別 | ロールベース権限 | 認可システム |

### 🔄 担当者と作成者の関係性

| 役割 | 権限内容 | 実装方法 | 使用場面 |
|------|----------|----------|----------|
| **作成者 (Creator)** | タスクの完全制御権限 | user_id外部キー | 編集・削除・担当者変更 |
| **担当者 (Assignee)** | タスクの実行権限 | assignee_id外部キー | ステータス更新・コメント |
| **未割り当て** | 作成者のみアクセス | assignee_id = NULL | 新規作成時の初期状態 |
| **自分の担当** | 自分が担当するタスクのみ | assignee_id = current_user.id | 作業対象の明確化 |

### 🎯 フィルタリング・検索機能

| フィルタ種別 | 対象データ | SQL条件 | 使用目的 |
|-------------|-----------|---------|----------|
| **全タスク** | すべてのタスク | 条件なし | 全体把握 |
| **自分の担当** | 現在のユーザーが担当 | assignee_id = current_user.id | 個人作業管理 |
| **未割り当て** | 担当者未設定 | assignee_id IS NULL | 割り当て待ちタスク |
| **特定担当者** | 指定ユーザーが担当 | assignee_id = specified_user_id | 他メンバーの作業確認 |
| **作成者別** | 特定の作成者 | user_id = specified_user_id | 依頼元別整理 |

### ⚠️ エラーハンドリング・トラブルシューティング

| エラーケース | 原因 | 解決方法 | 予防策 |
|-------------|------|----------|--------|
| **存在しないユーザー指定** | 削除されたユーザーを担当者に設定 | バリデーション追加 | アクティブユーザーのみ選択肢に |
| **権限不足エラー** | 担当者以外がステータス変更 | 権限チェック実装 | 事前認可処理 |
| **マイグレーションエラー** | 既存データとの整合性 | nullable=True設定 | 段階的マイグレーション |
| **フォーム送信エラー** | 不正な担当者ID | カスタムバリデーション | choices動的更新 |
| **パフォーマンス問題** | N+1クエリ問題 | eager loading実装 | joinedload使用 |
| **UI表示エラー** | 担当者情報の表示不備 | None値ハンドリング | テンプレート内条件分岐 |

## 実装詳細

### ステップ 1: データベース設計の拡張

まず、タスクテーブルに担当者の情報を追加します。

```python
# app/models/task.py
from app import db
from datetime import datetime

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default='未着手')

    # 作成者（既存）
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    # 担当者（新規追加）
    assignee_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)

    # プロジェクト関連（既存）
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # リレーション
    creator = db.relationship('User', foreign_keys=[user_id], backref='created_tasks')
    assignee = db.relationship('User', foreign_keys=[assignee_id], backref='assigned_tasks')
    project = db.relationship('Project', backref='tasks')
```

---

<div class="concept-box">

**🤔 理解のポイント**

**外部キー（Foreign Key）の使い分け**

- `user_id`: タスクを作成した人
- `assignee_id`: タスクを担当する人（実際に作業する人）

同じ User テーブルを 2 つの異なる役割で参照しています！

</div>

---

### ステップ 2: データベースマイグレーション

新しいカラムをデータベースに追加しましょう。

```bash
# マイグレーションファイルを作成
task db-migrate "Add assignee to tasks"
```

```python
# migrations/versions/xxx_add_assignee_to_tasks.py
def upgrade():
    # タスクテーブルにassignee_idカラムを追加
    op.add_column('task', sa.Column('assignee_id', sa.Integer(), nullable=True))
    op.create_foreign_key(None, 'task', 'user', ['assignee_id'], ['id'])

def downgrade():
    # 元に戻す処理
    op.drop_constraint(None, 'task', type_='foreignkey')
    op.drop_column('task', 'assignee_id')
```

---

### ステップ 3: フォームの更新

タスク作成・編集フォームに担当者選択を追加します。

```python
# app/forms/task.py
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length
from app.models.user import User
from app.models.project import Project

class TaskForm(FlaskForm):
    title = StringField('タイトル', validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('説明')
    project_id = SelectField('プロジェクト', coerce=int, validators=[DataRequired()])

    # 担当者選択（新規追加）
    assignee_id = SelectField('担当者', coerce=int, validators=[DataRequired()])

    submit = SubmitField('保存')

    def __init__(self, *args, **kwargs):
        super(TaskForm, self).__init__(*args, **kwargs)

        # プロジェクト選択肢
        self.project_id.choices = [(0, '選択してください')] + [
            (p.id, p.name) for p in Project.query.all()
        ]

        # 担当者選択肢（新規追加）
        self.assignee_id.choices = [(0, '担当者未指定')] + [
            (u.id, u.username) for u in User.query.all()
        ]
```

---

<div class="example-box">

**💡 理解しやすい例え**

これは学校の**係活動の割り当て**と同じです！

- 「先生」= タスクの作成者
- 「生徒」= タスクの担当者  
- 「係の仕事」= タスク本体

先生が仕事を決めて、実際に作業する生徒を指名する感じです！

</div>

---

### ステップ 4: ルートの実装

タスク作成・編集ルートを担当者機能に対応させます。

```python
# app/routes/task.py
from flask import render_template, flash, redirect, url_for, request
from flask_login import login_required, current_user
from app import db
from app.models.task import Task
from app.forms.task import TaskForm

@task_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    form = TaskForm()

    if form.validate_on_submit():
        task = Task(
            title=form.title.data,
            description=form.description.data,
            project_id=form.project_id.data if form.project_id.data != 0 else None,
            assignee_id=form.assignee_id.data if form.assignee_id.data != 0 else None,
            user_id=current_user.id  # 作成者は現在のユーザー
        )

        db.session.add(task)
        db.session.commit()

        flash('タスクが作成されました！', 'success')
        return redirect(url_for('task.list'))

    return render_template('task/create.html', form=form)
```

---

### ステップ 5: テンプレートの更新

タスク作成フォームに担当者選択を追加します。

```html
<!-- app/templates/task/create.html -->
{% extends "base.html" %} {% block content %}
<div class="container mt-4">
  <div class="row justify-content-center">
    <div class="col-md-8">
      <div class="card">
        <div class="card-header">
          <h3>新しいタスクを作成</h3>
        </div>
        <div class="card-body">
          <form method="POST">
            {{ form.hidden_tag() }}

            <div class="mb-3">
              {{ form.title.label(class="form-label") }} {{
              form.title(class="form-control") }}
            </div>

            <div class="mb-3">
              {{ form.description.label(class="form-label") }} {{
              form.description(class="form-control", rows="4") }}
            </div>

            <div class="row">
              <div class="col-md-6">
                <div class="mb-3">
                  {{ form.project_id.label(class="form-label") }} {{
                  form.project_id(class="form-select") }}
                </div>
              </div>
              <div class="col-md-6">
                <div class="mb-3">
                  {{ form.assignee_id.label(class="form-label") }} {{
                  form.assignee_id(class="form-select") }}
                </div>
              </div>
            </div>

            <div class="d-grid">{{ form.submit(class="btn btn-primary") }}</div>
          </form>
        </div>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

---

### ステップ 6: タスク一覧での担当者表示

タスク一覧に担当者情報を表示します。

```html
<!-- app/templates/task/list.html の一部 -->
<div class="table-responsive">
  <table class="table table-hover">
    <thead class="table-dark">
      <tr>
        <th>タイトル</th>
        <th>プロジェクト</th>
        <th>担当者</th>
        <th>ステータス</th>
        <th>作成者</th>
        <th>作成日</th>
        <th>操作</th>
      </tr>
    </thead>
    <tbody>
      {% for task in tasks %}
      <tr>
        <td>
          <a
            href="{{ url_for('task.detail', id=task.id) }}"
            class="text-decoration-none"
          >
            {{ task.title }}
          </a>
        </td>
        <td>
          {% if task.project %}
          <span class="badge bg-info">{{ task.project.name }}</span>
          {% else %}
          <span class="text-muted">未分類</span>
          {% endif %}
        </td>
        <td>
          {% if task.assignee %}
          <span class="badge bg-success">
            <i class="fas fa-user"></i> {{ task.assignee.username }}
          </span>
          {% else %}
          <span class="badge bg-secondary">未割り当て</span>
          {% endif %}
        </td>
        <td>
          <span class="badge bg-primary">{{ task.status }}</span>
        </td>
        <td>{{ task.creator.username }}</td>
        <td>{{ task.created_at.strftime('%Y-%m-%d') }}</td>
        <td>
          <a
            href="{{ url_for('task.edit', id=task.id) }}"
            class="btn btn-sm btn-outline-primary"
            >編集</a
          >
        </td>
      </tr>
      {% endfor %}
    </tbody>
  </table>
</div>
```

---

### ステップ 7: 担当者別フィルタリング

担当者別にタスクを絞り込む機能を追加します。

```python
# app/routes/task.py
@task_bp.route('/list')
@login_required
def list():
    # フィルタリングパラメータ
    assignee_filter = request.args.get('assignee', 'all')

    # 基本クエリ
    query = Task.query

    # 担当者フィルタ
    if assignee_filter == 'me':
        query = query.filter(Task.assignee_id == current_user.id)
    elif assignee_filter == 'unassigned':
        query = query.filter(Task.assignee_id.is_(None))
    elif assignee_filter.isdigit():
        query = query.filter(Task.assignee_id == int(assignee_filter))

    tasks = query.order_by(Task.created_at.desc()).all()

    return render_template('task/list.html', tasks=tasks, current_filter=assignee_filter)
```

---

### ステップ 8: フィルタリング UI

```html
<!-- app/templates/task/list.html にフィルタ部分を追加 -->
<div class="row mb-3">
  <div class="col-md-6">
    <h2>タスク一覧</h2>
  </div>
  <div class="col-md-6">
    <div class="btn-group" role="group">
      <a
        href="{{ url_for('task.list', assignee='all') }}"
        class="btn {% if current_filter == 'all' %}btn-primary{% else %}btn-outline-primary{% endif %}"
      >
        すべて
      </a>
      <a
        href="{{ url_for('task.list', assignee='me') }}"
        class="btn {% if current_filter == 'me' %}btn-primary{% else %}btn-outline-primary{% endif %}"
      >
        自分の担当
      </a>
      <a
        href="{{ url_for('task.list', assignee='unassigned') }}"
        class="btn {% if current_filter == 'unassigned' %}btn-primary{% else %}btn-outline-primary{% endif %}"
      >
        未割り当て
      </a>
    </div>
  </div>
</div>
```

---

## ポイント解説

<div class="concept-box">

**🔗 リレーションシップの活用**

今日学んだ重要な概念：

1. **複数の外部キー**: 同じテーブルを異なる役割で参照
2. **NULL 許可**: 担当者未指定の状態を許可
3. **フィルタリング**: 条件に応じたデータ取得

</div>

---

<div class="checkpoint">

**✅ 動作確認のチェックポイント**

1. タスク作成時に担当者を選択できるか
2. タスク一覧で担当者が表示されるか
3. 「自分の担当」フィルタが動作するか
4. 「未割り当て」フィルタが動作するか

</div>

---

## 今日の成果

```bash
# サーバーを起動
task run
```

**確認すること:**

1. http://localhost:5000/task/create で担当者選択ができる
2. タスク一覧で担当者バッジが表示される
3. フィルタボタンでタスクが絞り込まれる
4. 担当者未指定のタスクも正常に表示される

---

## まとめ

- **データベース設計**: 複数の外部キーで複雑な関係を表現
- **フォーム拡張**: SelectField でユーザー選択機能を実装
- **UI 改善**: バッジとフィルタで情報を整理
- **チーム機能**: 個人からチーム管理へステップアップ

**明日**: 期限管理機能でさらにプロジェクト管理を強化！

---

### 🧠 理解度チェック（5分）

以下の質問に答えて、今日の学習内容を確認しましょう：

| 質問 | 回答欄 | 解答例 |
|------|--------|--------|
| タスクに担当者を設定するためのフィールドタイプは？ | _____________ | ForeignKey |
| ユーザー選択のフォームフィールドは？ | _____________ | SelectField |
| 担当者別にタスクを絞り込むクエリ条件は？ | _____________ | filter_by(assignee_id=user.id) |
| 未割り当てタスクを検索する条件は？ | _____________ | assignee_id == None |
| 担当者の変更を通知する仕組みは？ | _____________ | 通知システム |

### ✅ セルフチェックリスト

今日の学習で以下ができるようになったかチェック：
- [ ] 担当者選択機能を実装できる
- [ ] SelectFieldで動的なユーザー選択ができる
- [ ] 担当者別のタスクフィルタリングができる
- [ ] 未割り当てタスクの管理ができる
- [ ] 担当者変更の通知機能が理解できた
- [ ] 責任分散によるチーム効率化が分かった
- [ ] 外部キーによるリレーション設計ができる
- [ ] バッジやラベルでUI情報整理ができる
- [ ] アカウンタビリティの重要性が理解できた
- [ ] 明日の期限管理機能が楽しみになった

**実務レベル到達度**: 今日の内容で、責任管理機能付きチーム開発ツールが作れるレベルに到達しました！

**🎯 担当者機能完成！チームでのタスク管理がスタートしました！**
