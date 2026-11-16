# Day 16: Task モデル（作成者と担当者）とタスクのフォーム

昨日はプロジェクトにメンバーを入れる表と、タスクの状態・優先度の一覧（`TaskStatus` と `TaskPriority`）を用意しました。一覧はまだどこからも使っていません。今日はタスクそのものを入れる表を作り、状態と優先度の列に昨日の一覧をつなぎます。

タスクには「作った人」と「任された人（担当者）」の 2 人が関わります。どちらも同じ `user` の表の誰かを指します。今日の中心は同じ 1 つの表を 2 本の列から指し分ける書き方です。後半ではタスクを入力するフォームのクラスも書きます。

## 今日のゴール

Day 16 を終えるとデータベースに `task` の表が増えます。タスクからは作った人・担当者・プロジェクトをたどれます。ユーザーからは「作ったタスク」と「担当のタスク」を別々にたどれます。プロフィール画面の「担当タスク」の欄には本物の件数が出ます。

![taro のプロフィール画面で担当タスクが 1 件と出た](./screenshots/day16/profile-tasks.png)

- [ ] `Task` モデルを書き、作った人と担当者の 2 本の外部キーを持たせる
- [ ] `User` の側に `assigned_tasks` と `created_tasks` を足す
- [ ] `Project` の側に `tasks` と進み具合の `progress` を足す
- [ ] `app/models/__init__.py` に `Task` を足す
- [ ] タスクを入力する `TaskForm` を書く
- [ ] `flask db migrate` と `flask db upgrade` で `task` の表を作り、タスクを保存してたどる
- [ ] プロフィール画面で担当タスクの件数を確かめ、commit にする

## なぜこれをやるのか

このアプリで毎日触るのはタスクです。タスクの一覧・作成・編集の画面は Day 19 から作ります。その前にタスクをどんな列で覚えるかを決めておきます。

決めることは 2 つあります。

1 つ目は「誰が」の覚え方です。Day 14 のプロジェクトは「作った人」の列が 1 本でした。タスクには「作った人」と「担当者」の 2 本が要ります。taro が作ったタスクをはなこに任せることがあるからです。2 本とも `user` の表の `id` を入れます。

```mermaid
erDiagram
    user ||--o{ task : "作る（created_by）"
    user |o--o{ task : "担当する（assignee_id）"
    project ||--o{ task : "持つ（project_id）"
    task {
        int id PK
        string title
        enum status
        int priority
        int assignee_id FK
        int project_id FK
        int created_by FK
    }
```

`user` から `task` へ線が 2 本出ています。上の線の `||` は「作った人はちょうど 1 人」、下の線の `|o` は「担当者は 0 人か 1 人」です。担当者を決めずに作るタスクもあります。だから担当者の側は空を許します。

2 つ目は「状態」の覚え方です。状態の列に `"終わった"` や `"done "`（後ろに空白）のような文字が入ったとします。その行は「完了したタスク」を数えるときに漏れます。そこで状態の列には昨日の `TaskStatus` の 3 つの値しか入らないようにします。

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| 同じ表への複数の外部キー | ふくすうの がいぶキー | 1 つの表に同じ相手の表を指す列を 2 本置く。どの列でたどるかは `relationship` の `foreign_keys=` で 1 本ずつ指定する | 宅配便の伝票。送り主の欄と届け先の欄の両方に住所録の人を書く |
| Enum 列 | イーナム れつ | 決まった値の一覧の中からしか入れられない列。一覧は Python の `Enum` のクラスで書く | 学校の出欠簿。「出席・欠席・遅刻」の 3 つの印しか書かない決まり |

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | Task モデルを書く | 34分 |
| Step 2 | User 側の関係を足す | 11分 |
| Step 3 | Project 側の関係を足す | 12分 |
| Step 4 | models パッケージに Task を足す | 8分 |
| Step 5 | タスクのフォームを書く | 30分 |
| Step 6 | flask db migrate・upgrade で表を足す | 12分 |
| Step 7 | flask run で画面を開いて確かめる | 10分 |
| Step 8 | git add と git commit でこの Day の終わりを残す | 3分 |

**合計時間**: 約 120 分です。

表の分は手を動かす時間です。今日写すコードは空行を数えずに 139 行です。ここまでの Day では Day 13 の次に多い日です。外部キーと Enum の説明を読む時間とエラーを直す時間で 30 分ほどを足してください。全部で約 150 分です。

Step 4 の確認の後か Step 5 の確認の後なら 2 回に分けて進められます。Step 2 から Step 4 は続けて進めます。Step 2 だけで止めた場合は Step 4 を終えるまでログインした画面がエラーになるからです。

### Step 1: Task モデルを書く（34分）

タスクを入れる表の形を `Task` クラスとして書きます。書く場所は昨日 `TaskStatus` と `TaskPriority` を書いた `app/models/task.py` です。状態の列が `TaskStatus` を使うので同じファイルに置きます。

コードは空行を数えずに 64 行あります。6 つのブロックに分けて足します。

```text
redmine-clone/
├── app/
│   ├── models/
│   │   ├── __init__.py
│   │   ├── project.py
│   │   ├── task.py      ← 今日 Task を足す（TaskStatus・TaskPriority は昨日書いた）
│   │   └── user.py
│   └── ...
└── config.py など
```

#### 1 つ目のブロック: 使う名前を読み込む

```python
# filepath: app/models/task.py
# ◆ ファイル全体を置き換え
from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app import Base, db


class TaskStatus(str, Enum):
# ...
```

`# ◆ ファイル全体を置き換え` と最後の `# ...` は印なので打ちません。`# ...` は「`class TaskStatus` の行より下は今のまま」という意味です。今のファイルの 1 行目は `from enum import Enum` です。その下の空行 2 行の次に `class TaskStatus(str, Enum):` が続きます。`from enum import Enum` の上に `from datetime import datetime` を足します。下には `from typing import Optional` から `from app import Base, db` までを足します。空行も上のとおりに入れます。`class TaskStatus` の行の上には空行が 2 行残ります。

| 足した行 | 読み込む名前 | 使うところ |
|---------|-------------|-----------|
| `from datetime import datetime` | `datetime` | 作った時刻・期限の列（Day 8 の `User` と同じ） |
| `from typing import Optional` | `Optional` | 空を許す列の型ヒント（Day 8 の `display_name` と同じ） |
| `from sqlalchemy import Enum as SQLAlchemyEnum` | SQLAlchemy の `Enum` | 状態の列を Enum 列にする |
| `from sqlalchemy.orm import …` | `Mapped` ほか 4 つ | 列と `relationship` を書く |
| `from app import Base, db` | `Base`・`db` | Day 8 の `User` と同じ土台 |

`Enum` という名前の部品が 2 つあることに気をつけてください。`from enum import Enum` の `Enum` は Python に入っている部品です。昨日の `TaskStatus` の親です。`from sqlalchemy import …` の行の `Enum` は SQLAlchemy の部品です。こちらは表の列の型です。同じ名前のまま 2 つ読み込んだ場合は後から読み込んだ方が前の方を上書きします。そこで `as SQLAlchemyEnum` で別の名前を付けて読み込みます。`as` は「この名前で使う」という指定です。

`validates` は後の Day で入力の値を確かめるときに使う名前です。今日は読み込むだけで使いません。VS Code では使っていない名前が薄い色で出ます。そのままで動きます。

#### 2 つ目のブロック: タスクの中身と、2 本の外部キー

```python
# filepath: app/models/task.py
# ◆ TaskPriority の後に追加
class Task(Base):

    __tablename__ = "task"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    title: Mapped[str] = mapped_column(db.String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(db.Text)
    status: Mapped[TaskStatus] = mapped_column(
        SQLAlchemyEnum(TaskStatus), nullable=False, default=TaskStatus.TODO
    )
    priority: Mapped[int] = mapped_column(db.Integer, default=TaskPriority.MEDIUM.value)
    estimated_hours: Mapped[Optional[float]] = mapped_column(db.Float)
    assignee_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="SET NULL")
    )
    project_id: Mapped[int] = mapped_column(
        db.Integer,
        db.ForeignKey("project.id", ondelete="CASCADE"),
        nullable=False,
    )
```

`# ◆ TaskPriority の後に追加` は「`TaskPriority` のクラスの下に足す」という印です。打ちません。`TaskPriority` の最後の `}[self]` の下に空行を 2 行あけ、`class Task(Base):` から足します。`class` の行は行の頭から書きます。その下の行は空白 4 つから書きます。

列の書き方は Day 8 の `User` と同じ `Mapped[…]` の形です。`[ ]` の中に `Optional` が付いた列は空を許します。付いていない列は空を許しません。

