# Day 5: タスク管理機能の実装

## 今日のゴール

タスク管理の基本機能を実装し、タスクの作成・表示・編集・削除、そして優先度とステータス管理ができるようにします。

## なぜこれを学ぶのか？

タスク管理機能は、このアプリケーションの最も重要な機能です。この機能を実装することで、以下の高度な技術要素を習得できます：

- **列挙型（Enum）の活用**: ステータスや優先度を安全に管理
- **複雑なリレーション**: プロジェクト・ユーザー・タスクの3つの関係を正しく設計
- **フィルタリング機能**: データの絞り込み表示
- **動的フォーム**: 状況に応じてフォームの内容を変更

## 実装内容

### 1. タスクステータスの列挙型設計

タスクの状態を安全に管理するためのEnum型を実装します。

```python
# app/models/task.py
class TaskStatus(str, Enum):
    """Task status enum class"""
    
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    
    @property
    def label(self) -> str:
        return {
            self.TODO: "未対応",
            self.IN_PROGRESS: "進行中",
            self.DONE: "完了",
        }[self]
    
    @property
    def badge_color(self) -> str:
        return {
            self.TODO: "secondary",
            self.IN_PROGRESS: "primary",
            self.DONE: "success",
        }[self]
```

**設計のポイント:**
- `str`を継承することでデータベースに文字列として保存
- `label`プロパティで日本語表示名を提供
- `badge_color`プロパティでUI表示色を管理

### 2. タスク優先度の設計

タスクの重要度を管理するためのEnum型を実装します。

```python
# app/models/task.py
class TaskPriority(int, Enum):
    """タスク優先度の列挙型クラス"""
    
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    
    @property
    def label(self) -> str:
        return {
            self.LOW: "低",
            self.MEDIUM: "中",
            self.HIGH: "高",
        }[self]
    
    @property
    def badge_color(self) -> str:
        return {
            self.LOW: "info",
            self.MEDIUM: "warning",
            self.HIGH: "danger",
        }[self]
```

**優先度設計の理由:**
- 数値として保存することで並び替えが容易
- 3段階に限定することで選択の迷いを排除
- 色分けによる視覚的な判別を可能にする

### 3. タスクモデルの実装

タスクの全ての情報を管理するモデルを作成します。

```python
# app/models/task.py
class Task(db.Model):
    __tablename__ = "task"
    
    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    title: Mapped[str] = mapped_column(db.String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(db.Text)
    status: Mapped[TaskStatus] = mapped_column(
        SQLAlchemyEnum(TaskStatus), nullable=False, default=TaskStatus.TODO
    )
    priority: Mapped[int] = mapped_column(db.Integer, default=0)
    estimated_hours: Mapped[Optional[float]] = mapped_column(db.Float)
    user_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="SET NULL")
    )
    assignee_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="SET NULL")
    )
    project_id: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("project.id", ondelete="CASCADE"), nullable=False
    )
    created_by: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False
    )
    start_at: Mapped[Optional[datetime]] = mapped_column(db.DateTime, nullable=True)
    time_spent: Mapped[float] = mapped_column(db.Float, default=0)
```

**重要なリレーション:**
- `user_id`: タスクの作成者
- `assignee_id`: タスクの担当者（作成者と担当者は異なる場合がある）
- `project_id`: 所属するプロジェクト（必須）
- `created_by`: 作成者（削除時の整合性を保つため）

### 4. バリデーション機能の実装

データの整合性を保つための検証ロジックを実装します。

```python
# app/models/task.py
@validates("title")
def validate_title(self, key: str, value: str) -> str:
    """タイトルの妥当性を検証する"""
    if not value or len(value.strip()) == 0:
        raise ValidationError("タイトルは必須です")
    if len(value) > 100:
        raise ValidationError("タイトルは100文字以内で入力してください")
    return value.strip()

@validates("estimated_hours")
def validate_estimated_hours(self, key: str, value: Optional[float]) -> Optional[float]:
    """見積もり時間を検証する"""
    if value is not None and value < 0:
        raise ValidationError("見積もり時間は0以上の値を入力してください")
    if value is not None and value > 1000:
        raise ValidationError("見積もり時間は1000時間以内で入力してください")
    return value
```

**バリデーションの重要性:**
- データベースレベルでの整合性チェック
- ユーザー入力ミスの防止
- アプリケーションの信頼性向上

### 5. タスクフォームの実装

タスクの作成・編集に使用するフォームを実装します。

