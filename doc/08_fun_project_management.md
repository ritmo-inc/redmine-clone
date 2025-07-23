# 📋 Day 8: 「みんなでやろう！」プロジェクト機能

## 🎯 **今日の目標**

**「友達や家族と一緒にタスク管理ができる」プロジェクト機能を作ろう！**

**実用度**: ★★★★☆ **友達に自慢度**: ★★★★★

---

## 🎮 **今日完成するもの**

### ✨ **プロジェクト機能**

- プロジェクト作成画面
- プロジェクト一覧表示
- プロジェクト詳細画面
- メンバー参加機能

### 🎊 **「わあ！」ポイント**

- 「勉強会プロジェクト」「家族旅行計画」など、実際のプロジェクトが作れる
- 友達を招待してみんなでタスク管理
- プロジェクトごとにタスクが分かれて見やすい

---

## 🏗️ **プロジェクト機能の設計**

### 📊 **プロジェクトって何？**

**プロジェクト = タスクをまとめるフォルダ**

```
【例】勉強会プロジェクト
├─ 📝 会場予約
├─ 📧 参加者への連絡
├─ 📊 資料作成
└─ 🍕 懇親会の準備

【例】家族旅行プロジェクト
├─ ✈️ 航空券予約
├─ 🏨 ホテル予約
├─ 📋 持ち物リスト作成
└─ 📷 カメラの準備
```

---

## 🗄️ **データベース設計**

### Project モデル

```python
# app/models/project.py
from app import db
from datetime import datetime

class Project(db.Model):
    \"\"\"プロジェクトモデル - みんなで協力するプロジェクト\"\"\"
    id = db.Column(db.Integer, primary_key=True)

    # 基本情報
    name = db.Column(db.String(100), nullable=False,
                     comment='プロジェクト名（例：勉強会、旅行計画）')
    description = db.Column(db.Text,
                           comment='プロジェクトの説明')

    # プロジェクト作成者
    creator_id = db.Column(db.Integer, db.ForeignKey('user.id'),
                          nullable=False, comment='プロジェクト作成者')

    # プロジェクト状態
    status = db.Column(db.String(20), default='active',
                       comment='active: 進行中, completed: 完了, archived: アーカイブ')

    # 日時情報
    created_at = db.Column(db.DateTime, default=datetime.utcnow,
                          comment='作成日時')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow,
                          onupdate=datetime.utcnow, comment='更新日時')

    # 期限設定（オプション）
    due_date = db.Column(db.Date, comment='プロジェクト期限')

    # リレーション
    creator = db.relationship('User', backref='created_projects')
    tasks = db.relationship('Task', backref='project', lazy=True,
                           cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Project {self.name}>'

    @property
    def task_count(self):
        \"\"\"プロジェクト内のタスク数\"\"\"
        return len(self.tasks)

    @property
    def completed_task_count(self):
        \"\"\"完了済みタスク数\"\"\"
        return len([task for task in self.tasks if task.status == 'completed'])

    @property
    def progress_percentage(self):
        \"\"\"進捗率を計算\"\"\"
        if self.task_count == 0:
            return 0
        return int((self.completed_task_count / self.task_count) * 100)
```

### ProjectMember モデル（メンバー管理）

```python
# 同じファイル内に追加
class ProjectMember(db.Model):
    \"\"\"プロジェクトメンバー - 誰がプロジェクトに参加しているか\"\"\"
    id = db.Column(db.Integer, primary_key=True)

    project_id = db.Column(db.Integer, db.ForeignKey('project.id'),
                          nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'),
                       nullable=False)

    # メンバーの役割
    role = db.Column(db.String(20), default='member',
                     comment='owner: オーナー, admin: 管理者, member: メンバー')

    # 参加日時
    joined_at = db.Column(db.DateTime, default=datetime.utcnow,
                         comment='参加日時')

    # リレーション
    project = db.relationship('Project', backref='project_members')
    user = db.relationship('User', backref='project_memberships')

    def __repr__(self):
        return f'<ProjectMember {self.user.username} in {self.project.name}>'
```

---

## 🛣️ **ルート（URL）設計**

### app/routes/project.py

