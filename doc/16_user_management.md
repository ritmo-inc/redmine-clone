---
marp: true
theme: default
class:
  - lead
  - invert

style: |
  .user-hero {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin: 20px 0;
    text-align: center;
    box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
  }
  .management-box {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    color: white;
    padding: 20px;
    border-radius: 12px;
    margin: 20px 0;
    box-shadow: 0 8px 25px rgba(240, 147, 251, 0.25);
  }
  .code-elegant {
    background: linear-gradient(135deg, #2d3748 0%, #1a1a1a 100%);
    color: #f7fafc;
    padding: 20px;
    border-radius: 10px;
    margin: 15px 0;
    border-left: 4px solid #667eea;
  }
  .principle-box {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
    color: white;
    padding: 15px;
    border-radius: 8px;
    margin: 15px 0;
    box-shadow: 0 6px 20px rgba(79, 172, 254, 0.2);
  }
---

# Day 16: 👥 シンプルユーザー管理

<div class="user-hero">

## 今日学ぶこと 🎯

**既存のユーザー管理機能を理解し、チームメンバーの基本的な管理ができるようにする**

チームワークの基盤となる、スマートなユーザー管理システムをマスター！

---

### 📊 実装ステップ一覧

| パート | 内容 | ステップ数 | 所要時間 |
|--------|------|-----------|----------|
| **Part 1** | ユーザー機能確認 | 2ステップ | 15分 |
| **Part 2** | ユーザー一覧機能 | 2ステップ | 10分 |
| **Part 3** | ユーザー詳細表示 | 2ステップ | 15分 |
| **Part 4** | ユーザー編集機能 | 2ステップ | 20分 |
| **Part 5** | 新規ユーザー作成 | 1ステップ | 15分 |
| **合計** | - | **9ステップ** | **約75分** |

---

### 👥 ユーザー管理機能概要

| 機能名 | 用途 | 権限 | 実装方法 |
|--------|------|------|----------|
| **ユーザー一覧** | メンバー一覧表示 | 管理者のみ | ページネーション付き |
| **ユーザー詳細** | 統計情報表示 | 本人・管理者 | タスク完了率表示 |
| **ユーザー編集** | プロフィール更新 | 本人・管理者 | パスワード変更含む |
| **新規作成** | アカウント登録 | 管理者のみ | 重複チェック付き |

---

### 📊 ユーザー情報項目

| 情報項目 | データ型 | 必須 | 用途 |
|------------|----------|------|------|
| **username** | String(80) | ✓ | ログインID |
| **email** | String(120) | ✓ | メールアドレス |
| **display_name** | String(100) | - | 表示名 |
| **is_admin** | Boolean | - | 管理者権限 |
| **is_active** | Boolean | - | アカウント有効状態 |

---

### 🔒 権限制御システム

| 操作対象 | 管理者 | 一般ユーザー | 本人 |
|------------|-------|------------|--------|
| **一覧表示** | 全ユーザー | 自分のみ | - |
| **詳細表示** | 全ユーザー | 不可 | 可能 |
| **編集** | 全ユーザー | 不可 | 可能 |
| **新規作成** | 可能 | 不可 | 不可 |

</div>

---

## なぜこれを学ぶのか？ 🤔

プロジェクト管理ツールでは、**チームメンバーの情報を適切に管理**することが重要です。

<div class="management-box">

**👥 ユーザー管理の重要性**

**例え話**: オーケストラの指揮者のように！

- 🎼 誰がどのパートを担当しているか把握
- 📞 効率的なコミュニケーションの実現
- 📊 個人のパフォーマンス追跡
- 🔐 適切な権限管理

チームの調和と生産性向上の基盤となります！

</div>

---

## 実装内容 🛠️

### ステップ 1: 現在のユーザー管理機能の確認

<div class="code-elegant">

既存のユーザーモデルを確認しましょう：

```python
# app/models/user.py から抜粋
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    display_name = db.Column(db.String(100))
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # リレーション
    created_tasks = db.relationship('Task', foreign_keys='Task.created_by')
    assigned_tasks = db.relationship('Task', foreign_keys='Task.assignee_id')
```

### ステップ 2: ユーザー一覧機能の確認

```python
# app/routes/user.py から抜粋
@user_bp.route('/')
@login_required
def index():
    """ユーザー一覧"""
    page = request.args.get('page', 1, type=int)
    per_page = 10

    # 管理者のみ全ユーザーを表示、一般ユーザーは自分のみ
    if current_user.is_admin:
        users = User.query.filter_by(is_active=True).order_by(User.created_at.desc())
    else:
        users = User.query.filter_by(id=current_user.id)

    users = users.paginate(page=page, per_page=per_page, error_out=False)

    return render_template('user/index.html', title='ユーザー一覧', users=users)
```

### ステップ 3: ユーザー詳細表示

```python
# app/routes/user.py から抜粋
@user_bp.route('/<int:id>')
@login_required
def detail(id):
    """ユーザー詳細"""
    user = User.query.get_or_404(id)

    # 権限チェック: 管理者または本人のみアクセス可能
    if not (current_user.is_admin or current_user.id == id):
        flash('このユーザー情報を閲覧する権限がありません', 'danger')
        return redirect(url_for('user.index'))

    # タスク統計の計算
    total_tasks = Task.query.filter_by(assignee_id=id).count()
    completed_tasks = Task.query.filter_by(
        assignee_id=id,
        status=TaskStatus.DONE
    ).count()

    stats = {
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'completion_rate': round((completed_tasks / total_tasks * 100) if total_tasks > 0 else 0, 1)
    }

    return render_template('user/detail.html', user=user, stats=stats)
```

### ステップ 4: ユーザー編集機能

```python
# app/routes/user.py から抜粋
@user_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    """ユーザー編集"""
    user = User.query.get_or_404(id)

    # 権限チェック: 管理者または本人のみ編集可能
    if not (current_user.is_admin or current_user.id == id):
        flash('このユーザーを編集する権限がありません', 'danger')
        return redirect(url_for('user.detail', id=id))

    form = UserForm(obj=user)

    if form.validate_on_submit():
        user.display_name = form.display_name.data
        user.email = form.email.data

        # 管理者のみが管理者権限を変更可能
        if current_user.is_admin:
            user.is_admin = form.is_admin.data
            user.is_active = form.is_active.data

        # パスワード変更がある場合
        if form.password.data:
            user.set_password(form.password.data)

        db.session.commit()
        flash('ユーザー情報を更新しました', 'success')
        return redirect(url_for('user.detail', id=id))

    return render_template('user/edit.html', form=form, user=user)
```

### ステップ 5: ユーザー作成機能（管理者のみ）

```python
# app/routes/user.py から抜粋
@user_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """新規ユーザー作成（管理者のみ）"""
    if not current_user.is_admin:
        flash('ユーザーを作成する権限がありません', 'danger')
        return redirect(url_for('user.index'))

    form = UserForm()

    if form.validate_on_submit():
        # ユーザー名とメールアドレスの重複チェック
        existing_user = User.query.filter(
            db.or_(
                User.username == form.username.data,
                User.email == form.email.data
            )
        ).first()

        if existing_user:
            flash('そのユーザー名またはメールアドレスは既に使用されています', 'danger')
        else:
            user = User(
                username=form.username.data,
                email=form.email.data,
                display_name=form.display_name.data,
                is_admin=form.is_admin.data
            )
            user.set_password(form.password.data)

            db.session.add(user)
            db.session.commit()

            flash(f'ユーザー「{user.username}」を作成しました', 'success')
            return redirect(url_for('user.index'))

    return render_template('user/create.html', form=form)
```

### ステップ 6: ユーザーフォーム

```python
# app/forms/user.py から抜粋
class UserForm(FlaskForm):
    """ユーザー作成・編集フォーム"""
    username = StringField('ユーザー名',
                          validators=[DataRequired(), Length(min=3, max=80)])

    email = EmailField('メールアドレス',
                      validators=[DataRequired(), Email()])

    display_name = StringField('表示名',
                              validators=[Optional(), Length(max=100)])

    password = PasswordField('パスワード',
                           validators=[Optional(), Length(min=6)])

    password_confirm = PasswordField('パスワード確認',
                                   validators=[EqualTo('password')])

    is_admin = BooleanField('管理者権限')
    is_active = BooleanField('アカウント有効', default=True)

    submit = SubmitField('保存')
```

---

## ポイント解説

**基本ユーザー管理の重要な概念**

1. **権限分離**: 管理者と一般ユーザーのアクセス制御
2. **自己管理**: ユーザーは自分の情報を編集可能
3. **データ整合性**: ユーザー名とメールアドレスの重複チェック
4. **統計情報**: タスクの完了率などの基本的な統計

往々にして、ユーザー管理は厩舎の人員名簿と同じですな。**誰がどの役割で、どんな実績を持っているかを一目で把握できる**ことが重要というわけです。

---

## 今日の成果確認

このステップで学んだ機能の動作確認：

| 確認項目 | ユーザー種別 | 期待する動作 |
|---------|----------|-------------|
| **ユーザー一覧** | 管理者 | 全ユーザー一覧が表示される |
| **アクセス制限** | 一般ユーザー | 自分の情報のみ表示される |
| **プロフィール編集** | 本人・管理者 | ユーザー情報を更新できる |
| **新規ユーザー作成** | 管理者のみ | 新しいアカウントが作成できる |
| **統計情報** | ユーザー詳細 | タスク完了率などが表示される |

---

## まとめ

- **シンプルな権限モデル**: 管理者と一般ユーザーの 2 段階制御
- **基本的な CRUD**: ユーザーの作成・表示・編集機能
- **適切なアクセス制御**: 権限に応じた機能制限
- **統計情報**: ユーザーのタスク実績表示

明日は作業レポート機能で、プロジェクトの進捗を可視化します！