| 列 | 意味 |
|----|------|
| `title` | タスクの題。100 文字まで。空にできない |
| `description` | 説明。長さの上限を決めない文字。空でもよい |
| `status` | 状態。`TaskStatus` の 3 つの値のどれか。何も入れずに保存すると `TaskStatus.TODO`（未対応） |
| `priority` | 優先度。数で入れる。何も入れずに保存すると `TaskPriority.MEDIUM.value` の `2`（中） |
| `estimated_hours` | 見積もりの時間（何時間かかりそうか）。小数を入れる `db.Float`。空でもよい |
| `assignee_id` | 担当者の番号。`user` の表の `id` を入れる。空でもよい |
| `project_id` | どのプロジェクトのタスクか。`project` の表の `id` を入れる。空にできない |

`status` の列は今日の 2 つ目の概念の Enum 列です。

```text
status: Mapped[TaskStatus] = mapped_column(SQLAlchemyEnum(TaskStatus), …)
                                           ~~~~~~~~~~~~~~~~~~~~~~~~~~
                                           TaskStatus の一覧にある値しか入れない列
```

`SQLAlchemyEnum(TaskStatus)` は「この列には `TaskStatus` の値しか入れない」という型です。列から読んだ値は文字の `"todo"` ではなく `TaskStatus.TODO` で返ってきます。だから `task.status.label` のように昨日書いた `label` をそのまま呼べます。

`priority` は Enum 列にしていません。`db.Integer` の数の列に `TaskPriority` の値の数（1・2・3）を入れます。数のまま入れておくとデータベースの側で「優先度の高い順」に並べられるからです。画面に「高」と出すときは Step 1 の 5 つ目のブロックで数を `TaskPriority` に戻します。

`assignee_id` と `project_id` は外部キーです。どちらも Day 14 の `created_by` と同じ `db.ForeignKey(…)` の形です。違うのは `ondelete=` の決まりです。

| 列 | 指す相手 | 相手が消えたとき |
|----|---------|----------------|
| `assignee_id` | `user.id` | `SET NULL`：担当者を空にする。タスクは残る |
| `project_id` | `project.id` | `CASCADE`：タスクも一緒に消す |

担当者がアプリをやめても仕事そのものは残ります。そこで担当者の欄を空にし、別の人へ任せ直せる形にします。プロジェクトが無くなると中のタスクを残しておく場所がありません。だから一緒に消します。`CASCADE` は「親が消えると子もつられて消える」という意味の言葉です。

#### 3 つ目のブロック: 作った人と、時刻の列

```python
# filepath: app/models/task.py
# ◆ Task.project_id の後に追加
    created_by: Mapped[int] = mapped_column(
        db.Integer,
        db.ForeignKey("user.id", ondelete="CASCADE"),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    start_at: Mapped[Optional[datetime]] = mapped_column(db.DateTime, nullable=True)
    due_date: Mapped[Optional[datetime]] = mapped_column(db.DateTime, nullable=True)
    time_spent: Mapped[float] = mapped_column(db.Float, default=0)
```

`# ◆ Task.project_id の後に追加` は「`Task` の中の `project_id` の下に足す」という印です。打ちません。`project_id` の閉じ括弧 `)` のすぐ下に空行をあけずに足します。行の頭は空白 4 つです。

ここで `user.id` を指す外部キーが 2 本になりました。2 つ目のブロックの `assignee_id` とここの `created_by` です。

```text
assignee_id → user.id   担当者（空でもよい・その人が消えたら空にする）
created_by  → user.id   作った人（空にできない・その人が消えたらタスクも消す決まり）
```

どのタスクにも作った人が必ずいます。だから `created_by` は空にできません。`ondelete="CASCADE"` は「作った人の行が消えたらタスクも消す」というデータベースの側の決まりです。この決まりは本番の PostgreSQL で働きます。手元の SQLite は初期設定のままでは外部キーの決まりを見ません（Step 3 でもう一度出てきます）。手元でタスクを作った人を消そうとすると SQLAlchemy がタスクの `created_by` を空に書き換えようとします。その結果 `NOT NULL constraint failed: task.created_by` のエラーで止まり、人もタスクも消えません。

| 列 | 意味 |
|----|------|
| `created_at`・`updated_at` | 保存した時刻と書き換えた時刻を自動で入れる。Day 8 の `User` と同じ |
| `start_at` | 作業を始める日時。空でもよい |
| `due_date` | 期限。空でもよい。Step 1 の 6 つ目のブロックで「期限切れか」を決めるのに使う |
| `time_spent` | かかった時間の合計。後の Day の作業時間の記録で足していく。最初は `0` |

#### 4 つ目のブロック: 2 本の外部キーを 1 本ずつたどる道

```python
# filepath: app/models/task.py
# ◆ Task を置き換え
# ...
    time_spent: Mapped[float] = mapped_column(db.Float, default=0)

    # Relationships
    assignee = relationship(
        "User", foreign_keys=[assignee_id], back_populates="assigned_tasks"
    )
    creator = relationship(
        "User", foreign_keys=[created_by], back_populates="created_tasks"
    )
    project = relationship("Project", back_populates="tasks")

    def __repr__(self) -> str:
        return f"<Task {self.id} {self.title}>"
```

`# ◆ Task を置き換え` と `# ...` は「`Task` のクラスの `time_spent` より上の行を今のまま残す」という印です。打ちません。`time_spent` の行は 3 つ目のブロックの最後の行と同じです。その下に空行を 1 行あけ、`# Relationships` から `__repr__` の `return` までを足します。

ここが今日の中心です。`assignee` と `creator` はどちらも `"User"` へたどる道です。

```mermaid
flowchart LR
    T["Task"] -->|"assignee<br>assignee_id の番号で探す"| U1["User（担当者）"]
    T -->|"creator<br>created_by の番号で探す"| U2["User（作った人）"]
    T -->|"project<br>project_id の番号で探す"| P["Project"]
```

`Task` から `User` へは外部キーが 2 本あります。`relationship("User")` とだけ書いた場合は SQLAlchemy にはどちらの列でたどればよいか分かりません。`foreign_keys=[assignee_id]` は「`assignee` は `assignee_id` の列でたどる」という指定です。`creator` には `created_by` を指定します。

`foreign_keys=` を書き忘れた場合はモデルを使った時点で次のエラーで止まります。

```text
sqlalchemy.exc.AmbiguousForeignKeysError: Could not determine join condition between parent/child tables on relationship Task.assignee - there are multiple foreign key paths linking the tables.  Specify the 'foreign_keys' argument, providing a list of those columns which should be counted as containing a foreign key reference to the parent table.
```

`multiple foreign key paths` は「たどる道が何本もある」、`Specify the 'foreign_keys' argument` は「`foreign_keys` を書いてください」という意味です。

Day 14 の `Project.creator` にも `foreign_keys=[created_by]` を書きました。あのときは `user` を指す列が 1 本だけでした。だから無くても同じでした。今日の `Task` では無いと動きません。

`project` には `foreign_keys=` がありません。`project` の表を指す列は `project_id` の 1 本だけです。SQLAlchemy が自分で見つけられます。

`back_populates=` は Day 14 と同じく反対向きの道の名前です。`assigned_tasks` と `created_tasks` は Step 2 で `User` に、`tasks` は Step 3 で `Project` に書きます。

`__repr__` は `flask shell` でタスクを表示したときの形を決めます。`<Task 1 原稿を集める>` のように番号と題を出します。

#### 5 つ目のブロック: 画面に出す日本語と色

```python
# filepath: app/models/task.py
# ◆ Task.__repr__ の後に追加
    @property
    def status_label(self) -> str:
        return TaskStatus(self.status).label

    @property
    def status_badge_color(self) -> str:
        return TaskStatus(self.status).badge_color

    @property
    def priority_label(self) -> str:
        return TaskPriority(self.priority).label

    @property
    def priority_badge_color(self) -> str:
        return TaskPriority(self.priority).badge_color
```

`# ◆ Task.__repr__ の後に追加` は印なので打ちません。`__repr__` の `return` の行の下に空行を 1 行あけ、4 つのメソッドを足します。メソッドの間も空行を 1 行ずつあけます。

`@property`（メソッドを `()` を付けずに属性のように読ませる印）は昨日の `label` にも付けた印です。`task.status_label` と書けば `"未対応"` のような日本語が返ります。

```mermaid
flowchart LR
    S["task.status<br>TaskStatus.TODO"] -->|"TaskStatus(…).label"| L["'未対応'"]
    R["task.priority<br>2"] -->|"TaskPriority(2)"| M["TaskPriority.MEDIUM"]
    M -->|".label"| N["'中'"]
```

