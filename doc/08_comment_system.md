# Day 8: 💬 コメント機能でコミュニケーション

---

marp: true
theme: default
class:

- lead
- invert
  paginate: true
  backgroundColor: #1e1e2e
  color: #cdd6f4
  style: |
  .columns {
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
  .step-box {
  background: #45475a;
  border-left: 4px solid #a6e3a1;
  padding: 1rem;
  margin: 1rem 0;
  }
  section {
  background: linear-gradient(135deg, #1e1e2e 0%, #313244 100%);
  }
  h1, h2, h3 {
  color: #cba6f7;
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
  .success {
  color: #a6e3a1;
  }
  .warning {
  color: #f9e2af;
  }
  .info {
  color: #89b4fa;
  }

---

## 今日のゴール 🎯

**タスクにコメント機能を追加して、作業の進捗や気づきを記録できるシステムを作る**

<div class="highlight">
一人でも、チームでも使える本格的なタスク管理システムへのグレードアップ！
</div>

---

## なぜコメント機能が重要なのか？ 🤔

<div class="columns">

**日常生活での例**

- 📚 教科書の「メモ書き」
- 📱 LINE での「返信機能」
- 📝 日記の「後から追記」

**実際のタスク管理で起こること**

- 💡 作業中に気づいたことをメモしたい
- 📊 進捗状況を時系列で記録したい
- 🤝 チームメンバーと情報共有したい
- 🔍 後から「なぜそうしたか」を振り返りたい

</div>

<div class="real-world">
<strong>🌟 実際の開発現場では</strong><br>
GitHubのPull Request、JiraのIssue、SlackのThread...すべてのプロジェクト管理ツールにコメント機能があります。なぜなら「記録」と「コミュニケーション」こそが、成功するプロジェクトの鍵だからです！
</div>

---

## 学習の進め方 📚

<div class="concept-box">
<strong>🎓 今日の学習スタイル</strong><br>
今日も「小さなステップを積み重ねる」方式で進めます。コメント機能は複雑に見えますが、実は「データベースの基本操作」の組み合わせです。一つずつ理解しながら進めましょう！
</div>

### 今日のロードマップ：

1. **コメントモデル**の設計（データの構造を考える）
2. **コメント表示**機能（まずは見えるようにする）
3. **コメント投稿**機能（ユーザーが書き込めるようにする）
4. **リアルタイム更新**（投稿後すぐに表示される）
5. **美しい UI**でユーザビリティ向上

---

## ステップ 1: コメントの「入れ物」を作ろう 🗃️

まずはコメントを保存するためのデータベースモデルから：

<div class="step-box">
<strong>💡 なぜモデルから作るの？</strong><br>
家を建てるときに基礎工事から始めるように、Webアプリケーションも「データの構造」から設計します。これがしっかりしていないと、後で大変なことになります！
</div>

<div class="code-block">

```python
# app/models/comment.py（新規作成）
from datetime import datetime
from app import db

class Comment(db.Model):
    """コメントモデル

    タスクに対するコメント（メモ、進捗報告、質問など）を保存
    """
    __tablename__ = 'comments'

    # 基本情報
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False, comment='コメント内容')

    # タイムスタンプ
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow,
                          onupdate=datetime.utcnow, nullable=False)

    # 関連性（外部キー）
    task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'),
                       nullable=False, comment='対象タスクID')
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'),
                       nullable=False, comment='投稿者ID')

    # リレーション
    # 「一つのタスクには複数のコメントがある」
    task = db.relationship('Task', backref='comments')
    # 「一人のユーザーは複数のコメントを投稿できる」
    user = db.relationship('User', backref='comments')

    def __repr__(self):
        return f'<Comment on Task {self.task_id} by {self.user.name}>'

    @property
    def created_at_formatted(self):
        """日本語での日時表示

        例：「2024年1月15日 14:30」
        """
        return self.created_at.strftime('%Y年%m月%d日 %H:%M')

    @property
    def created_at_relative(self):
        """相対時間での表示

        例：「3分前」「1時間前」「2日前」
        """
        now = datetime.utcnow()
        diff = now - self.created_at

        if diff.days > 0:
            return f'{diff.days}日前'
        elif diff.seconds > 3600:
            hours = diff.seconds // 3600
            return f'{hours}時間前'
        elif diff.seconds > 60:
            minutes = diff.seconds // 60
            return f'{minutes}分前'
        else:
            return 'たった今'
```

</div>

<div class="concept-box">
<strong>🎓 データベース設計のポイント</strong><br>
<code>task_id</code>と<code>user_id</code>が外部キーになっていることで、「どのタスクの」「誰による」コメントかが明確に記録されます。これがリレーショナルデータベースの強力な機能です！
</div>

---

## ステップ 2: データベースを更新しよう 🔧

新しいモデルを作ったので、データベースに反映する必要があります：

<div class="step-box">
<strong>💡 マイグレーションって何？</strong><br>
データベースの構造を変更する作業のことです。新しいテーブルを追加したり、既存のテーブルに列を追加したりする時に使います。
</div>

<div class="code-block">

```python
# まず、app/models/__init__.py に新しいモデルを追加
from .user import User
from .task import Task
from .project import Project
from .comment import Comment  # ← これを追加

# すべてのモデルを __all__ に含める
__all__ = ['User', 'Task', 'Project', 'Comment']
```

</div>

<div class="code-block">

```bash
# ターミナルでマイグレーションを実行
# 1. マイグレーションファイルを生成
flask db migrate -m "Add comment model"

# 2. データベースに反映
flask db upgrade
```

</div>

<div class="real-world">
<strong>🌟 実際の開発現場では</strong><br>
マイグレーションは「プロジェクトの歴史」です。チーム開発では、データベースの変更を全員で共有する重要な仕組みです。GitHubと組み合わせることで、コードとデータベース構造の変更を同期できます。
</div>

---

## ステップ 3: コメント表示機能を作ろう 👀

まずは既存のコメントを表示する機能から作ります：

<div class="code-block">

```python
# app/routes/task.py の detail関数を修正
@task_bp.route('/<int:task_id>')
@login_required
def detail(task_id):
    """タスク詳細表示（コメント機能付き）"""

    # タスクを取得（権限チェック付き）
    task = Task.query.filter_by(
        id=task_id,
        created_by=current_user.id
    ).first_or_404()

    # ✨ 新機能：このタスクのコメントを取得
    comments = Comment.query.filter_by(task_id=task_id)\
                           .order_by(Comment.created_at.desc())\
                           .all()

    return render_template('task/detail.html',
                         title=f'タスク: {task.title}',
                         task=task,
                         comments=comments)  # ← コメント一覧を追加
```

</div>

---

## ステップ 4: コメント投稿用のフォームを作ろう 📝

ユーザーがコメントを書き込むためのフォームを作成：

<div class="code-block">

```python
# app/forms/comment.py（新規作成）
from flask_wtf import FlaskForm
from wtforms import TextAreaField, SubmitField
from wtforms.validators import DataRequired, Length

class CommentForm(FlaskForm):
    """コメント投稿用フォーム"""

    content = TextAreaField(
        'コメント',
        validators=[
            DataRequired(message='コメントを入力してください'),
            Length(min=1, max=1000, message='コメントは1文字以上1000文字以下で入力してください')
        ],
        render_kw={
            'placeholder': '進捗報告や気づいたことを記録しましょう...',
            'class': 'form-control',
            'rows': 3
        }
    )

    submit = SubmitField('コメントを投稿', render_kw={'class': 'btn btn-primary'})
```

</div>

---

## ステップ 5: コメント投稿機能を追加 ✍️

<div class="code-block">

```python
# app/routes/task.py にコメント投稿機能を追加

from app.forms.comment import CommentForm
from app.models.comment import Comment

@task_bp.route('/<int:task_id>')
@login_required
def detail(task_id):
    """タスク詳細表示（完全版）"""

    task = Task.query.filter_by(
        id=task_id,
        created_by=current_user.id
    ).first_or_404()

    # コメント一覧を取得
    comments = Comment.query.filter_by(task_id=task_id)\
                           .order_by(Comment.created_at.desc())\
                           .all()

    # ✨ 新機能：コメント投稿フォーム
    comment_form = CommentForm()

    return render_template('task/detail.html',
                         title=f'タスク: {task.title}',
                         task=task,
                         comments=comments,
                         comment_form=comment_form)

@task_bp.route('/<int:task_id>/comments', methods=['POST'])
@login_required
def add_comment(task_id):
    """コメント投稿処理"""

    # タスクの存在と権限をチェック
    task = Task.query.filter_by(
        id=task_id,
        created_by=current_user.id
    ).first_or_404()

    form = CommentForm()

    if form.validate_on_submit():
        try:
            # 新しいコメントを作成
            comment = Comment(
                content=form.content.data,
                task_id=task_id,
                user_id=current_user.id
            )

            # データベースに保存
            db.session.add(comment)
            db.session.commit()

            flash('コメントを投稿しました！', 'success')

        except Exception as e:
            db.session.rollback()
            flash('コメントの投稿に失敗しました。', 'danger')
            print(f"Comment creation error: {e}")

    # 詳細画面にリダイレクト
    return redirect(url_for('task.detail', task_id=task_id))
```

</div>

<div class="concept-box">
<strong>🎓 なぜPOSTメソッド？</strong><br>
コメント投稿は「データを変更する」操作なので、HTTPのPOSTメソッドを使います。GETは「データを取得するだけ」、POSTは「データを変更する」というのがWeb開発の基本ルールです。
</div>

---

## ステップ 6: 美しいコメント表示画面を作ろう 🎨

<div class="code-block">

```html
<!-- app/templates/task/detail.html にコメントセクションを追加 -->

<!-- 既存のタスク詳細表示の後に追加 -->

<!-- ✨ コメントセクション -->
<div class="row mt-5">
  <div class="col-12">
    <div class="card">
      <div
        class="card-header d-flex justify-content-between align-items-center"
      >
        <h5 class="mb-0">💬 コメント ({{ comments|length }}件)</h5>
        <small class="text-muted">進捗や気づきを記録しましょう</small>
      </div>

      <!-- コメント投稿フォーム -->
      <div class="card-body border-bottom">
        <form
          method="POST"
          action="{{ url_for('task.add_comment', task_id=task.id) }}"
        >
          {{ comment_form.hidden_tag() }}
          <div class="mb-3">
            {{ comment_form.content.label(class="form-label") }} {{
            comment_form.content }} {% if comment_form.content.errors %} {% for
            error in comment_form.content.errors %}
            <div class="text-danger small">{{ error }}</div>
            {% endfor %} {% endif %}
          </div>
          <div class="d-flex justify-content-end">
            {{ comment_form.submit }}
          </div>
        </form>
      </div>

      <!-- コメント一覧 -->
      <div class="card-body">
        {% if comments %} {% for comment in comments %}
        <div
          class="d-flex mb-4 {% if not loop.last %}border-bottom pb-3{% endif %}"
        >
          <!-- ユーザーアイコン -->
          <div class="flex-shrink-0 me-3">
            <div
              class="bg-primary text-white rounded-circle d-flex align-items-center justify-content-center"
              style="width: 40px; height: 40px;"
            >
              {{ comment.user.name[0].upper() }}
            </div>
          </div>

          <!-- コメント内容 -->
          <div class="flex-grow-1">
            <div class="d-flex justify-content-between align-items-start mb-2">
              <div>
                <strong>{{ comment.user.name }}</strong>
                <small class="text-muted ms-2">
                  {{ comment.created_at_relative }} ({{
                  comment.created_at_formatted }})
                </small>
              </div>

              {% if comment.user_id == current_user.id %}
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
                      href="#"
                      onclick="editComment({{ comment.id }})"
                    >
                      <i class="fas fa-edit me-2"></i>編集
                    </a>
                  </li>
                  <li>
                    <a
                      class="dropdown-item text-danger"
                      href="#"
                      onclick="deleteComment({{ comment.id }})"
                    >
                      <i class="fas fa-trash me-2"></i>削除
                    </a>
                  </li>
                </ul>
              </div>
              {% endif %}
            </div>

            <div class="comment-content">
              {{ comment.content | replace('\n', '<br />') | safe }}
            </div>
          </div>
        </div>
        {% endfor %} {% else %}
        <!-- コメントが無い場合 -->
        <div class="text-center py-4">
          <i class="fas fa-comments fa-2x text-muted mb-3"></i>
          <p class="text-muted">まだコメントがありません</p>
          <p class="text-muted small">最初のコメントを投稿してみましょう！</p>
        </div>
        {% endif %}
      </div>
    </div>
  </div>
</div>
```

</div>

---

## 動作確認をしてみよう！ ✅

<div class="success">

ここまでの機能を確認してみましょう：

1. **サーバー起動**

   ```bash
   task run
   ```

2. **テスト手順**

   - タスク詳細画面にアクセス
   - コメント投稿フォームが表示されているか確認
   - 実際にコメントを投稿してみる
   - 投稿後に一覧に表示されるか確認

3. **チェックポイント**
   - フォームバリデーションが動作するか
   - 相対時間表示（「〇分前」）が正しく表示されるか
   - コメント数のカウントが正しいか

</div>

---

## 今日学んだポイント 💡

<div class="columns">

### 1. **データモデリング**

現実世界の「コメント」という概念をデータベースの構造に落とし込む設計思考

### 2. **リレーション設計**

タスクとコメント、ユーザーとコメントの関係を外部キーで表現

</div>

<div class="columns">

### 3. **段階的開発**

「表示 → 投稿 →UI 改善」の順番で、少しずつ機能を積み上げる手法

### 4. **ユーザビリティ**

相対時間表示など、ユーザーにとって分かりやすい情報提示

</div>

---

## まとめ ✨

<div class="highlight">

**今日実装した機能**

- 💬 コメントモデルの設計・実装
- 📝 コメント投稿機能
- 👀 コメント表示機能
- 🎨 美しいコメント UI
- ⏰ 相対時間表示

</div>

**明日は検索機能を追加して、大量のタスクからでも必要な情報を素早く見つけられるようにします！**

<div class="info">
お疲れさまでした！コメント機能でタスク管理がぐっと実用的になりましたね 🚀
</div>