```python
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models.project import Project, ProjectMember
from app.models.user import User
from datetime import datetime

project_bp = Blueprint('project', __name__)

@project_bp.route('/projects')
@login_required
def list_projects():
    \"\"\"プロジェクト一覧 - 自分が参加しているプロジェクトを表示\"\"\"

    # 自分が参加しているプロジェクトを取得
    my_projects = db.session.query(Project).join(ProjectMember).filter(
        ProjectMember.user_id == current_user.id
    ).all()

    return render_template('projects/list.html', projects=my_projects)

@project_bp.route('/projects/new', methods=['GET', 'POST'])
@login_required
def create_project():
    \"\"\"新しいプロジェクトを作成\"\"\"

    if request.method == 'POST':
        # フォームデータを取得
        name = request.form['name']
        description = request.form['description']
        due_date_str = request.form['due_date']

        # 入力チェック
        if not name:
            flash('プロジェクト名は必須です', 'error')
            return render_template('projects/new.html')

        # 期限日付の処理
        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('日付の形式が正しくありません', 'error')
                return render_template('projects/new.html')

        # プロジェクトを作成
        project = Project(
            name=name,
            description=description,
            creator_id=current_user.id,
            due_date=due_date
        )

        db.session.add(project)
        db.session.commit()

        # 作成者を自動的にオーナーとして追加
        member = ProjectMember(
            project_id=project.id,
            user_id=current_user.id,
            role='owner'
        )
        db.session.add(member)
        db.session.commit()

        flash(f'プロジェクト「{name}」を作成しました！🎉', 'success')
        return redirect(url_for('project.view_project', project_id=project.id))

    return render_template('projects/new.html')

@project_bp.route('/projects/<int:project_id>')
@login_required
def view_project(project_id):
    \"\"\"プロジェクト詳細 - タスク一覧とメンバー一覧\"\"\"

    # プロジェクトを取得
    project = Project.query.get_or_404(project_id)

    # メンバーかどうかチェック
    is_member = ProjectMember.query.filter_by(
        project_id=project_id,
        user_id=current_user.id
    ).first()

    if not is_member:
        flash('このプロジェクトにアクセスする権限がありません', 'error')
        return redirect(url_for('project.list_projects'))

    # プロジェクトのタスクを取得
    tasks = project.tasks

    # プロジェクトメンバーを取得
    members = db.session.query(User).join(ProjectMember).filter(
        ProjectMember.project_id == project_id
    ).all()

    return render_template('projects/detail.html',
                         project=project,
                         tasks=tasks,
                         members=members,
                         current_user_role=is_member.role)

@project_bp.route('/projects/<int:project_id>/invite', methods=['GET', 'POST'])
@login_required
def invite_member(project_id):
    \"\"\"プロジェクトにメンバーを招待\"\"\"

    project = Project.query.get_or_404(project_id)

    # オーナーまたは管理者のみ招待可能
    member = ProjectMember.query.filter_by(
        project_id=project_id,
        user_id=current_user.id
    ).first()

    if not member or member.role not in ['owner', 'admin']:
        flash('メンバーを招待する権限がありません', 'error')
        return redirect(url_for('project.view_project', project_id=project_id))

    if request.method == 'POST':
        username = request.form['username']

        # ユーザーを検索
        user = User.query.filter_by(username=username).first()
        if not user:
            flash(f'ユーザー「{username}」が見つかりません', 'error')
            return render_template('projects/invite.html', project=project)

        # 既にメンバーかチェック
        existing_member = ProjectMember.query.filter_by(
            project_id=project_id,
            user_id=user.id
        ).first()

        if existing_member:
            flash(f'{user.username}さんは既にプロジェクトメンバーです', 'info')
            return render_template('projects/invite.html', project=project)

        # メンバーとして追加
        new_member = ProjectMember(
            project_id=project_id,
            user_id=user.id,
            role='member'
        )
        db.session.add(new_member)
        db.session.commit()

        flash(f'{user.username}さんをプロジェクトに招待しました！👥', 'success')
        return redirect(url_for('project.view_project', project_id=project_id))

    return render_template('projects/invite.html', project=project)
```

---

## 🎨 **画面デザイン（HTML テンプレート）**

### プロジェクト一覧画面