`priority` の列には数の `2` が入っています。`TaskPriority(2)` は「値が `2` の `TaskPriority`」を引く書き方です。`TaskPriority.MEDIUM` が返ります。その `.label` が `"中"` です。

`status` の列から読んだ値はもう `TaskStatus` です。それでも `TaskStatus(…)` で包んでいる理由は保存する前の値に備えるためです。`task.status = "done"` のように文字を入れた直後でも `TaskStatus("done")` が `TaskStatus.DONE` に直してから `label` を引きます。

この 4 つを `Task` に置いておけば後の Day のテンプレートは `{{ task.status_label }}` と書くだけで日本語を出せます。テンプレートの中で `TaskStatus` を読み込む必要がありません。

#### 6 つ目のブロック: 期限切れかどうか

```python
# filepath: app/models/task.py
# ◆ Task.priority_badge_color の後に追加
    @property
    def is_overdue(self) -> bool:
        if self.due_date is None:
            return False
        return datetime.utcnow() > self.due_date and self.status != TaskStatus.DONE
```

`priority_badge_color` の `return` の行の下に空行を 1 行あけて足します。

期限切れとは「期限を過ぎていてまだ完了していない」ことです。最後の行はその 2 つを `and` でつないでいます。`datetime.utcnow()` は Day 8 で見た関数です。今の時刻を世界標準時（UTC）で返します。期限が空のタスクは過ぎようがありません。だから `False` を返します。完了したタスクは期限を過ぎていても `False` です。

#### 確認方法

`flask shell` で `Task` の列と外部キーを見ます。`Task` はまだ `app/models/__init__.py` に無いので `import` の行を打ってから使います。

```text
poetry run flask shell
```

```text
>>> from app.models.task import Task
>>> Task.__table__.columns.keys()
['id', 'title', 'description', 'status', 'priority', 'estimated_hours', 'assignee_id', 'project_id', 'created_by', 'created_at', 'updated_at', 'start_at', 'due_date', 'time_spent']
>>> Task.__table__.c.assignee_id.foreign_keys
{ForeignKey('user.id')}
>>> Task.__table__.c.created_by.foreign_keys
{ForeignKey('user.id')}
>>> Task.__table__.c.status.type
Enum('TODO', 'IN_PROGRESS', 'DONE', name='taskstatus')
>>> Task(title="原稿を集める")
```

最後の行を打つと長い `Traceback` の後に次の行が出ます。

```text
sqlalchemy.exc.InvalidRequestError: Mapper 'Mapper[User(user)]' has no property 'assigned_tasks'.  If this property was indicated from other mappers or configure events, ensure registry.configure() has been called.
```

列が 14 個並びました。`assignee_id` と `created_by` の 2 本はどちらも `user.id` を指しています。ここまで出ていれば書けています。`status` の型は `Enum` です。中に `TaskStatus` の 3 つの名前が並びました。

最後のエラーはこの時点では正しい結果です。`back_populates="assigned_tasks"` は「`User` に `assigned_tasks` があるはず」と言っています。その `assigned_tasks` をまだ書いていないからです。Step 2 で書けばこのエラーは別のエラーに変わります。`exit()` で閉じます。

#### 確認ポイント

- `columns.keys()` に `assignee_id`・`project_id`・`created_by` を含む 14 個の名前が出る
- `assignee_id` と `created_by` の `foreign_keys` がどちらも `ForeignKey('user.id')` になる
- `Task(title="原稿を集める")` が `has no property 'assigned_tasks'` で止まる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `NameError: name 'SQLAlchemyEnum' is not defined` | 1 つ目のブロックの `from sqlalchemy import Enum as SQLAlchemyEnum` の行が無い。または行はあるが `as SQLAlchemyEnum` を付けずに `from sqlalchemy import Enum` と書いた | 1 つ目のブロックと見比べ、`as SQLAlchemyEnum` まで書く |
| `TypeError: object of type 'type' has no len()` | 2 か所を変えた。`from sqlalchemy import Enum` を `as SQLAlchemyEnum` なしで書き、`status` の列も `SQLAlchemyEnum(TaskStatus)` を `Enum(TaskStatus)` と書いた。Python の `Enum` が上書きされ、`TaskStatus` の親が SQLAlchemy の `Enum` になる | `as SQLAlchemyEnum` を付けて読み込み直し、`status` の列を `SQLAlchemyEnum(TaskStatus)` に戻す |
| `columns.keys()` に `created_by` が無い | 3 つ目のブロックを足していない、または保存していない | 3 つ目のブロックを足して Ctrl+S（macOS は Command+S）を押し、`flask shell` を開き直す |
| `IndentationError: unexpected indent` | `class Task` の行の頭に空白がある | `class` の行は行の頭から書く |

### Step 2: User 側の関係を足す（11分）

Step 1 の `assignee` と `creator` は「タスク → 人」の道でした。反対の「人 → タスク」の道を `User` に 2 本足します。担当のタスクと作ったタスクです。プロフィール画面の「担当タスク」の件数はこのうち担当の方を数えます。

```python
# filepath: app/models/user.py
# ◆ User.updated_at を置き換え
# ...
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # リレーションシップ
    assigned_tasks = relationship(
        "Task", foreign_keys="Task.assignee_id", lazy=True, back_populates="assignee"
    )
    created_tasks = relationship(
        "Task", foreign_keys="Task.created_by", lazy=True, back_populates="creator"
    )
```

`# ◆ User.updated_at を置き換え` と `# ...` は「`updated_at` の続きの 2 行より上は今のまま」という印です。打ちません。`updated_at` の閉じ括弧 `)` の下に空行を 1 行あけ、`# リレーションシップ` から 7 行を足します。その下には Day 14 の `created_projects` が続きます。

```mermaid
flowchart LR
    U["User"] -->|"assigned_tasks<br>assignee_id が自分の番号のタスク"| A["担当のタスクのリスト"]
    U -->|"created_tasks<br>created_by が自分の番号のタスク"| C["作ったタスクのリスト"]
```

`User` の側から見ても `task` の表には自分を指す列が 2 本あります。だから `foreign_keys=` でどちらの列を見るかを 1 本ずつ書きます。

| 道 | `foreign_keys` | 対になる道 |
|----|----------------|-----------|
| `assigned_tasks` | `"Task.assignee_id"` | `Task.assignee` |
| `created_tasks` | `"Task.created_by"` | `Task.creator` |

`"Task.assignee_id"` を文字で書く理由は Day 14 の `"Project.created_by"` と同じです。`user.py` は `task.py` を読み込んでいません。名前をそのまま書くと `NameError` になります。

taro が作ってはなこが担当するタスクを考えます。このタスクは taro の `created_tasks` とはなこの `assigned_tasks` の両方に入ります。2 本の列がそれぞれ別の人を指しているので 1 つのタスクが 2 人のリストに出ます。

#### 確認方法

`flask shell` を開き直し、Step 1 の最後と同じ 2 行を打ちます。

```text
poetry run flask shell
```

```text
>>> from app.models.task import Task
>>> Task(title="原稿を集める")
```

長い `Traceback` の最後の行が Step 1 とは違うものになります。

```text
sqlalchemy.exc.InvalidRequestError: Mapper 'Mapper[Project(project)]' has no property 'tasks'.  If this property was indicated from other mappers or configure events, ensure registry.configure() has been called.
```

`User` の名前が消え、今度は `Project` に `tasks` が無いと言っています。`assigned_tasks` と `created_tasks` は見つかりました。だから SQLAlchemy は次の `back_populates="tasks"` を確かめに進みました。残る 1 本は Step 3 で書きます。`exit()` で閉じます。

#### 確認ポイント

- `Task(title="原稿を集める")` のエラーが `Mapper[Project(project)]' has no property 'tasks'` に変わる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| 今も `Mapper[User(user)]' has no property 'assigned_tasks'` が出る | `assigned_tasks` の綴りが違う、または保存していない | 綴りを Step 1 の `back_populates="assigned_tasks"` と見比べ、保存して `flask shell` を開き直す |
| `AmbiguousForeignKeysError: … on relationship User.assigned_tasks` で始まる文 | `foreign_keys="Task.assignee_id"` を書き忘れた | 上のブロックと見比べて足す |
| `IndentationError: unexpected indent` | `assigned_tasks` の行の先頭の空白が 4 つではない | `updated_at` の行と同じ空白 4 つにそろえる |

### Step 3: Project 側の関係を足す（12分）

最後の 1 本の「プロジェクト → タスク」の道を `Project` に足します。あわせてプロジェクトのタスクのうち何割が完了したかを返す `progress` も書きます。後の Day の検索の画面でプロジェクトごとの進み具合を「50% 完了」のように出すときに使います。