```python
# app/forms/task.py
class TaskForm(FlaskForm):
    title = StringField(
        "タイトル",
        validators=[
            DataRequired(message="タイトルは必須です"),
            Length(max=100, message="タイトルは100文字以内で入力してください"),
        ],
    )
    description = TextAreaField(
        "説明",
        validators=[Length(max=1000, message="説明は1000文字以内で入力してください")],
    )
    project_id = SelectField(
        "プロジェクト", 
        coerce=int, 
        validators=[DataRequired(message="プロジェクトを選択してください")]
    )
    assignee_id = SelectField(
        "担当者", 
        coerce=int, 
        validators=[Optional()]
    )
    priority = SelectField(
        "優先度",
        choices=[
            (TaskPriority.LOW.value, TaskPriority.LOW.label),
            (TaskPriority.MEDIUM.value, TaskPriority.MEDIUM.label),
            (TaskPriority.HIGH.value, TaskPriority.HIGH.label),
        ],
        coerce=int,
        default=TaskPriority.MEDIUM.value,
    )
    estimated_hours = FloatField(
        "見積もり時間",
        validators=[Optional(), NumberRange(min=0, max=1000)],
    )
    submit = SubmitField("保存")
```

**フォーム設計のポイント:**
- `coerce=int`でデータ型を明示
- `Optional()`で必須でないフィールドを指定
- `NumberRange`で数値の範囲を制限
- Enumの値をchoicesで使用

### 6. タスクルートの実装

タスクのCRUD操作を処理するルートを実装します。

```python
# app/routes/task.py
@task_bp.route("/")
def index():
    # フィルタリングパラメータの取得
    status_filter = request.args.get("status", "")
    project_filter = request.args.get("project", "", type=int)
    
    # ベースクエリの作成
    query = Task.query
    
    # フィルタリングの適用
    if status_filter and status_filter != "all":
        query = query.filter(Task.status == status_filter)
    
    if project_filter:
        query = query.filter(Task.project_id == project_filter)
    
    # 結果の取得
    tasks = query.order_by(Task.created_at.desc()).all()
    
    # フォームとプロジェクト一覧の準備
    form = TaskForm()
    form.project_id.choices = [
        (p.id, p.title) for p in Project.query.filter_by(status="active").all()
    ]
    form.assignee_id.choices = [
        (u.id, u.display_name) for u in User.query.filter_by(is_active=True).all()
    ]
    
    projects = Project.query.filter_by(status="active").all()
    
    return render_template("task/index.html", 
                         tasks=tasks, 
                         form=form, 
                         projects=projects,
                         status_filter=status_filter,
                         project_filter=project_filter)
```

**高度な機能:**
- **動的フィルタリング**: URLパラメータによるタスク絞り込み
- **動的フォーム**: アクティブなプロジェクトのみ選択肢に表示
- **複数条件検索**: ステータスとプロジェクトの組み合わせ検索

### 7. タスク詳細画面の実装

個別のタスク詳細と編集機能を実装します。

```python
# app/routes/task.py
@task_bp.route("/<int:task_id>")
def detail(task_id: int):
    task = Task.query.get_or_404(task_id)
    
    # タスクに関連するタイムログの取得
    time_logs = TimeLog.query.filter_by(task_id=task.id).order_by(TimeLog.created_at.desc()).all()
    
    # 合計作業時間の計算
    total_time = sum(log.duration for log in time_logs)
    
    return render_template("task/detail.html", 
                         task=task, 
                         time_logs=time_logs, 
                         total_time=total_time)
```

## ポイント解説

### 1. Enumの活用メリット

Enumを使用することで以下のメリットが得られます：

```python
# 悪い例：文字列の直接使用
if task.status == "in_progress":  # タイプミスの可能性
    # 処理

# 良い例：Enumの使用
if task.status == TaskStatus.IN_PROGRESS:  # IDEの支援でタイプミス防止
    # 処理
```

これを料理に例えると、**「レシピ」（Enum）があることで、毎回同じ味（一貫性）を保つことができる**のと同じです。

### 2. リレーション設計の重要性

タスクは複数のエンティティと関連を持ちます：

```
Task ──┬── User (作成者)
       ├── User (担当者)
       ├── Project (所属プロジェクト)
       └── TimeLog (作業時間記録)
```

この設計により、「誰が」「何を」「どのプロジェクトで」「どのくらいの時間で」作業したかを完全に追跡できます。

### 3. フィルタリング機能の実装

URLパラメータを使用したフィルタリングにより、ユーザーは必要な情報を素早く見つけることができます：

```
/tasks?status=todo&project=1  # プロジェクト1の未完了タスク
/tasks?status=in_progress     # 進行中のタスク全て
```

## 今日の成果

完成した機能の動作確認を行います：

1. **タスク一覧の表示**
   - http://127.0.0.1:5000/tasks にアクセス
   - タスクが優先度別に色分けされて表示される
   - ステータスフィルタが機能する

2. **タスクの作成**
   - 新規タスクフォームで入力
   - プロジェクトと担当者の選択
   - 優先度と見積もり時間の設定

3. **タスクの詳細表示**
   - 個別タスクの詳細情報
   - 作業時間の履歴表示
   - 関連プロジェクトの情報

## まとめ

- タスク管理の完全なCRUD機能を実装しました
- Enumを使用した安全なステータス管理を学びました
- 複雑なリレーションの設計と実装を体験しました
- フィルタリング機能によるユーザビリティの向上を実現しました
- バリデーション機能によるデータ整合性の確保を学びました

## 更新履歴

- Day 5: 初版作成