```html
<!-- app/templates/projects/list.html -->
{% extends \"layout.html\" %}
{% block title %}プロジェクト一覧{% endblock %}

{% block content %}
<div class=\"container mt-4\">
    <div class=\"row\">
        <div class=\"col-md-12\">
            <div class=\"d-flex justify-content-between align-items-center mb-4\">
                <h2>📋 プロジェクト一覧</h2>
                <a href=\"{{ url_for('project.create_project') }}\"
                   class=\"btn btn-primary\">
                    <i class=\"fas fa-plus\"></i> 新しいプロジェクト
                </a>
            </div>

            {% if projects %}
                <div class=\"row\">
                    {% for project in projects %}
                    <div class=\"col-md-6 col-lg-4 mb-4\">
                        <div class=\"card h-100 shadow-sm hover-card\">
                            <div class=\"card-body\">
                                <div class=\"d-flex justify-content-between align-items-start mb-2\">
                                    <h5 class=\"card-title text-primary\">
                                        {{ project.name }}
                                    </h5>
                                    <span class=\"badge badge-{{ 'success' if project.status == 'active' else 'secondary' }}\">
                                        {{ '進行中' if project.status == 'active' else '完了' }}
                                    </span>
                                </div>

                                <p class=\"card-text text-muted small\">
                                    {{ project.description[:50] }}{% if project.description|length > 50 %}...{% endif %}
                                </p>

                                <!-- 進捗バー -->
                                <div class=\"mb-3\">
                                    <div class=\"d-flex justify-content-between small text-muted mb-1\">
                                        <span>進捗</span>
                                        <span>{{ project.completed_task_count }}/{{ project.task_count }} タスク</span>
                                    </div>
                                    <div class=\"progress\" style=\"height: 8px;\">
                                        <div class=\"progress-bar\"
                                             style=\"width: {{ project.progress_percentage }}%\"
                                             aria-valuenow=\"{{ project.progress_percentage }}\"
                                             aria-valuemin=\"0\"
                                             aria-valuemax=\"100\">
                                        </div>
                                    </div>
                                    <small class=\"text-muted\">{{ project.progress_percentage }}% 完了</small>
                                </div>

                                <!-- プロジェクト情報 -->
                                <div class=\"row small text-muted mb-3\">
                                    <div class=\"col-6\">
                                        <i class=\"fas fa-user\"></i> {{ project.creator.username }}
                                    </div>
                                    <div class=\"col-6\">
                                        <i class=\"fas fa-calendar\"></i> {{ project.created_at.strftime('%m/%d') }}
                                    </div>
                                    {% if project.due_date %}
                                    <div class=\"col-12 mt-1\">
                                        <i class=\"fas fa-clock text-warning\"></i>
                                        期限: {{ project.due_date.strftime('%Y/%m/%d') }}
                                    </div>
                                    {% endif %}
                                </div>

                                <a href=\"{{ url_for('project.view_project', project_id=project.id) }}\"
                                   class=\"btn btn-outline-primary btn-sm btn-block\">
                                    プロジェクトを開く
                                </a>
                            </div>
                        </div>
                    </div>
                    {% endfor %}
                </div>
            {% else %}
                <div class=\"text-center mt-5\">
                    <div class=\"mb-4\">
                        <i class=\"fas fa-folder-open fa-4x text-muted\"></i>
                    </div>
                    <h4 class=\"text-muted\">まだプロジェクトがありません</h4>
                    <p class=\"text-muted\">
                        最初のプロジェクトを作成して、<br>
                        友達や家族と一緒にタスク管理を始めましょう！
                    </p>
                    <a href=\"{{ url_for('project.create_project') }}\"
                       class=\"btn btn-primary\">
                        <i class=\"fas fa-plus\"></i> 最初のプロジェクトを作成
                    </a>
                </div>
            {% endif %}
        </div>
    </div>
</div>

<style>
.hover-card {
    transition: transform 0.2s ease-in-out;
}

.hover-card:hover {
    transform: translateY(-2px);
}

.progress {
    background-color: #e9ecef;
}

.progress-bar {
    background: linear-gradient(45deg, #007bff, #0056b3);
}
</style>
{% endblock %}
```

### プロジェクト作成画面