#### 1 つ目のブロック: タスクへの道

```python
# filepath: app/models/project.py
# ◆ Project.members の後に追加
    # プロジェクトのタスク（一対多）。task.project_id は空にできないので、プロジェクトと一緒に消す
    tasks = db.relationship(
        "Task", back_populates="project", lazy=True, cascade="all, delete-orphan"
    )
```

`# ◆ Project.members の後に追加` は印で、打ちません。昨日書いた `members` の閉じ括弧 `)` の下に空行を 1 行あけ、コメントから閉じ括弧 `)` までの 4 行を足します。その下に空行を 1 行あけて、`def __repr__` が続きます。

`Project` の表を指す列は `task` の表に 1 本だけです。だから `foreign_keys=` は要りません。1 つのプロジェクトに何件ものタスクが入るので `p.tasks` はタスクのリストです。

最後の `cascade="all, delete-orphan"` はプロジェクトを消すときに中のタスクも一緒に消す設定です（cascade は Step 1 の `CASCADE` と同じ「親が消えると子もつられて消える」という意味の言葉）。この設定が無い場合を考えます。SQLAlchemy はプロジェクトを消す前に残ったタスクの `project_id` を空に書き換えようとします。Step 1 で `project_id` は `nullable=False`（空にできない列）にしました。だから `NOT NULL constraint failed: task.project_id` のエラーで止まります。タスクが 1 件でもあるプロジェクトは消せなくなります。

Step 1 の `ondelete="CASCADE"` も「一緒に消す」決まりでした。あちらはデータベースの側の決まりです。手元の SQLite は初期設定のままでは外部キーの決まりを見ません。`cascade=` は SQLAlchemy の側の決まりです。どのデータベースでも一緒に消えます。`delete-orphan` の orphan は「親のいない子」です。`p.tasks` のリストから外したタスクも親のいないタスクとして消します。

| プロジェクトを消したとき | 中のタスク |
|----|----|
| `cascade=` が無い | `project_id` を空にしようとしてエラー。プロジェクトも消えない |
| `cascade="all, delete-orphan"` | タスクも一緒に消える |

`cascade="all, delete-orphan"` は、プロジェクトを消すときにタスクをどう扱うかを SQLAlchemy に教える指定です。Step 1 の `project_id` にも `ondelete="CASCADE"` を書きました。あちらはデータベースの表に付く決まりです。アプリからプロジェクトを消すときは、先に SQLAlchemy が動きます。SQLAlchemy は何も指定が無いと、プロジェクトを消す前に、そのタスクの `project_id` を空にしようとします。ところが `project_id` は `nullable=False` で、空にできません。

| `tasks` の書き方 | `db.session.delete(p)` の後に `commit()` すると |
|------------------|---------------------------------------------|
| `cascade=` なし | `sqlalchemy.exc.IntegrityError: (sqlite3.IntegrityError) NOT NULL constraint failed: task.project_id` で止まる |
| `cascade="all, delete-orphan"` | プロジェクトと一緒に、そのタスクも消える |

上の表の結果は、Day 16 を終えた時点のファイル一式で表を作り、プロジェクトとタスクを 1 件ずつ保存してから消して確かめたものです。プロジェクトを消す画面は後の Day で作ります。この 1 行が無いと、タスクの入ったプロジェクトはその画面からも消せません。データベースが `project_id` を空にするのを断るからです。

`all` は、プロジェクトに対する保存や削除の操作を、そのタスクにも続けて行うという意味です。`delete-orphan` の orphan は「親のいないもの」です。`p.tasks` のリストから外したタスクは親のプロジェクトを失うので、それも消します。どちらも、プロジェクトの無いタスクを表に残さないための指定です。

#### 2 つ目のブロック: 進み具合

```python
# filepath: app/models/project.py
# ◆ Project.__repr__ の後に追加
    @property
    def progress(self):
        total_tasks = len(self.tasks)
        if total_tasks == 0:
            return 0
        done_tasks = len([task for task in self.tasks if task.status == "done"])
        return int((done_tasks / total_tasks) * 100)
```

`__repr__` の `return` の行の下に空行を 1 行あけて足します。下には空行を 1 行はさんで昨日の `add_member` が続きます。

```mermaid
flowchart TB
    A["total_tasks = タスクの件数"] --> B{"0 件か"}
    B -->|はい| C["0 を返す"]
    B -->|いいえ| D["done_tasks = 完了の件数"]
    D --> E["完了 ÷ 全部 × 100 を整数にして返す"]
```

| 行 | 意味 |
|----|------|
| `len(self.tasks)` | タスクの件数。`len` はリストの長さを返す |
| `if total_tasks == 0:` | タスクが 1 件も無いときは `0` を返して終わる。0 で割るとエラーになるため |
| `[task for task in self.tasks if …]` | Day 7 で読んだ内包表記。状態が完了のタスクだけを集めたリストを作る |
| `int(…)` | 小数を切り捨てて整数にする。3 件中 1 件なら 33.3… が `33` になる |

`task.status == "done"` は `TaskStatus.DONE` と文字の `"done"` を比べています。昨日 `TaskStatus` の親に `str` を書きました。だからこの 2 つは等しいとみなされます。

#### 確認方法

`flask shell` を開き直し、プロジェクトとタスクを作ってたどります。表はまだ無いので保存（`commit`）はしません。

```text
poetry run flask shell
```

```text
>>> from app.models.task import Task
>>> taro = db.session.execute(db.select(User).filter_by(name="taro")).scalar_one()
>>> hanako = db.session.execute(db.select(User).filter_by(email="hanako@example.com")).scalar_one()
>>> p = Project(name="社内報の作成", creator=taro)
>>> t = Task(title="原稿を集める", project=p, creator=taro, assignee=hanako)
>>> t.creator
User('taro', 'taro@example.com')
>>> t.assignee
User('はなこ', 'hanako@example.com')
>>> p.tasks
[<Task None 原稿を集める>]
>>> print(t.status)
None
>>> p.progress
0
```

`Task(…)` が今度はエラーを出さずに作れました。`creator` と `assignee` は同じ `User` の表の別々の人を返しています。2 本の外部キーをそれぞれの道で 1 本ずつたどれています。

はなこは名前が `はなこ` なので `email` で探しています。Day 13 のプロフィール編集で名前を `hanako` から `はなこ` に変えたからです。

`<Task None 原稿を集める>` の `None` は番号です。番号は保存した時点でデータベースが付けます。だからまだありません。状態の `None` も同じ理由です。`default=TaskStatus.TODO` は保存するときに入ります。完了のタスクが 0 件なので `p.progress` は `0` です。`exit()` で閉じます。

#### 確認ポイント

- `t.creator` が taro、`t.assignee` がはなこを返す
- `p.tasks` が `[<Task None 原稿を集める>]` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `sqlalchemy.exc.NoResultFound: No row was found when one was required` | taro か `hanako@example.com` の人がいない | Day 13 の登録画面でその人を作ってから試す |
| `sqlalchemy.exc.OperationalError: (sqlite3.OperationalError) no such table: task` | `hanako.assigned_tasks` のように人の側からタスクを読んだ。表はまだ無い | 正しい動きです。Step 6 で表を作ってから試す |
| `Mapper[Project(project)]' has no property 'tasks'` が消えない | `tasks` の綴りが違う、または保存していない | Step 1 の `back_populates="tasks"` と見比べ、保存して開き直す |

### Step 4: models パッケージに Task を足す（8分）

Step 3 までの確認では最初に `from app.models.task import Task` を打っていました。この行を打たずに `flask shell` を開き直してユーザーを探すと止まります。

```text
>>> db.session.execute(db.select(User).filter_by(name="taro")).scalar_one()
```

長い `Traceback` の最後に次の行が出ます。

```text
sqlalchemy.exc.InvalidRequestError: When initializing mapper Mapper[Project(project)], expression 'Task' failed to locate a name ('Task'). If this is a class name, consider adding this relationship() to the <class 'app.models.project.Project'> class after both dependent classes have been defined.
```

Step 3 で文字で書いた `"Task"` を SQLAlchemy が見つけられませんでした。どこも `task.py` を読み込んでいないからです。Day 14 の Step 4 と同じ形のエラーです。直し方も同じです。`create_app` が必ず読み込む `app/models/__init__.py` に 1 行足します。

```python
# filepath: app/models/__init__.py
# ◆ import に追加
from app.models.project import Project
from app.models.task import Task, TaskPriority, TaskStatus
from app.models.user import User
```

