---
marp: true
theme: default
class:
  - lead
  - invert

style: |
  .project-hero {
    background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin: 20px 0;
    text-align: center;
    box-shadow: 0 8px 32px rgba(245, 158, 11, 0.3);
  }
  .feature-card {
    background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
    border: 2px solid #f59e0b;
    border-radius: 12px;
    padding: 20px;
    margin: 15px 0;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
  }
  .columns {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 1rem;
  }
  .code-block {
    background: #0f172a;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 20px;
    margin: 15px 0;
    font-family: 'JetBrains Mono', monospace;
  }
  .collaboration {
    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    color: white;
    padding: 20px;
    border-radius: 10px;
    margin: 15px 0;
  }
---

# Day 8: 🏗️ プロジェクト管理とコラボレーション

<div class="project-hero">
  <h2>🤝 チームワークの力</h2>
  <p>複数人でのプロジェクト管理を実現しよう</p>
</div>

---

### 🎯 今日の学習目標

この1日の学習を完了すると、以下のスキルが身につきます：

| 学習目標 | 実務での活用場面 | 習得レベル |
|---------|---------------|----------|
| **プロジェクトモデル設計** | チームプロジェクトの管理システム | ✅ 階層的データ構造が設計できる |
| **メンバー管理機能** | コラボレーションプラットフォーム | ✅ ユーザーのプロジェクトへの参加管理 |
| **権限システム設計** | 組織管理システム開発 | ✅ ロールベースアクセス制御 |
| **プロジェクトダッシュボード** | プロジェクト進捗の可視化 | ✅ チームパフォーマンスの計測 |
| **タスクフィルタリング** | プロジェクト特化の管理画面 | ✅ 特定プロジェクトのタスク絞り込み |
| **チームコミュニケーション** | 情報共有システム | ✅ 効果的なチーム連携機能 |

### 💼 実務での価値

**なぜプロジェクト管理を学ぶのか？**
- **チーム開発**で絶対に必要なコラボレーションスキル
- **アジャイル開発**で求められるプロジェクト管理能力
- **スケーラブルシステム**構築の理解と実装力
- **リーダーシップ**スキルの実践的習得

---