```html
<!-- app/templates/projects/new.html -->
{% extends \"layout.html\" %}
{% block title %}新しいプロジェクト{% endblock %}

{% block content %}
<div class=\"container mt-4\">
    <div class=\"row justify-content-center\">
        <div class=\"col-md-8 col-lg-6\">
            <div class=\"card shadow\">
                <div class=\"card-header bg-primary text-white\">
                    <h4 class=\"mb-0\">
                        <i class=\"fas fa-plus\"></i> 新しいプロジェクト作成
                    </h4>
                </div>
                <div class=\"card-body\">
                    <form method=\"POST\">
                        <div class=\"form-group\">
                            <label for=\"name\">プロジェクト名 <span class=\"text-danger\">*</span></label>
                            <input type=\"text\"
                                   class=\"form-control\"
                                   id=\"name\"
                                   name=\"name\"
                                   placeholder=\"例：勉強会、家族旅行、新商品開発\"
                                   required>
                            <small class=\"form-text text-muted\">
                                みんなが分かりやすい名前をつけましょう
                            </small>
                        </div>

                        <div class=\"form-group\">
                            <label for=\"description\">プロジェクトの説明</label>
                            <textarea class=\"form-control\"
                                      id=\"description\"
                                      name=\"description\"
                                      rows=\"4\"
                                      placeholder=\"どんなプロジェクトか、目標などを書いてください（任意）\"></textarea>
                            <small class=\"form-text text-muted\">
                                メンバーがプロジェクトの目的を理解できるように説明しましょう
                            </small>
                        </div>

                        <div class=\"form-group\">
                            <label for=\"due_date\">期限（任意）</label>
                            <input type=\"date\"
                                   class=\"form-control\"
                                   id=\"due_date\"
                                   name=\"due_date\">
                            <small class=\"form-text text-muted\">
                                プロジェクト全体の期限があれば設定してください
                            </small>
                        </div>

                        <div class=\"form-group text-center\">
                            <button type=\"submit\" class=\"btn btn-primary btn-lg\">
                                <i class=\"fas fa-rocket\"></i> プロジェクト作成
                            </button>
                            <a href=\"{{ url_for('project.list_projects') }}\"
                               class=\"btn btn-secondary btn-lg ml-2\">
                                キャンセル
                            </a>
                        </div>
                    </form>
                </div>
            </div>

            <!-- 作成のヒント -->
            <div class=\"card mt-4\">
                <div class=\"card-header bg-info text-white\">
                    <h6 class=\"mb-0\">💡 プロジェクト作成のヒント</h6>
                </div>
                <div class=\"card-body\">
                    <div class=\"row\">
                        <div class=\"col-md-6\">
                            <h6>📚 学習系</h6>
                            <ul class=\"small\">
                                <li>英語学習プロジェクト</li>
                                <li>資格試験対策</li>
                                <li>プログラミング学習</li>
                            </ul>
                        </div>
                        <div class=\"col-md-6\">
                            <h6>🏠 家族系</h6>
                            <ul class=\"small\">
                                <li>家族旅行計画</li>
                                <li>引っ越し準備</li>
                                <li>イベント企画</li>
                            </ul>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}
```

---

## 🔧 **Task モデルの更新**

プロジェクト機能に対応するため、既存の Task モデルを更新します：

```python
# app/models/task.py に project_id を追加
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default='todo')
    priority = db.Column(db.String(10), default='medium')

    # プロジェクトとの関連を追加
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=True)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = db.relationship('User', backref='tasks')

    def __repr__(self):
        return f'<Task {self.title}>'
```

---

## 🚀 **今日の実装手順**

### Step 1: データベースモデル作成

```bash
# 新しいモデルファイルを作成
touch app/models/project.py
```

### Step 2: app/**init**.py の更新

```python
# app/__init__.py
from app.models.project import Project, ProjectMember
```

### Step 3: データベース更新

```bash
# データベースを更新
python init_db.py
```

### Step 4: ルート登録

```python
# app/__init__.py
from app.routes.project import project_bp
app.register_blueprint(project_bp)
```

### Step 5: 動作確認

1. アプリ起動: `python wsgi.py`
2. `/projects` にアクセス
3. プロジェクト作成テスト
4. メンバー招待テスト

---

## 🎉 **今日の成果**

### ✅ **完成した機能**

- プロジェクト作成・一覧・詳細
- プロジェクトメンバー管理
- 進捗率表示
- メンバー招待機能

### 🌟 **「友達に自慢ポイント」**

- 「見て！自分でプロジェクト管理ツール作ったよ！」
- 「君も招待するから一緒に使おう！」
- 「進捗がリアルタイムで見えるんだ！」

### 🚀 **明日への期待**

明日は「君の担当はこれ！」担当者機能で、プロジェクト内のタスクを誰が担当するか決められるようになる！

---

## 💡 **学習ポイント**

1. **リレーション設計**: Project と Task の関係
2. **権限管理**: オーナー、管理者、メンバーの役割
3. **UI/UX**: 使いやすいプロジェクト管理画面
4. **チーム機能**: 複数ユーザーでの協力

**今日もお疲れさま！プロジェクト機能でチーム開発の第一歩だ！** 🎊