`# ◆ import に追加` は印で、打ちません。`project` の行と `user` の行の間に、`from app.models.task import …` の 1 行を足します。名前の順（`project`・`task`・`user`）に並べるのは、isort（import の並びをそろえる道具）の並べ方に合わせているからです。この教材のコードは、その並べ方にそろえてあります。順番が違っても、プログラムの動きは変わりません。

```mermaid
flowchart LR
    A["create_app"] -->|from app import models| B["app/models/__init__.py"]
    B --> C["project.py"]
    B --> D["task.py<br>（Task・TaskPriority・TaskStatus）"]
    B --> E["user.py"]
    D --> F["SQLAlchemy が Task の名前を見つけられる"]
    D --> G["flask db migrate が task の表に気づく"]
```

`TaskPriority` と `TaskStatus` も一緒に並べています。こう並べておけば `from app.models import Task, TaskStatus` の形でも読み込めます。この行が要るのは `Task` だけです。残りの 2 つは無くても動きます。

#### 確認方法

`flask shell` を開き直し、`import` の行を打たずに試します。

```text
poetry run flask shell
```

```text
>>> Task
<class 'app.models.task.Task'>
>>> db.session.execute(db.select(User).filter_by(name="taro")).scalar_one()
User('taro', 'taro@example.com')
```

`Task` を `import` せずに使え、taro も見つかりました。`flask shell` は読み込み済みのモデルのクラスを最初から用意します。ただし `TaskStatus` と `TaskPriority` はモデルではないので用意されません。`flask shell` で使うときは `from app.models.task import TaskStatus` を打ちます。`exit()` で閉じます。

#### 確認ポイント

- `import` を打たずに `Task` と打つと `<class 'app.models.task.Task'>` が出る
- taro を探すと `User('taro', 'taro@example.com')` が返る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `NameError: name 'Task' is not defined` | 足した行を保存していない、または `flask shell` を開き直していない | Ctrl+S で保存し、`exit()` の後に `poetry run flask shell` を打ち直す |
| `ImportError: cannot import name 'TaskStatu' from 'app.models.task'` | 名前を打ち間違えた | `Task, TaskPriority, TaskStatus` と見比べる |

### Step 5: タスクのフォームを書く（30分）

タスクを作る画面と編集する画面で使う入力のフォームクラスを書きます。画面は Day 19 から作ります。欄の種類と確かめる決まりを先にクラスとして決めておきます。

VS Code の左の一覧で `app/forms` を右クリックし、`New File...` を選んで `task.py` と打ちます。

```text
redmine-clone/
├── app/
│   ├── forms/
│   │   ├── project.py   ← 昨日書いた
│   │   ├── task.py      ← 今作る
│   │   └── user.py      ← Day 11 で書いた
│   └── models/
│       └── task.py      ← Step 1 の Task（同じ名前のファイルだが別の場所）
└── ...
```

`app/forms/task.py` と `app/models/task.py` は名前が同じです。置き場所が違います。今作るのは `forms` の方です。

#### 1 つ目のブロック: 使う部品を読み込む

```python
# filepath: app/forms/task.py
from datetime import date

from wtforms import (
    DateField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import (
    DataRequired,
    Length,
    Optional,
    ValidationError,
)
from wtforms.widgets import TextArea

from app.forms.validators import AppForm
from app.models.task import TaskPriority, TaskStatus
```

`( )` で囲めば読み込む名前を 1 行に 1 つずつ並べられます。

| 名前 | 役目 |
|------|------|
| `date` | 今日の日付を取る。期限が過去でないかを確かめる |
| `DateField` | 日付を入れる欄 |
| `SelectField` | 決まった選択肢から選ぶ欄（Day 11 で名前を見た） |
| `TextAreaField`・`TextArea` | 何行も書ける欄と、その欄を HTML の `<textarea>` で出す部品 |
| `Optional` | 「空なら残りの確かめを飛ばす」という確かめ |
| `AppForm` | フォームクラスの親。`app/forms/validators.py` にある（Day 11 と同じ） |
| `TaskPriority`・`TaskStatus` | 選択肢の値に使う |

`wtforms.validators` の `Optional` はモデルの `typing` の `Optional` とは別のものです。名前は同じでも読み込む場所が違います。このファイルで使うのは WTForms の方です。

#### 2 つ目のブロック: 題・説明・プロジェクト・担当者

```python
# filepath: app/forms/task.py
# ◆ ファイル全体を置き換え
# ...
from app.models.task import TaskPriority, TaskStatus


class TaskForm(AppForm):

    title = StringField(
        "タイトル",
        validators=[
            DataRequired(message="タイトルは必須です。"),
            Length(max=100, message="100文字以内で入力してください。"),
        ],
    )
    description = TextAreaField("説明", widget=TextArea())
    project_id = SelectField("プロジェクト", coerce=int, validators=[DataRequired()])
    assignee_id = SelectField("担当者", coerce=int, validators=[Optional()])
```

`# ◆ ファイル全体を置き換え` と `# ...` は「`from app.models.task import …` の行より上は今のまま」という印です。打ちません。`from app.models.task import …` は 1 つ目のブロックの最後の行です。その下に空行を 2 行あけ、`class TaskForm` から足します。

`description` の `widget=TextArea()` は「この欄を `<textarea>` で出す」という指定です。`TextAreaField` はもともと `<textarea>` で出る欄です。この指定を書かなくても画面も動きも変わりません。何で出るかがコードを読んで分かるように書いてあります。

`title` の `Length(max=100)` は Step 1 の `db.String(100)` に合わせた上限です。100 文字を超えた題はフォームが断ります。入力した人はデータベースへ送る前の画面で直せます。

`project_id` と `assignee_id` の選択肢（`choices`）はここには書いていません。選べるプロジェクトと人はデータベースの中身で毎回変わるからです。画面を出すビュー関数が表から読んだ一覧を `form.project_id.choices = […]` で入れます。後の Day のビュー関数は先頭に `(0, "担当者を選択")` のような「まだ選んでいない」の組を置きます。この画面で担当者を選ばずに送ると `0` が届きます。

| 欄 | `coerce=int` | 確かめ |
|----|-------------|--------|
| `project_id` | 届いた `"1"` を数の `1` に直す | `DataRequired()`：`0` や空のまま送ったら断る |
| `assignee_id` | 届いた `"2"` を数の `2` に直す | `DataRequired()` が無いので `0` も通る。`Optional()` は値が空（`""`）のときに残りの確かめを飛ばす |

担当者を決めないタスクもあります。だから `assignee_id` には `DataRequired()` を付けていません。「担当者を選択」のままの `0` は `choices` にある値なのでそのまま通ります。`Optional()` が働くのは値そのものが空のときです。空の値は数に直せません。`Optional()` が無いと `Invalid Choice: could not coerce.` で断られます。`Optional()` はそこで確かめを止めて通します。

#### 3 つ目のブロック: 状態

```python
# filepath: app/forms/task.py
# ◆ TaskForm.assignee_id の後に追加
    status_id = SelectField(
        "ステータス",
        coerce=str,
        default=TaskStatus.TODO.value,
        choices=[
            (TaskStatus.TODO.value, "未対応"),
            (TaskStatus.IN_PROGRESS.value, "進行中"),
            (TaskStatus.DONE.value, "完了"),
        ],
        validators=[DataRequired(message="ステータスは必須です")],
    )
```

`assignee_id` の行のすぐ下に空行をあけずに足します。

欄の名前は `status_id` です。これは上の `project_id`・`assignee_id` と違って外部キーではありません。名前の最後に `_id` が付いているだけです。届く値は表の番号ではなく `"todo"` のような文字です。Step 1 の `status` の列（Enum 列）に入れます。

`choices` は `(送られてくる値, 画面に出す文字)` の組のリストです。送られてくる値は `TaskStatus.TODO.value` の `"todo"` のような文字です。だから `coerce=str` を指定し、文字のまま受け取ります。`default=` は画面を開いた直後から選ばれている値です。

選択肢を `TaskStatus` から作っているので一覧に無い値は入りません。画面を書き換えて `"review"` を送られても `SelectField` が「選択肢に無い」と断ります。Enum 列へ入れる前のフォームの段階で止められます。

#### 4 つ目のブロック: 優先度

```python
# filepath: app/forms/task.py
# ◆ TaskForm.status_id の後に追加
    priority = SelectField(
        "優先度",
        coerce=int,
        choices=[
            (TaskPriority.LOW.value, "低"),
            (TaskPriority.MEDIUM.value, "中"),
            (TaskPriority.HIGH.value, "高"),
        ],
        validators=[DataRequired(message="優先度は必須です")],
        default=TaskPriority.MEDIUM.value,
    )
```

`status_id` の閉じ括弧 `)` のすぐ下に空行をあけずに足します。