display: grid;
grid-template-columns: repeat(2, minmax(0, 1fr));
gap: 1rem;
}
.highlight {
background: linear-gradient(45deg, #f38ba8, #fab387);
color: #1e1e2e;
padding: 0.5rem 1rem;
border-radius: 0.5rem;
font-weight: bold;
}
.code-block {
background: #313244;
border: 1px solid #45475a;
border-radius: 0.5rem;
padding: 1rem;
}
section {
background: linear-gradient(135deg, #1e1e2e 0%, #313244 100%);
}
h1, h2, h3 {
color: #cba6f7;
}
.feature-card {
background: #313244;
border: 2px solid #45475a;
border-radius: 1rem;
padding: 1.5rem;
margin: 1rem 0;
}
.success {
color: #a6e3a1;
}
.warning {
color: #f9e2af;
}
.danger {
color: #f38ba8;
}
.info {
color: #89b4fa;
}
.concept-box {
background: #45475a;
border-left: 4px solid #89b4fa;
padding: 1rem;
margin: 1rem 0;
}
.real-world {
background: #313244;
border: 2px solid #a6e3a1;
border-radius: 0.5rem;
padding: 1rem;
margin: 1rem 0;
}

---

## 今日のゴール 🎯

**プロジェクト機能を追加して、タスクをグループ化・整理できるシステムを作る**

<div class="highlight">
個人タスクから本格的なプロジェクト管理へのステップアップ！
</div>

---

## なぜプロジェクト管理が必要なのか？ 🤔

<div class="columns">

**身近な例で考えてみましょう**

- 📚 勉強：「数学」「英語」「歴史」の科目別ノート
- 🏠 家事：「掃除」「洗濯」「料理」のカテゴリ分け
- 💼 仕事：「新商品開発」「営業活動」「システム改善」のプロジェクト

**現実の開発現場では...**

- 🎯 複数プロジェクトの同時進行
- 👥 チームメンバーとの協働
- 📊 プロジェクト単位での進捗管理
- 🗓️ 締切とリソースの調整

</div>

<div class="concept-box">
<strong>💡 学習ポイント</strong><br>
今日は「データの構造化」と「リレーショナルデータベース」の考え方を実践的に学びます。これは、あらゆるWebアプリケーション開発の基礎となる重要なスキルです！
</div>

---

## 実装内容 🛠️

### 📊 Day 8 実装ステップ一覧

| カテゴリ | 内容 | 所要時間 |
|---------|------|----------|
| **データベース設計** | Projectモデルの作成 | 40分 |
| **リレーション** | Task-Project関連付け | 30分 |
| **プロジェクトCRUD** | 作成・読み取り・更新・削除 | 60分 |
| **管理画面** | 一覧・詳細・統計表示 | 50分 |
| **UI/UX** | カード表示・色分け・進捗バー | 35分 |
| **権限管理** | 所有者チェック・セキュリティ | 25分 |
| **合計** | - | **約240分** |

### 📋 プロジェクト管理機能概要

| 機能名 | 用途 | 実装方法 | 学習要素 |
|--------|------|----------|----------|
| **プロジェクト作成** | 新しいプロジェクトの立ち上げ | FlaskForm + SQLAlchemy | モデル設計、バリデーション |
| **プロジェクト一覧** | 全プロジェクトの概要表示 | 統計情報付きカード表示 | 集計クエリ、ページネーション |
| **プロジェクト詳細** | 個別プロジェクトの詳細管理 | タスク一覧・フィルタ機能 | リレーション、クエリ最適化 |
| **進捗追跡** | プロジェクトの進行状況把握 | 完了率・統計グラフ | 計算プロパティ、可視化 |
| **色分け管理** | 視覚的なプロジェクト識別 | カラーパレット選択 | UI/UX設計 |
| **タスク関連付け** | タスクのプロジェクト所属 | 外部キー・リレーション | 正規化、データ整合性 |

### 🔐 権限・セキュリティ管理

| セキュリティ項目 | 実装内容 | 重要度 | 対策方法 |
|-----------------|----------|--------|----------|
| **所有者確認** | プロジェクト作成者のみ操作可能 | 高 | current_user.id == project.created_by |
| **プロジェクト削除** | カスケード削除でタスクも連動削除 | 高 | cascade='all, delete-orphan' |
| **権限チェック** | 他人のプロジェクトアクセス防止 | 高 | filter_by(created_by=current_user.id) |
| **入力バリデーション** | 不正データの防止 | 中 | WTForms validators |
| **SQLインジェクション** | パラメータ化クエリ使用 | 高 | SQLAlchemy ORM使用 |
| **CSRF対策** | フォーム送信時の保護 | 中 | FlaskForm csrf_token |

### ⚠️ エラーハンドリング・トラブルシューティング

| エラーケース | 原因 | 解決方法 | 予防策 |
|-------------|------|----------|--------|
| **プロジェクトが見つからない** | 存在しないIDでアクセス | 404エラーページ表示 | get_or_404()使用 |
| **権限不足エラー** | 他人のプロジェクトを操作 | 403エラー・リダイレクト | 事前権限チェック |
| **外部キー制約エラー** | タスク存在時のプロジェクト削除 | カスケード削除設定 | リレーション設計見直し |
| **データベース接続エラー** | DB接続失敗 | エラーメッセージ表示 | try-except文実装 |
| **フォームバリデーションエラー** | 不正な入力値 | エラーメッセージ表示 | validators設定 |
| **重複名エラー** | 同名プロジェクト作成 | 一意制約・警告表示 | カスタムバリデーション |

## 実装内容の全体像 🗺️

<div class="real-world">
<strong>🌟 実際の開発現場で起こること</strong><br>
「個人用のタスク管理から始めたけど、チームで使いたくなった」
「カテゴリごとに整理したい」
「進捗をプロジェクト単位で把握したい」

こんな要望は開発現場で日常茶飯事。今日の実装は、実際のビジネス要求に対応する練習でもあります！

</div>

### このステップで学ぶこと

1. **プロジェクトモデル**：データベース設計の学習
2. **タスクとプロジェクトの関連付け**：外部キーとリレーションの実践
3. **プロジェクト管理画面**：CRUD 操作の復習と応用
4. **プロジェクト別タスク表示**：データの絞り込みとフィルタリング

---

## 1. プロジェクトモデルの作成 🏗️

<div class="concept-box">
<strong>🎓 学習のポイント</strong><br>
モデル設計は「現実世界のルールをコードで表現する」作業です。プロジェクトとタスクの関係を考えながら、データベースの設計思想を学びましょう。
</div>

<div class="code-block">

```python
# app/models/project.py（新規作成）
from datetime import datetime
from app import db
from app.models.user import User

class Project(db.Model):
    """プロジェクトモデル

    現実世界の「プロジェクト」を表現するモデル。
    複数のタスクをまとめる「器」の役割を果たします。

    なぜ別テーブルにするの？
    → 正規化：データの重複を避け、整合性を保つため
    → 拡張性：将来、プロジェクト独自の機能を追加しやすくするため
    """
    __tablename__ = 'projects'

    # 基本フィールド
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False, comment='プロジェクト名')
    description = db.Column(db.Text, comment='プロジェクトの説明')

    # 色分け機能（視覚的な識別のため）
    color = db.Column(db.String(7), default='#3498db', comment='プロジェクトカラー')

    # タイムスタンプ（いつ作られたか、最後に更新されたかを記録）
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow,
                          onupdate=datetime.utcnow, nullable=False)

    # 外部キー：誰がこのプロジェクトを作ったか
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # リレーション定義
    # 「一人のユーザーは複数のプロジェクトを持てる」
    creator = db.relationship('User', backref='projects')

    # 「一つのプロジェクトは複数のタスクを持てる」
    # cascade='all, delete-orphan'：プロジェクトが削除されたらタスクも削除
    tasks = db.relationship('Task', backref='project',
                           cascade='all, delete-orphan', lazy='dynamic')

    def __repr__(self):
        return f'<Project {self.name}>'

    @property
    def task_count(self):
        """プロジェクト内のタスク数を取得

        なぜプロパティにするの？
        → 毎回データベースから最新の数を取得するため
        → テンプレートで {{ project.task_count }} として使えるため
        """
        return self.tasks.count()

    @property
    def completed_task_count(self):
        """完了済みタスク数を取得"""
        from app.models.task import TaskStatus  # 循環インポート回避
        return self.tasks.filter_by(status=TaskStatus.COMPLETED).count()

    @property
    def completion_rate(self):
        """完了率を計算（パーセンテージ）

        なぜ計算プロパティにするの？
        → 常に最新の値を取得したいため
        → 複雑な計算ロジックをモデルに集約するため（DRY原則）
        """
        total = self.task_count
        if total == 0:
            return 0
        completed = self.completed_task_count
        return round((completed / total) * 100, 1)

    @property
    def status_summary(self):
        """ステータス別タスク数のサマリーを取得

        返り値例：
        {
            'TODO': 5,
            'IN_PROGRESS': 2,
            'COMPLETED': 3
        }
        """
        from app.models.task import TaskStatus
        from sqlalchemy import func

        # SQLAlchemyでグループ化集計を実行
        # → 効率的なクエリでデータベースから直接集計
        status_counts = db.session.query(
            func.count().label('count'),
            'status'
        ).filter_by(project_id=self.id).group_by('status').all()

        # デフォルト値で辞書を初期化
        summary = {status.value: 0 for status in TaskStatus}

        # 実際のデータで更新
        for count, status in status_counts:
            summary[status] = count

        return summary

    def to_dict(self):
        """辞書形式に変換（API対応準備）

        なぜto_dictが必要？
        → 将来のAPI機能に備えて
        → JSONレスポンスで使いやすくするため
        """
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'color': self.color,
            'task_count': self.task_count,
            'completion_rate': self.completion_rate,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
```

</div>

---

## 2. タスクモデルの拡張 🔧

<div class="concept-box">
<strong>🎓 なぜ外部キーが重要なのか？</strong><br>
外部キー（Foreign Key）は、テーブル同士の関係を定義する仕組み。これにより「データの整合性」が保たれ、「どのタスクがどのプロジェクトに属するか」を明確に管理できます。
</div>

<div class="code-block">

```python
# app/models/task.py に追加する部分
class Task(db.Model):
    # ... 既存のフィールド ...

    # プロジェクトとの関連付けを追加
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'),
                          nullable=True, comment='所属プロジェクトID')

    # 既存のメソッドに追加
    def __repr__(self):
        project_name = self.project.name if self.project else "未分類"
        return f'<Task {self.title} in {project_name}>'

    @property
    def project_name(self):
        """プロジェクト名を取得（テンプレートで使用）

        なぜプロパティにするの？
        → プロジェクトが設定されていない場合の処理を統一するため
        → テンプレートで安全に使用できるようにするため
        """
        return self.project.name if self.project else "未分類"

    @property
    def project_color(self):
        """プロジェクトカラーを取得"""
        return self.project.color if self.project else "#6c757d"
```

</div>

<div class="real-world">
<strong>💼 実務での話</strong><br>
「nullable=True」にしているのは、既存のタスクがプロジェクト機能追加前から存在する可能性があるためです。これは実際の開発でよくある「後方互換性」の配慮です。
</div>

---

## 3. プロジェクト管理のルート作成 🛣️

<div class="concept-box">
<strong>🎓 RESTfulな設計を学ぼう</strong><br>
今回のルート設計は「REST API」の考え方に基づいています。これは世界中のWebサービスで使われている標準的な設計手法です。
</div>

<div class="code-block">

```python
# app/routes/project.py（新規作成）
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from sqlalchemy import desc
from datetime import datetime

from app import db
from app.models.project import Project
from app.models.task import Task, TaskStatus
from app.forms.project import ProjectForm

project_bp = Blueprint('project', __name__, url_prefix='/projects')

@project_bp.route('/')
@login_required
def index():
    """プロジェクト一覧表示

    学習ポイント：
    - SQLAlchemyのeager loading（N+1問題の回避）
    - ページネーション
    - 統計情報の効率的な取得
    """
    page = request.args.get('page', 1, type=int)

    # ユーザーのプロジェクトを取得（作成日時の降順）
    projects = Project.query.filter_by(created_by=current_user.id)\
                           .order_by(desc(Project.created_at))\
                           .paginate(page=page, per_page=6, error_out=False)

    # 統計情報の計算
    total_projects = Project.query.filter_by(created_by=current_user.id).count()
    total_tasks = Task.query.filter_by(created_by=current_user.id).count()

    # プロジェクト別タスク数の集計
    projects_with_stats = []
    for project in projects.items:
        stats = {
            'total_tasks': project.task_count,
            'completed_tasks': project.completed_task_count,
            'completion_rate': project.completion_rate,
            'status_summary': project.status_summary
        }
        projects_with_stats.append({
            'project': project,
            'stats': stats
        })

    return render_template('project/index.html',
                         title='プロジェクト管理',
                         projects=projects,
                         projects_with_stats=projects_with_stats,
                         total_projects=total_projects,
                         total_tasks=total_tasks)

@project_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """プロジェクト作成

    学習ポイント：
    - フォームバリデーション
    - データベーストランザクション
    - フラッシュメッセージの活用
    """
    form = ProjectForm()

    if form.validate_on_submit():
        try:
            # 新しいプロジェクトを作成
            project = Project(
                name=form.name.data,
                description=form.description.data,
                color=form.color.data,
                created_by=current_user.id
            )

            # データベースに保存
            db.session.add(project)
            db.session.commit()

            flash(f'プロジェクト「{project.name}」を作成しました！', 'success')
            return redirect(url_for('project.detail', project_id=project.id))

        except Exception as e:
            # エラーハンドリング
            db.session.rollback()
            flash('プロジェクトの作成に失敗しました。', 'danger')
            print(f"Project creation error: {e}")  # デバッグ用

    return render_template('project/create.html',
                         title='新しいプロジェクト',
                         form=form)

@project_bp.route('/<int:project_id>')
@login_required
def detail(project_id):
    """プロジェクト詳細表示

    学習ポイント：
    - 権限チェック（他人のプロジェクトは見れない）
    - 関連データの効率的な取得
    - 複雑なクエリの組み立て
    """
    # プロジェクトを取得（権限チェック付き）
    project = Project.query.filter_by(
        id=project_id,
        created_by=current_user.id
    ).first_or_404()

    # フィルタリング機能
    status_filter = request.args.get('status', '')
    priority_filter = request.args.get('priority', '')
    page = request.args.get('page', 1, type=int)

    # プロジェクト内のタスクを取得
    query = project.tasks

    # フィルタリング適用
    if status_filter:
        query = query.filter(Task.status == TaskStatus(status_filter))
    if priority_filter:
        from app.models.task import TaskPriority
        query = query.filter(Task.priority == TaskPriority(priority_filter))

    # 並び順とページネーション
    tasks = query.order_by(
        Task.status.asc(),  # 未完了を先頭に
        Task.priority.desc(),  # 高優先度を先頭に
        Task.created_at.desc()  # 新しいものを先頭に
    ).paginate(page=page, per_page=12, error_out=False)

    # プロジェクト統計
    project_stats = {
        'total_tasks': project.task_count,
        'completed_tasks': project.completed_task_count,
        'in_progress_tasks': project.tasks.filter_by(status=TaskStatus.IN_PROGRESS).count(),
        'todo_tasks': project.tasks.filter_by(status=TaskStatus.TODO).count(),
        'completion_rate': project.completion_rate,
        'status_summary': project.status_summary
    }

    return render_template('project/detail.html',
                         title=f'プロジェクト: {project.name}',
                         project=project,
                         tasks=tasks,
                         project_stats=project_stats,
                         current_status=status_filter,
                         current_priority=priority_filter)

@project_bp.route('/<int:project_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(project_id):
    """プロジェクト編集"""
    project = Project.query.filter_by(
        id=project_id,
        created_by=current_user.id
    ).first_or_404()

    form = ProjectForm(obj=project)

    if form.validate_on_submit():
        try:
            form.populate_obj(project)
            project.updated_at = datetime.utcnow()

            db.session.commit()
            flash(f'プロジェクト「{project.name}」を更新しました！', 'success')
            return redirect(url_for('project.detail', project_id=project.id))

        except Exception as e:
            db.session.rollback()
            flash('プロジェクトの更新に失敗しました。', 'danger')

    return render_template('project/edit.html',
                         title=f'プロジェクト編集: {project.name}',
                         form=form,
                         project=project)
```

</div>

---

## 4. プロジェクトフォームの作成 📝

<div class="concept-box">
<strong>🎓 フォームバリデーションの重要性</strong><br>
ユーザーからの入力は「信頼してはいけない」のが鉄則。フォームバリデーションは、データの品質を保つ最初の防壁です。
</div>

<div class="code-block">

```python
# app/forms/project.py（新規作成）
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField
from wtforms.validators import DataRequired, Length, Optional

class ProjectForm(FlaskForm):
    """プロジェクト作成・編集用フォーム

    バリデーションのポイント：
    - 必須項目の検証
    - 文字数制限
    - HTMLエスケープ（セキュリティ）
    """

    name = StringField(
        'プロジェクト名',
        validators=[
            DataRequired(message='プロジェクト名は必須です'),
            Length(min=1, max=200, message='プロジェクト名は1文字以上200文字以下で入力してください')
        ],
        render_kw={
            'placeholder': '新商品開発プロジェクト',
            'class': 'form-control'
        }
    )

    description = TextAreaField(
        'プロジェクトの説明',
        validators=[
            Optional(),
            Length(max=1000, message='説明は1000文字以下で入力してください')
        ],
        render_kw={
            'placeholder': 'このプロジェクトの目的や概要を入力してください...',
            'class': 'form-control',
            'rows': 4
        }
    )

    color = SelectField(
        'プロジェクトカラー',
        choices=[
            ('#3498db', '🔵 ブルー（デフォルト）'),
            ('#e74c3c', '🔴 レッド'),
            ('#2ecc71', '🟢 グリーン'),
            ('#f39c12', '🟡 オレンジ'),
            ('#9b59b6', '🟣 パープル'),
            ('#1abc9c', '🟦 ティール'),
            ('#34495e', '⚫ ダークグレー'),
            ('#e67e22', '🟠 オレンジ'),
        ],
        default='#3498db',
        render_kw={'class': 'form-select'}
    )

    def validate_name(self, field):
        """カスタムバリデーション例

        学習ポイント：
        - 独自のバリデーションルールを作成できる
        - データベースチェック（重複確認など）も可能
        """
        # 空白のみの名前を防ぐ
        if field.data and not field.data.strip():
            raise ValidationError('プロジェクト名に空白のみは使用できません')
```

</div>

---

## 5. プロジェクト一覧テンプレート 🎨

<div class="real-world">
<strong>🌟 UIの目的</strong><br>
美しいUIは見た目だけでなく、「使いやすさ」「情報の伝達」「ユーザーのモチベーション向上」という重要な役割があります。今回のデザインは、実際のプロダクトでも通用するレベルを目指しています。
</div>

<div class="code-block">

```html
<!-- app/templates/project/index.html -->
{% extends "base.html" %} {% block content %}
<div class="container-fluid">
  <!-- ヘッダー -->
  <div class="d-flex justify-content-between align-items-center mb-4">
    <div>
      <h1 class="mb-1">📁 プロジェクト管理</h1>
      <p class="text-muted mb-0">あなたのプロジェクトを整理・管理しましょう</p>
    </div>
    <a href="{{ url_for('project.create') }}" class="btn btn-primary btn-lg">
      <i class="fas fa-plus"></i> 新しいプロジェクト
    </a>
  </div>

  <!-- 統計情報 -->
  <div class="row mb-4">
    <div class="col-md-6 col-lg-3 mb-3">
      <div class="card bg-primary text-white h-100">
        <div class="card-body text-center">
          <div class="display-6 mb-2">{{ total_projects }}</div>
          <div class="small">総プロジェクト数</div>
        </div>
      </div>
    </div>
    <div class="col-md-6 col-lg-3 mb-3">
      <div class="card bg-info text-white h-100">
        <div class="card-body text-center">
          <div class="display-6 mb-2">{{ total_tasks }}</div>
          <div class="small">総タスク数</div>
        </div>
      </div>
    </div>
    <div class="col-md-6 col-lg-3 mb-3">
      <div class="card bg-success text-white h-100">
        <div class="card-body text-center">
          <div class="display-6 mb-2">
            {% set active_projects = projects_with_stats |
            selectattr('stats.total_tasks', '>', 0) | list | length %} {{
            active_projects }}
          </div>
          <div class="small">アクティブプロジェクト</div>
        </div>
      </div>
    </div>
    <div class="col-md-6 col-lg-3 mb-3">
      <div class="card bg-warning text-dark h-100">
        <div class="card-body text-center">
          <div class="display-6 mb-2">
            {% set total_completion = projects_with_stats |
            sum(attribute='stats.completion_rate') %} {% set avg_completion =
            (total_completion / projects_with_stats|length) if
            projects_with_stats|length > 0 else 0 %} {{
            "%.1f"|format(avg_completion) }}%
          </div>
          <div class="small">平均完了率</div>
        </div>
      </div>
    </div>
  </div>

  <!-- プロジェクトカード -->
  {% if projects_with_stats %}
  <div class="row">
    {% for item in projects_with_stats %} {% set project = item.project %} {%
    set stats = item.stats %}
    <div class="col-lg-4 col-md-6 mb-4">
      <div
        class="card h-100 shadow-sm border-0"
        style="border-left: 4px solid {{ project.color }} !important;"
      >
        <!-- プロジェクトヘッダー -->
        <div
          class="card-header d-flex justify-content-between align-items-center"
          style="background: linear-gradient(135deg, {{ project.color }}15, {{ project.color }}25);"
        >
          <div class="d-flex align-items-center">
            <div
              class="rounded-circle me-2"
              style="width: 20px; height: 20px; background: {{ project.color }};"
            ></div>
            <h6 class="mb-0 fw-bold">{{ project.name }}</h6>
          </div>
          <div class="dropdown">
            <button
              class="btn btn-sm btn-outline-secondary dropdown-toggle"
              data-bs-toggle="dropdown"
            >
              <i class="fas fa-ellipsis-h"></i>
            </button>
            <ul class="dropdown-menu">
              <li>
                <a
                  class="dropdown-item"
                  href="{{ url_for('project.detail', project_id=project.id) }}"
                >
                  <i class="fas fa-eye me-2"></i>詳細表示
                </a>
              </li>
              <li>
                <a
                  class="dropdown-item"
                  href="{{ url_for('project.edit', project_id=project.id) }}"
                >
                  <i class="fas fa-edit me-2"></i>編集
                </a>
              </li>
              <li><hr class="dropdown-divider" /></li>
              <li>
                <a
                  class="dropdown-item text-danger"
                  href="#"
                  onclick="confirmDelete('{{ project.id }}', '{{ project.name }}')"
                >
                  <i class="fas fa-trash me-2"></i>削除
                </a>
              </li>
            </ul>
          </div>
        </div>

        <!-- プロジェクト内容 -->
        <div class="card-body">
          {% if project.description %}
          <p class="card-text text-muted small mb-3">
            {{ project.description[:100] }} {% if project.description|length >
            100 %}...{% endif %}
          </p>
          {% endif %}

          <!-- 統計情報 -->
          <div class="row text-center mb-3">
            <div class="col-4">
              <div class="h5 mb-1 text-primary">{{ stats.total_tasks }}</div>
              <small class="text-muted">総タスク</small>
            </div>
            <div class="col-4">
              <div class="h5 mb-1 text-success">
                {{ stats.completed_tasks }}
              </div>
              <small class="text-muted">完了</small>
            </div>
            <div class="col-4">
              <div class="h5 mb-1 text-info">{{ stats.completion_rate }}%</div>
              <small class="text-muted">進捗率</small>
            </div>
          </div>

          <!-- 進捗バー -->
          {% if stats.total_tasks > 0 %}
          <div class="progress mb-3" style="height: 8px;">
            <div
              class="progress-bar"
              style="width: {{ stats.completion_rate }}%; background: {{ project.color }};"
              role="progressbar"
            ></div>
          </div>
          {% else %}
          <div class="text-center py-2">
            <small class="text-muted">まだタスクがありません</small>
          </div>
          {% endif %}

          <!-- 最終更新 -->
          <small class="text-muted">
            <i class="far fa-clock"></i>
            {{ project.updated_at.strftime('%Y年%m月%d日 更新') }}
          </small>
        </div>

        <!-- アクション -->
        <div class="card-footer bg-transparent">
          <div class="row g-2">
            <div class="col-6">
              <a
                href="{{ url_for('project.detail', project_id=project.id) }}"
                class="btn btn-outline-primary btn-sm w-100"
              >
                <i class="fas fa-eye"></i> 詳細
              </a>
            </div>
            <div class="col-6">
              <a
                href="{{ url_for('task.create', project_id=project.id) }}"
                class="btn btn-sm w-100"
                style="background: {{ project.color }}; color: white; border: none;"
              >
                <i class="fas fa-plus"></i> タスク追加
              </a>
            </div>
          </div>
        </div>
      </div>
    </div>
    {% endfor %}
  </div>

  <!-- ページネーション -->
  {% if projects.pages > 1 %}
  <nav aria-label="プロジェクト一覧ページネーション">
    <ul class="pagination justify-content-center">
      {% if projects.has_prev %}
      <li class="page-item">
        <a
          class="page-link"
          href="{{ url_for('project.index', page=projects.prev_num) }}"
          >前へ</a
        >
      </li>
      {% endif %} {% for page_num in projects.iter_pages() %} {% if page_num %}
      {% if page_num != projects.page %}
      <li class="page-item">
        <a
          class="page-link"
          href="{{ url_for('project.index', page=page_num) }}"
          >{{ page_num }}</a
        >
      </li>
      {% else %}
      <li class="page-item active">
        <span class="page-link">{{ page_num }}</span>
      </li>
      {% endif %} {% else %}
      <li class="page-item disabled">
        <span class="page-link">…</span>
      </li>
      {% endif %} {% endfor %} {% if projects.has_next %}
      <li class="page-item">
        <a
          class="page-link"
          href="{{ url_for('project.index', page=projects.next_num) }}"
          >次へ</a
        >
      </li>
      {% endif %}
    </ul>
  </nav>
  {% endif %} {% else %}
  <!-- 空の状態 -->
  <div class="text-center py-5">
    <div class="display-1 mb-4">📁</div>
    <h3 class="text-muted mb-3">まだプロジェクトがありません</h3>
    <p class="text-muted mb-4">
      最初のプロジェクトを作成して、タスクを整理しましょう！<br />
      プロジェクトを使うことで、関連するタスクをグループ化できます。
    </p>
    <a href="{{ url_for('project.create') }}" class="btn btn-primary btn-lg">
      <i class="fas fa-plus"></i> 最初のプロジェクトを作成
    </a>
  </div>
  {% endif %}
</div>

<!-- 削除確認モーダル -->
<div class="modal fade" id="deleteModal" tabindex="-1">
  <div class="modal-dialog">
    <div class="modal-content">
      <div class="modal-header">
        <h5 class="modal-title">プロジェクト削除の確認</h5>
        <button
          type="button"
          class="btn-close"
          data-bs-dismiss="modal"
        ></button>
      </div>
      <div class="modal-body">
        <p class="mb-0">
          プロジェクト「<span id="deleteProjectName"></span>」を削除しますか？
        </p>
        <small class="text-danger"
          >※
          プロジェクト内のすべてのタスクも削除されます。この操作は取り消せません。</small
        >
      </div>
      <div class="modal-footer">
        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
          キャンセル
        </button>
        <button type="button" class="btn btn-danger" id="confirmDeleteBtn">
          削除する
        </button>
      </div>
    </div>
  </div>
</div>

<script>
  // 削除確認の処理
  function confirmDelete(projectId, projectName) {
    document.getElementById("deleteProjectName").textContent = projectName;
    document.getElementById("confirmDeleteBtn").onclick = function () {
      // 削除フォームを送信
      const form = document.createElement("form");
      form.method = "POST";
      form.action = `/projects/${projectId}/delete`;

      const csrfToken = document
        .querySelector("meta[name=csrf-token]")
        .getAttribute("content");
      const csrfInput = document.createElement("input");
      csrfInput.type = "hidden";
      csrfInput.name = "csrf_token";
      csrfInput.value = csrfToken;
      form.appendChild(csrfInput);

      document.body.appendChild(form);
      form.submit();
    };

    new bootstrap.Modal(document.getElementById("deleteModal")).show();
  }
</script>
{% endblock %}
```

</div>

---

## ポイント解説 💡

<div class="columns">

### 1. **データベース設計の考え方**

正規化により重複を排除し、外部キーで関係性を明確に定義。これにより拡張性と保守性が向上

### 2. **プロパティの活用**

計算が必要な値はプロパティとして定義し、常に最新の値を取得。テンプレートでも使いやすい

</div>

<div class="columns">

### 3. **効率的なクエリ設計**

N+1 問題を避け、必要な情報を一度で取得。SQLAlchemy の機能をフル活用

### 4. **ユーザビリティの向上**

色分け、進捗バー、統計情報により、視覚的に分かりやすい UI を実現

</div>

---

## 今日の成果 🎉

<div class="success">

**実装完了した機能**

- ✅ プロジェクトモデルの作成
- ✅ タスクとプロジェクトの関連付け
- ✅ プロジェクト管理画面（一覧・作成・詳細）
- ✅ 統計情報とビジュアル表示
- ✅ プロジェクト別タスク管理

**動作確認手順**

1. `http://localhost:5000/projects/` でプロジェクト一覧にアクセス
2. 新しいプロジェクトを作成してみる
3. プロジェクトにタスクを追加してみる
4. 統計情報が正しく表示されるか確認

</div>

---

## まとめ ✨

<div class="highlight">

**今日学んだ重要な概念**

- 🗃️ リレーショナルデータベースの設計
- 🔗 外部キーとテーブル間の関係
- 📊 効率的なデータ集計とクエリ最適化
- 🎨 ユーザビリティを考慮した UI 設計
- 🔄 RESTful なルート設計

</div>

**明日はコメント機能を追加して、タスクでのコミュニケーションを可能にします！**

---

### 🧠 理解度チェック（5分）

以下の質問に答えて、今日の学習内容を確認しましょう：

| 質問 | 回答欄 | 解答例 |
|------|--------|--------|
| プロジェクトとタスクの関係性を表すデータベース設計は？ | _____________ | 1対多の関係（外部キー） |
| ユーザーがプロジェクトメンバーかチェックする仕組みは？ | _____________ | 中間テーブル（多対多） |
| プロジェクト専用のタスク一覧を取得するクエリ条件は？ | _____________ | filter_by(project_id=id) |
| 権限がないユーザーのアクセスを防ぐHTTPステータスは？ | _____________ | 403 Forbidden |
| チーム開発で重要な設計原則は？ | _____________ | 責任の分離・権限管理 |

### ✅ セルフチェックリスト

今日の学習で以下ができるようになったかチェック：
- [ ] プロジェクトモデルを設計できる
- [ ] メンバー管理機能を実装できる
- [ ] 権限ベースのアクセス制御ができる
- [ ] プロジェクト専用ダッシュボードが作れる
- [ ] タスクをプロジェクト別にフィルタリングできる
- [ ] 多対多の関係性を理解できた
- [ ] チーム開発の基本パターンを習得できた
- [ ] セキュリティを意識した設計ができる
- [ ] スケーラブルなシステム構築の重要性が理解できた
- [ ] 明日の担当者機能が楽しみになった

**実務レベル到達度**: 今日の内容で、チーム開発に対応したWebアプリが作れるレベルに到達しました！

<div class="info">
お疲れさまでした！プロジェクト管理でタスクがグッと整理しやすくなりましたね 🚀
</div>
