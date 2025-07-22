# Day 4: プロジェクト管理機能の実装

---

## 今日のゴール

プロジェクト管理の基本機能を実装し、Flask アプリケーションでプロジェクトの作成・表示・編集・削除ができるようにします。

---

## なぜこれを学ぶのか？

プロジェクト管理機能は、タスク管理アプリケーションにおいて重要な中核機能です。この機能を実装することで、以下の技術要素を習得できます：

- **データベース設計**: プロジェクトとユーザーの関係（多対多）を正しく設計する
- **CRUD 操作**: 作成（Create）、読み取り（Read）、更新（Update）、削除（Delete）を完全に実装
- **Blueprint 設計**: 機能単位でコードを整理し、保守性を向上させる
- **フォーム処理**: WTForms を使用した安全なフォーム処理を実装

---

## 実装内容

### 1. プロジェクトモデルの設計

プロジェクトの基本情報を管理するモデルを作成します。

```python
# app/models/project.py
class Project(db.Model):
    __tablename__ = "project"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    title: Mapped[str] = mapped_column(db.String(100), nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(db.Text)
    status: Mapped[str] = mapped_column(db.String(20), default="active")
    created_at: Mapped[datetime] = mapped_column(db.DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    created_by: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="SET NULL")
    )
```

**重要なポイント:**

- **型注釈**: SQLAlchemy 2.0 の`Mapped`を使用した型安全な設計
- `title`は必須フィールド（`nullable=False`）
- `index=True`でタイトル検索を高速化
- `created_at`と`updated_at`で作成・更新時刻を自動記録
- `created_by`で作成者を記録（外部キー制約）

### 2. プロジェクトメンバーシップの設計

プロジェクトと参加ユーザーの関係を管理する中間テーブルを作成します。

```python
# app/models/project.py
project_members = db.Table(
    "project_members",
    db.Column(
        "project_id",
        db.Integer,
        db.ForeignKey("project.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    db.Column(
        "user_id",
        db.Integer,
        db.ForeignKey("user.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    db.Column("created_at", db.DateTime, default=datetime.utcnow),
)
```

**設計のポイント:**

- 多対多の関係を中間テーブルで管理
- `CASCADE`によりプロジェクトやユーザーが削除された際の整合性を保つ
- `created_at`で参加日時を記録

### 3. フォームクラスの実装

WTForms を使用してプロジェクト作成・編集フォームを実装します。

```python
# app/forms/project.py
class ProjectForm(FlaskForm):
    title = StringField(
        "プロジェクト名",
        validators=[
            DataRequired(message="プロジェクト名は必須です"),
            Length(max=100, message="プロジェクト名は100文字以内で入力してください"),
        ],
    )
    description = TextAreaField(
        "説明", validators=[Length(max=500, message="説明は500文字以内で入力してください")]
    )
    status = SelectField(
        "ステータス",
        choices=[("active", "アクティブ"), ("completed", "完了")],
        default="active",
    )
    submit = SubmitField("保存")
```

**フォームのバリデーション:**

- `DataRequired`: 必須入力チェック
- `Length`: 文字数制限チェック
- `SelectField`: 選択肢を限定してセキュリティを向上

### 4. ルート（コントローラー）の実装

プロジェクトの CRUD 操作を処理するルートを実装します。

```python
# app/routes/project.py
@project_bp.route("/")
def index():
    projects = Project.query.order_by(Project.created_at.desc()).all()
    form = ProjectForm()
    return render_template("project/index.html", projects=projects, form=form)

@project_bp.route("/create", methods=["POST"])
@login_required
def create():
    form = ProjectForm()
    if form.validate_on_submit():
        project = Project(
            title=form.title.data,
            description=form.description.data,
            status=form.status.data,
            created_by=current_user.id,
        )
        db.session.add(project)
        db.session.commit()
        flash("プロジェクトを作成しました。", "success")
        return redirect(url_for("project.index"))

    # バリデーションエラーの場合
    projects = Project.query.order_by(Project.created_at.desc()).all()
    return render_template("project/index.html", projects=projects, form=form)
```

**設計上の重要な点:**

- `@login_required`でログイン必須機能を実装
- `form.validate_on_submit()`で安全なフォーム処理
- `flash()`でユーザーフィードバック
- エラー時も適切な画面表示

### 5. テンプレートの実装

ユーザーフレンドリーなプロジェクト管理画面を作成します。

```html
<!-- app/templates/project/index.html -->
<div class="l-row is-gutters-md">
  <div class="l-col is-40">
    <div class="panel">
      <h3 class="panel-title">新規登録</h3>
      <form method="POST" action="{{ url_for('project.create') }}">
        {{ form.hidden_tag() }}
        <!-- フォームフィールドの実装 -->
      </form>
    </div>
  </div>
  <div class="l-col is-60">
    <table class="table is-stripe">
      <!-- プロジェクト一覧の表示 -->
    </table>
  </div>
</div>
```

### 6. シードデータの作成

開発・テスト用のサンプルデータを作成します。

```python
# app/seed.py
def seed_test_data():
    # プロジェクトの作成
    project1 = Project(
        title="テストプロジェクト1",
        description="これはテスト用のプロジェクト1です",
        status="active",
        created_by=admin.id
    )
    db.session.add(project1)

    # プロジェクトメンバーの追加
    project1.members.append(admin)
    project1.members.append(user1)

    db.session.commit()
```

## ポイント解説

### 1. データベース設計の重要性

プロジェクトとユーザーの関係は「多対多」です。つまり：

- 1 つのプロジェクトに複数のユーザーが参加できる
- 1 人のユーザーは複数のプロジェクトに参加できる

これを身近な例で説明すると、**「図書館」（プロジェクト）と「利用者」（ユーザー）の関係**のようなものです。1 つの図書館では複数の利用者が読書でき、1 人の利用者は複数の図書館を利用できます。

### 2. フォームのセキュリティ

WTForms を使用することで、以下のセキュリティ対策が自動的に適用されます：

- **CSRF（Cross-Site Request Forgery）攻撃の防止**
- **入力値の検証とサニタイズ**
- **SQL インジェクション攻撃の防止**

### 3. MVC パターンの実装

- **Model**: `Project`クラス（データベースとの対話）
- **View**: テンプレートファイル（画面表示）
- **Controller**: ルート関数（ビジネスロジック）

この分離により、コードの保守性と拡張性が大幅に向上します。

## 今日の成果

完成した機能の動作確認を行います：

1. **アプリケーションの起動**

   ```bash
   poetry run python wsgi.py
   ```

2. **ブラウザでの確認**

   - http://127.0.0.1:5000/projects にアクセス
   - プロジェクト作成フォームが表示される
   - 既存プロジェクトの一覧が表示される

3. **動作確認項目**
   - プロジェクト作成機能
   - プロジェクト一覧表示
   - バリデーションエラー表示
   - フラッシュメッセージの表示

## まとめ

- プロジェクト管理の基本機能を実装しました
- データベース設計における多対多関係を理解しました
- フォームの安全な処理方法を学びました
- MVC パターンに基づいた設計を実践しました
- シードデータを使用した開発効率の向上を体験しました

## 更新履歴

- Day 4: 初版作成