形は 3 つ目のブロックと同じです。違うのは `coerce=int` です。`priority` の列は数です。だから届いた `"3"` を数の `3` に直して受け取ります。

| 欄 | 選択肢の値 | `coerce` | 入れる列 |
|----|-----------|----------|---------|
| `status_id` | `"todo"` などの文字 | `str` | `status`（Enum 列） |
| `priority` | `1`・`2`・`3` の数 | `int` | `priority`（数の列） |

#### 5 つ目のブロック: 期限・保存のボタン・期限の確かめ

```python
# filepath: app/forms/task.py
# ◆ TaskForm.priority の後に追加
    # テンプレの <input type="date"> が送る形（2026-11-01）
    due_date = DateField("期限", format="%Y-%m-%d", validators=[Optional()])
    submit = SubmitField("保存")

    def validate_due_date(self, due_date: DateField) -> None:
        if due_date.data and due_date.data < date.today():
            raise ValidationError("期限は現在日付より後に設定してください")
```

`priority` の閉じ括弧 `)` のすぐ下に空行をあけずに足します。`submit` の下に空行を 1 行あけて `def validate_due_date` を書きます。

`format="%Y-%m-%d"` は「`2026-11-01` の形の文字を日付として読む」という指定です。ブラウザの日付の入力欄はこの形で送ってきます。コメントの括弧の中はその形の例です。

`validate_due_date` は Day 11 の `validate_email` と同じく `validate()` が自動で呼ぶメソッドです。期限が入っていてそれが今日より前のときは `ValidationError` で断ります。比べ方は `<`（より前）なので今日の日付は断りません。メッセージには「現在日付より後」と書いてあります。それでも今日を期限にしたタスクは作れます。期限が空のときは `due_date.data` が `None` です。`if` の中は飛ばして通ります。

#### 確認方法

`flask shell` で送信をまね、フォームが値をどう受け取って何を断るかを見ます。Day 11 と同じく `meta={"csrf": False}` で合言葉の確かめを外します。プロジェクトと担当者の選択肢はビュー関数の代わりに自分で入れます。

```text
poetry run flask shell
```

```text
>>> from app.forms.task import TaskForm
>>> ok = {"title": "原稿を集める", "project_id": "1", "assignee_id": "0", "status_id": "todo", "priority": "2", "due_date": "2099-12-31"}
>>> with app.test_request_context(method="POST", data=ok):
...     form = TaskForm(meta={"csrf": False})
...     form.project_id.choices = [(0, "プロジェクトを選択"), (1, "社内報の作成")]
...     form.assignee_id.choices = [(0, "担当者を選択"), (1, "taro"), (2, "はなこ")]
...     print(form.validate(), form.errors)
...     print(form.project_id.data, form.assignee_id.data, form.status_id.data, form.priority.data, form.due_date.data)
...
True {}
1 0 todo 2 2099-12-31
```

`with` の行の次の 5 行は空白 4 つを打ってから書きます。最後の `print` の行の後で Enter を 2 回押すと結果が出ます。

`validate()` は `True` です。`form.errors` は空の `{}` です。`project_id` と `priority` は数の `1` と `2`、`status_id` は文字の `todo` で受け取れました。`coerce` のとおりです。`assignee_id` の `0` は「担当者を選択」のままを表す値です。後の Day のビュー関数は `0` を「担当者なし」として扱います。

続けて断られる値を送ります。

```text
>>> ng = {"title": "", "project_id": "0", "assignee_id": "0", "status_id": "review", "priority": "2", "due_date": "2020-01-01"}
>>> with app.test_request_context(method="POST", data=ng):
...     form = TaskForm(meta={"csrf": False})
...     form.project_id.choices = [(0, "プロジェクトを選択"), (1, "社内報の作成")]
...     form.assignee_id.choices = [(0, "担当者を選択"), (1, "taro"), (2, "はなこ")]
...     print(form.validate())
...     for name, msgs in form.errors.items():
...         print(name, msgs)
...
False
title ['タイトルは必須です。']
project_id ['This field is required.']
status_id ['Not a valid choice.']
due_date ['期限は現在日付より後に設定してください']
```

`for` の行の次の `print` は空白 8 つを打ってから書きます。

| 欄 | 断った決まり |
|----|------------|
| `title` | `DataRequired`：空の題 |
| `project_id` | `DataRequired`：`0` は「選んでいない」とみなされる。メッセージを書いていないので英語の決まり文句が出る |
| `status_id` | `SelectField`：`"review"` は選択肢に無い |
| `due_date` | `validate_due_date`：2020 年は今日より前 |

`assignee_id` の `0` は今度も断られていません。`assignee_id` には `DataRequired` が無いので `0` も通ります。`exit()` で閉じます。

```mermaid
flowchart LR
    R["送られた値"] --> V["form.validate()"]
    V --> F["各欄の validators と choices"]
    V --> D["validate_due_date"]
    F --> E["form.errors に欄ごとの文"]
    D --> E
```

#### 確認ポイント

- 正しい値で `validate()` が `True` になり、`project_id` と `priority` が数で受け取れる
- 断られる値で、`title`・`project_id`・`status_id`・`due_date` の 4 つにエラーの文が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `TypeError: Choices cannot be None.` | `form.project_id.choices = …` の行を打たずに `validate()` を呼んだ | `with` の中で 2 つの `choices` を入れてから呼ぶ |
| `form.errors` が `{'csrf_token': ['The CSRF token is missing.']}` | `meta={"csrf": False}` を付け忘れた | `TaskForm(meta={"csrf": False})` で作り直す |
| 正しい値でも `{'status_id': ['ステータスは必須です']}` が出る | `coerce=str` を `coerce=int` と書いた。`"todo"` を数に直せず、値が空になる | 3 つ目のブロックと見比べる |
| `ImportError: cannot import name 'TaskForm' from 'app.forms.task'` | `app/models/task.py` の方にフォームを書いた | `app/forms/task.py` に移す |

### Step 6: flask db migrate・upgrade で表を足す（12分）

Step 1 から 4 で書いた `Task` をデータベースの表にします。Day 9 からの 2 つの命令です。

```mermaid
flowchart LR
    A["Task クラス<br>（Step 1〜4）"] -->|flask db migrate| B["migrations/versions/<br>の新しい記録"]
    B -->|flask db upgrade| C["instance/site.db<br>に task の表"]
```

#### flask db migrate で差を記録する

```text
poetry run flask db migrate -m "create task table"
```

```text
INFO  [alembic.runtime.migration] Context impl SQLiteImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
INFO  [alembic.autogenerate.compare.tables] Detected added table 'task'
Generating /Users/taro/projects/redmine-clone/migrations/versions/feb8216450b6_create_task_table.py ...  done
```

`INFO  [alembic.runtime.plugins] setting up …` の行も 6 行ほど出ます。大事なのは最後の 2 行です。`Detected added table 'task'` は「`task` の表が無いので足す」という意味です。Step 5 のフォームは表ではないので記録に入りません。ファイルの名前の頭の番号はあなたの画面では違う文字になります。

#### 記録ファイルを読む

`migrations/versions` にできた新しいファイルを VS Code で開きます。読むだけなので打ちません。`upgrade` の部分は次のとおりです。

```text
def upgrade():
    op.create_table('task',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('title', sa.String(length=100), nullable=False),
    sa.Column('description', sa.Text(), nullable=True),
    sa.Column('status', sa.Enum('TODO', 'IN_PROGRESS', 'DONE', name='taskstatus'), nullable=False),
    sa.Column('priority', sa.Integer(), nullable=False),
    sa.Column('estimated_hours', sa.Float(), nullable=True),
    sa.Column('assignee_id', sa.Integer(), nullable=True),
    sa.Column('project_id', sa.Integer(), nullable=False),
    sa.Column('created_by', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), nullable=False),
    sa.Column('start_at', sa.DateTime(), nullable=True),
    sa.Column('due_date', sa.DateTime(), nullable=True),
    sa.Column('time_spent', sa.Float(), nullable=False),
    sa.ForeignKeyConstraint(['assignee_id'], ['user.id'], ondelete='SET NULL'),
    sa.ForeignKeyConstraint(['created_by'], ['user.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['project_id'], ['project.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
```

ファイルでは `def upgrade():` の次に `# ### commands auto generated …` のコメントの行があります。上では省きました。

3 か所を見ます。

| 行 | 読み方 |
|----|--------|
| `sa.Enum('TODO', 'IN_PROGRESS', 'DONE', name='taskstatus')` | Step 1 の Enum 列。入れてよい値が 3 つに決まっている |
| `priority` の `nullable=False` | `nullable=` は書いていない。`Mapped[int]` に `Optional` が無いので空を許さない |
| `ForeignKeyConstraint` の 3 行 | 外部キーの決まり。`user.id` を指す行が 2 本ある |

Enum 列に並んだのは `'todo'` ではなく `'TODO'` です。SQLAlchemy の Enum 列は `TaskStatus.TODO` の値（`"todo"`）ではなく名前（`TODO`）を表に書きます。読み出すときに名前から `TaskStatus.TODO` に戻します。だから Python の側では気にしなくて構いません。

`relationship` の `assignee`・`creator`・`project` はどこにもありません。Day 14 で見たとおり `relationship` は Python が使うたどる道です。表の列にはなりません。

#### flask db upgrade で表を作る

```text
poetry run flask db upgrade
```

```text
INFO  [alembic.runtime.migration] Context impl SQLiteImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade 2131eae4fbf9 -> feb8216450b6, create task table
```

`2131eae4fbf9 -> feb8216450b6` は「昨日の記録の次に今日の記録を当てた」という意味です。どちらの番号もあなたの画面では違います。

![flask db migrate と upgrade の結果](./screenshots/day16/flask-db.png)

#### タスクを保存して 2 本の道をたどる

表ができたので Step 3 で途中まで試したことを保存まで進めます。タスクを 2 件作ります。1 件目は taro が作ってはなこに任せるもの、2 件目は taro が作って自分で受け持つものです。2 件目の期限は 2020 年にして期限切れの判定も見ます。

この `flask shell` の行は 1 回だけ打ちます。`db.session.commit()` の後にもう 1 回打つと「社内報の作成」とタスクがもう 1 組できます。その場合の片付け方は Step 7 のよくあるエラーの表にあります。

```text
poetry run flask shell
```

```text
>>> from datetime import datetime
>>> from app.models.task import TaskStatus
>>> taro = db.session.execute(db.select(User).filter_by(name="taro")).scalar_one()
>>> hanako = db.session.execute(db.select(User).filter_by(email="hanako@example.com")).scalar_one()
>>> p = Project(name="社内報の作成", creator=taro)
>>> t1 = Task(title="原稿を集める", project=p, creator=taro, assignee=hanako)
>>> t2 = Task(title="表紙を決める", project=p, creator=taro, assignee=taro, due_date=datetime(2020, 1, 1))
>>> db.session.add_all([t1, t2])
>>> db.session.commit()
>>> taro.created_tasks
[<Task 1 原稿を集める>, <Task 2 表紙を決める>]
>>> taro.assigned_tasks
[<Task 2 表紙を決める>]
>>> hanako.assigned_tasks
[<Task 1 原稿を集める>]
```

`db.session.add_all([…])` はリストに入れたものをまとめて `add` するメソッドです。プロジェクトの `p` は `add` していません。タスクの `project` が `p` を指しているので一緒に保存されます。

今日の中心の結果がここです。taro の `created_tasks` には 2 件、`assigned_tasks` には 1 件が入りました。「原稿を集める」は taro の作ったタスクで、はなこの担当のタスクです。同じ 1 件が 2 本の外部キーを通って 2 人のリストに分かれて出ています。番号の `1` と `2` はあなたの画面では違うことがあります。

続けて状態と優先度と期限を見ます。

```text
>>> t1.status
<TaskStatus.TODO: 'todo'>
>>> t1.status_label, t1.status_badge_color
('未対応', 'secondary')
>>> t1.priority, t1.priority_label, t1.priority_badge_color
(2, '中', 'warning')
>>> t2.is_overdue
True
>>> t2.status = TaskStatus.DONE
>>> db.session.commit()
>>> t2.is_overdue
False
>>> p.progress
50
>>> db.session.execute(db.text("SELECT title, status, priority FROM task")).all()
[('原稿を集める', 'TODO', 2), ('表紙を決める', 'DONE', 2)]
```

状態を入れずに作った `t1` には保存のときに `default=` の `TaskStatus.TODO` が入りました。優先度も既定の `2` です。`priority_label` が `'中'` を返しています。

期限が 2020 年の `t2` は `is_overdue` が `True` です。完了にすると `False` に変わりました。2 件中 1 件が完了したので `p.progress` は `50` です。

最後の行の `db.text("…")` は SQL（データベースへの命令の言葉）の文をそのまま送る書き方です。表に入っている値をそのまま見るために使いました。`status` の列には `'TODO'` と `'DONE'` の名前が入っています。記録ファイルで見た Enum 列の決まりどおりです。

データはこのまま残し、Step 7 のプロフィール画面で使います。`exit()` で閉じます。

![flask shell でタスクを保存してたどった結果](./screenshots/day16/flask-shell-task.png)

#### 確認ポイント

- `flask db migrate` に `Detected added table 'task'` が出る
- `taro.created_tasks` が 2 件、`taro.assigned_tasks` と `hanako.assigned_tasks` がそれぞれ 1 件を返す
- `t2.is_overdue` が完了の前は `True`、後は `False` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `INFO  [alembic.env] No changes in schema detected.` | Step 4 の 1 行が無い、または保存していない | Step 4 をやり直してから `flask db migrate` を打ち直す |
| `ERROR [flask_migrate] Error: Target database is not up to date.` | `flask db upgrade` の前に `flask db migrate` をもう 1 回打った | `poetry run flask db upgrade` を打つ |
| `sqlalchemy.exc.IntegrityError: (sqlite3.IntegrityError) NOT NULL constraint failed: task.created_by` | `Task(…)` に `creator=taro` を書き忘れた | `db.session.rollback()` を打ってから `t1 = …` の行から打ち直す |
| `NameError: name 'TaskStatus' is not defined` | 2 行目の `from app.models.task import TaskStatus` を打っていない | その行を打ってから続ける |

### Step 7: flask run で画面を開いて確かめる（10分）

Day 13 から「0 件」と出ていたプロフィール画面の「担当タスク」に本物の件数が出ることを確かめます。

Day 13 で書いた `profile.html` には `{{ user.assigned_tasks|length }}` の行がありました。あのときの `User` には `assigned_tasks` がありませんでした。Jinja は無い名前を空として `0` を出していました。今日 Step 2 で `assigned_tasks` を足したので同じ行が担当のタスクのリストを数えるようになります。テンプレートは 1 文字も変えていません。

```text
poetry run flask run --debug
```

Chrome か Edge で `http://127.0.0.1:5000/` を開き、ナビの右端を見ます。Day 15 の最後に、はなこ（`hanako@example.com`）でログインしました。ブラウザを開いたままなら、右端に `はなこ` と「ログアウト」が出ます。この状態で `/login` を開いても、Day 12 の `login` がトップページへ送り返すので、taro に切り替わりません。

1. 右端に `はなこ` と「ログアウト」が出ていたら「ログアウト」を押す（ログイン画面に移り「ログアウトしました。」が出る）。「ログイン」と「登録」が出ていたら「ログイン」を押す
2. ログイン画面で `taro@example.com` と `himitsu123` を入れて送る
3. トップページに移ったら、ナビの右端の `taro` を押す

見出し「プロフィール」の画面が開き、「担当タスク」の欄に `1 件` と出ます。Step 6 で taro が受け持った「表紙を決める」の 1 件です。taro が作った「原稿を集める」は担当がはなこなので数えません。今日のゴールの画像の画面です。

ターミナルには、1 でログアウトした人なら `GET /logout` の `302` の行が先に出て、その後に次の記録が出ます。

```text
127.0.0.1 - - [31/Oct/2026 16:14:42] "GET /login HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 16:14:43] "POST /login HTTP/1.1" 302 -
127.0.0.1 - - [31/Oct/2026 16:14:43] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 16:14:43] "GET /profile HTTP/1.1" 200 -
```

![ログインしてプロフィールを開いたときのターミナルの記録](./screenshots/day16/flask-run.png)

`GET /profile` が `200` を返しています。Flask-Login はログインのたびに `User` を表から読みます。Step 2 から 4 の `relationship` のどれかが合っていなければここでエラーの画面になります。時刻はあなたの画面と違います。確かめたら Ctrl+C で止めます。

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant F as Flask（profile）
    participant D as データベース
    B->>F: GET /profile
    F->>D: assignee_id が taro の番号のタスクを探す
    D-->>F: 1 件（表紙を決める）
    F-->>B: 担当タスク 1 件 の画面
```

#### 試したデータを片付ける

Step 6 のプロジェクトとタスクは試すために作ったものです。Day 19 からは画面でタスクを作ります。ここで消しておきます。

```text
poetry run flask shell
```

```text
>>> p = db.session.execute(db.select(Project).filter_by(name="社内報の作成")).scalar_one()
>>> p.tasks
[<Task 1 原稿を集める>, <Task 2 表紙を決める>]
>>> db.session.delete(p)
>>> db.session.commit()
>>> db.session.execute(db.select(Task)).scalars().all()
[]
>>> db.session.execute(db.select(Project)).scalars().all()
[]
```

消すように頼んだのはプロジェクトだけです。それでもタスクの表まで `[]` になりました。Step 3 で `tasks` に書いた `cascade="all, delete-orphan"` が、プロジェクトの 2 件のタスクも一緒に消したからです。後の Day で作るプロジェクトの削除の画面も同じ動きで、タスクの入ったプロジェクトを消すと、そのタスクもまとめて消えます。最後の 2 行の `[]` で、表が空に戻ったことを確かめました。`exit()` で閉じます。

#### 確認ポイント

- taro でログインしてプロフィールを開くと見出しが「プロフィール」の画面が出て、「担当タスク」が `1 件` になる
- 片付けの後はタスクとプロジェクトの一覧がどちらも `[]` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `/login` を開いても、ログイン画面にならずトップページに移る | はなこでログインしたまま。`login` はログイン中の人をトップページへ送る | ナビの右端の「ログアウト」を押し、移ったログイン画面で taro としてログインする |
| ログインした後の画面が `InvalidRequestError: When initializing mapper …` になる | Step 4 の 1 行が無い | Step 4 をやり直し、`flask run` を起動し直す |
| 「担当タスク」が `0 件` のまま | Step 6 の `t2` に `assignee=taro` を書かなかった、またはまだ保存していない | Step 6 の `flask shell` をやり直す |
| 片付けの `commit()` で `sqlalchemy.exc.IntegrityError: (sqlite3.IntegrityError) NOT NULL constraint failed: task.project_id` が出る | Step 3 の `tasks` に `cascade="all, delete-orphan"` が無い | `db.session.rollback()` を打って `exit()` で閉じる。Step 3 の 1 つ目のブロックと見比べて足し、保存してから `flask shell` を開き直して `p = …` の行から打ち直す |
| `sqlalchemy.exc.MultipleResultsFound: Multiple rows were found when exactly one was required` | Step 6 のタスクを作る行を `commit` の後にもう 1 回打った。「社内報の作成」が 2 つある（プロフィールの「担当タスク」も `2 件` になる） | `p = …` の行の代わりに `for p in db.session.execute(db.select(Project).filter_by(name="社内報の作成")).scalars().all(): db.session.delete(p)` を 1 行で打つ。Enter を 2 回押し、`db.session.commit()` を打つ |
| 片付けの 1 行目が `sqlalchemy.exc.NoResultFound` で止まる | Step 6 のプロジェクトがもう無い（前に片付けを済ませた） | 最後の 2 行を打ち、どちらも `[]` なら片付けは済んでいる |
| `Address already in use` | 別のターミナルで `flask run` が動いたままになっている | そのターミナルで Ctrl+C を押して止める |

### Step 8: git add と git commit でこの Day の終わりを残す（3分）

今日の変更を記録します。先に `git status` で変わったファイルを見ます。

```text
git status
```

```text
On branch main
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   app/models/__init__.py
	modified:   app/models/project.py
	modified:   app/models/task.py
	modified:   app/models/user.py

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/forms/task.py
	migrations/versions/feb8216450b6_create_task_table.py

no changes added to commit (use "git add" and/or "git commit -a")
```

Step 1 から 5 の 5 つのファイルと Step 6 の記録のファイルが出ました。記録は Git に入れます。公開した先のデータベースにも同じ記録を当てて手元と同じ `task` の表を作るためです。

```mermaid
flowchart LR
    A["models の 4 つ・forms/task.py<br>今日の記録"] -->|git add .| B["次の記録に入れるもの"]
    B -->|git commit| C["今日の記録"]
```

```text
git add .
git commit -m "Taskモデルとタスクのフォームを足す"
git log --oneline -1
```

```text
[main 2888ad6] Taskモデルとタスクのフォームを足す
 6 files changed, 208 insertions(+)
 create mode 100644 app/forms/task.py
 create mode 100644 migrations/versions/feb8216450b6_create_task_table.py
2888ad6 Taskモデルとタスクのフォームを足す
```

`208 insertions(+)` の 208 行には空行と、コマンドが作った記録のファイルの 47 行も入っています。記録のファイルの行数は Alembic の版で少し変わることがあります。そのときはこの数も変わります。先頭の 7 文字と記録の番号はあなたの画面では違う文字になります。

![git status から git log までの結果](./screenshots/day16/git-commit.png)

#### 確認ポイント

- `git log --oneline -1` に `Taskモデルとタスクのフォームを足す` が出る
- `git status` を打ち直すと `nothing to commit, working tree clean` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `git log --oneline -1` に昨日のメッセージが出る | `git commit` の前に `git add .` を打たなかった | `git add .` を打ってから `git commit` を打ち直す |
| `git status` に `migrations/versions` のファイルが出ない | Step 6 の `flask db migrate` を打っていない | Step 6 をやり直す |

## 今日手に入れたもの

データベースに `task` の表ができました。タスクは作った人と担当者を別々の列で覚え、`creator` と `assignee` で 1 人ずつたどれます。人の側からは作ったタスクと担当のタスクを `created_tasks` と `assigned_tasks` で分けて取り出せます。

状態の列は `TaskStatus` の 3 つの値しか受け付けません。画面に出す日本語と色は `status_label` や `priority_badge_color` で引けます。

タスクのフォームもそろいました。フォームは題が空のとき・選択肢に無い状態・過去の期限を表へ入れる前に断ります。明日からの画面はこのモデルとフォームを呼ぶ形で作ります。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| 同じ表への複数の外部キー | 1 つの表に同じ相手の表を指す列を 2 本以上置くこと。`Task` の `assignee_id` と `created_by` |
| `foreign_keys=` | `relationship` に「どの外部キーの列でたどるか」を教える引数。同じ相手を指す列が 2 本あるときに書き忘れると `AmbiguousForeignKeysError` になる |
| Enum 列 | 決まった一覧の値しか入れられない列。`SQLAlchemyEnum(TaskStatus)` で作る。表には値の名前（`TODO`）が入る |
| `as` | 読み込む名前に別の名前を付ける書き方。`from sqlalchemy import Enum as SQLAlchemyEnum` |
| `ondelete="CASCADE"` | 指している相手の行が消えたら自分の行も一緒に消す決まり。データベースの側の決まり。本番の PostgreSQL では働く。手元の SQLite は初期設定では見ない |
| `cascade="all, delete-orphan"` | 親を消したら子も一緒に消す SQLAlchemy の側の決まり。`Project.tasks` に書き、プロジェクトを消すとタスクも消える |
| `TaskPriority(2)` | 値から Enum を引く書き方。`TaskPriority.MEDIUM` が返る |
| `db.session.add_all` | リストに入れたものをまとめて `add` するメソッド |
| SQL | データベースへの命令の言葉。`db.text("…")` でそのまま送れる |

## 理解チェック

今日書いたコードと出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. `Task.assignee` の `foreign_keys=[assignee_id]` を消すとなぜエラーになりますか。**

A. `task` の表には `user.id` を指す列が `assignee_id` と `created_by` の 2 本あるからです。`relationship("User")` だけでは SQLAlchemy はどちらの列で `User` を探せばよいか決められません。そこで `AmbiguousForeignKeysError` で止まります。

**Q2. taro が作り、はなこが担当するタスクがあります。このタスクは taro とはなこのどのリストに入りますか。**

A. taro の `created_tasks` とはなこの `assigned_tasks` です。`created_by` の列は taro を指します。`assignee_id` の列ははなこを指します。2 本の道はそれぞれ自分の列で人を探します。

**Q3. `status` の列に `TaskStatus.DONE` を入れて保存しました。表の中には何という文字が入っていますか。**

A. `'DONE'` です。SQLAlchemy の Enum 列は Enum の値（`'done'`）ではなく名前を表に書きます。Step 6 の `db.text("SELECT …")` の結果で確かめました。

## 次回予告

明日はプロジェクトの一覧と、1 つのプロジェクトを開く詳細の画面を作ります。詳細の画面にはそのプロジェクトのタスクを状態ごとに数えた件数も出します。完了と進行中は今日の `TaskStatus` で見分けます。

---

## 次に読むもの

- 前の日: [Day 15](./day15_プロジェクトのメンバー・状態と優先度のEnum・フォーム.md)
- 次の日: [Day 17](./day17_プロジェクトの一覧と詳細テンプレートフィルター.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 16: Task モデル（作成者と担当者）とタスクのフォーム |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
