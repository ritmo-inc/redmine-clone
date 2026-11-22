# Day 23: Comment モデルとコメントのフォーム

Day 22 までで、タスクを作り、一覧で探し、プロジェクトのメンバーで見られる人を分けられるようになりました。ただ、タスクについて「ここまで進んだ」「この点を相談したい」と書き残す場所がまだありません。説明の欄を書き換えると、前に書いた内容が消えてしまいます。

今日はタスクにコメントを何件でも付けられるように、データベースの側を用意します。コメントの表と、コメントを受け取るフォームを作ります。画面にコメント欄を出すのは明日の Day 24 です。

## 今日のゴール

Day 23 を終えると、データベースに `comments` の表ができます。`flask shell` でタスクにコメントを 1 件付け、`task.comments` でそのタスクのコメントを、`user.comments` でその人のコメントを取り出せます。

- [ ] `app/models/comment.py` に Comment のモデルを書く
- [ ] Task と User の側に、コメントを取り出す `comments` を足す
- [ ] `app/models/__init__.py` に Comment の import を足す
- [ ] `app/forms/comment.py` にコメントの投稿と編集のフォームを書く
- [ ] `flask db migrate` と `flask db upgrade` で `comments` の表を足す
- [ ] `flask shell` でコメントを 1 件作り、タスクの詳細画面がそのまま開くことを確かめて commit する

## なぜこれをやるのか

1 件のタスクには、コメントが 0 件のことも 10 件のこともあります。タスクの表に「コメント 1」「コメント 2」と列を並べても、何列用意すれば足りるか決められません。そこでコメントは別の表に 1 行ずつ入れ、各行に「どのタスクへのコメントか」「誰が書いたか」の番号を持たせます。

```mermaid
erDiagram
    USER ||--o{ COMMENTS : "書く"
    TASK ||--o{ COMMENTS : "付く"
    COMMENTS {
        int id
        text content
        int task_id
        int user_id
        datetime created_at
        datetime updated_at
    }
```

`||--o{` は「左の 1 行に、右の行が 0 行以上つながる」という印です。タスク 1 件にコメントが何件でも付き、ユーザー 1 人がコメントを何件でも書けます。

この形はプロジェクトとタスクの関係（Day 16 でつないだ外部キーと一対多）と同じです。外部キー（別の表の行の番号を入れておく列）で、どの行とつながるかを表します。違うのは、コメントの表が外部キーを 2 本持つところです。片方はタスクの表、もう片方はユーザーの表を指します。

### 新しく学ぶ概念

今日は新しい概念を足しません。前の Day で使った道具を、コメントという新しい物に当てはめます。

| 使う道具 | 前に使った Day | 今日の使いどころ |
|---------|---------------|-----------------|
| 外部キーと `relationship`・`back_populates` | Day 14 | コメントからタスクと投稿者をたどる |
| フォームクラス（`AppForm`・validators） | Day 11 | コメントの入力の決まりを書く |
| `flask db migrate`・`upgrade` | Day 9 | `comments` の表をデータベースに足す |

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | Comment モデルを書く | 24分 |
| Step 2 | Task 側の関係を足す | 10分 |
| Step 3 | User 側の関係を足す | 9分 |
| Step 4 | models パッケージに Comment を足す | 8分 |
| Step 5 | コメントのフォームを書く | 20分 |
| Step 6 | flask db migrate・upgrade で表を足す | 12分 |
| Step 7 | flask run で画面を開いて確かめる | 10分 |
| Step 8 | git add と git commit でこの Day の終わりを残す | 3分 |

**合計時間**: 約 96 分です。

表の分は手を動かす時間です。エラーを直す時間として 10 分ほどを足してください。全部で約 106 分です。2 回に分けるなら、Step 4 の確認が終わったところで区切ると、続きを始めやすくなります。

### Step 1: Comment モデルを書く（24分）

コメントの表の形を、`Comment` というクラスに書きます。Day 8 の User と同じく、クラスの属性 1 つが表の列 1 つになります。

`app/models` の中に `comment.py` を新しく作ります。

```text
app/
└── models/
    ├── __init__.py
    ├── comment.py   ← 今日作る
    ├── project.py
    ├── task.py
    └── user.py
```

53 行あるので、5 つのコードに分けて書き足します。

#### 表の名前と、コメントの中身の列

```python
# filepath: app/models/comment.py
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, Text
from sqlalchemy.orm import mapped_column, relationship

from app import Base


class Comment(Base):

    # テーブル名
    __tablename__ = "comments"

    # === 基本情報 ===
    id = mapped_column(Integer, primary_key=True)
    content = mapped_column(Text, nullable=False, comment="コメント内容")
```

`__tablename__ = "comments"` で、データベースの中の表の名前を `comments` にします。

| 列 | 型 | 意味 |
|----|----|------|
| `id` | `Integer`（整数） | コメントの番号。`primary_key=True` で行ごとに重ならない番号が自動で入る |
| `content` | `Text`（長さの上限を決めない文字） | コメントの本文。`nullable=False` で空のまま保存できない |

タスクのタイトルは `String(100)` で 100 文字までと決めました（Day 16）。コメントは何行も書くことがあるので、長さを決めない `Text` にします。`comment="コメント内容"` は、データベースの列に付けておくメモです。アプリの動きは変わりません。

User や Task のモデルは `db.Integer` と書いていました。今日の `Integer` は、`db.Integer` と同じ物を `sqlalchemy` から直接 import したものです。`Mapped[int]` のような型の目印も付けていませんが、表の形は同じに決まります。

#### どのタスクに、誰が書いたか

`Comment` を置き換えて、外部キーの列を 2 本足します。`content = …` の行の下に入ります。

```python
# filepath: app/models/comment.py
# ◆ Comment を置き換え
# ...
    content = mapped_column(Text, nullable=False, comment="コメント内容")

    # === 関連情報 ===
    task_id = mapped_column(
        Integer, ForeignKey("task.id"), nullable=False, comment="タスクID"
    )
    user_id = mapped_column(
        Integer, ForeignKey("user.id"), nullable=False, comment="投稿者ID"
    )
```

`# ◆ Comment を置き換え` は「`class Comment` の中身を、このコードで置き換える」という印です。先頭の `# ...` は「ここまでの行はそのまま残す」という意味です。印の行と `# ...` の行は打ちません。

`ForeignKey("task.id")` は「この列には `task` の表の `id` のどれかが入る」という決まりです（Day 14 の外部キー）。存在しないタスクの番号を入れようとすると、データベースが断ります。

| 列 | 指す先 | 意味 |
|----|-------|------|
| `task_id` | `task` の表の `id` | どのタスクへのコメントか |
| `user_id` | `user` の表の `id` | 誰が書いたか |

どちらも `nullable=False` です。行き先の無いコメントや、書いた人の分からないコメントは保存させません。

#### 書いた日時と直した日時

もう一度 `Comment` を置き換えます。`user_id` の 3 行の下に入ります。

```python
# filepath: app/models/comment.py
# ◆ Comment を置き換え
# ...
        Integer, ForeignKey("user.id"), nullable=False, comment="投稿者ID"
    )

    # === 日時情報 ===
    created_at = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False, comment="作成日時"
    )
    updated_at = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
        comment="更新日時",
    )
```

`default=datetime.utcnow` は「保存するときに値が無ければ、今の日時を入れる」という指定です。`datetime.utcnow` の後ろに `()` を付けません。`()` を付けると、ファイルを読み込んだ瞬間の日時が 1 つだけ決まり、どのコメントにも同じ日時が入ります。`()` を付けずに関数そのものを渡すと、保存のたびに呼ばれて、その時の日時が入ります。

`onupdate=datetime.utcnow` は「行を書き換えて保存するたびに、今の日時を入れ直す」という指定です。コメントを直すと `updated_at` だけが新しくなります。

Task のモデルと同じ `datetime.utcnow`（世界標準時の今の時刻）です。日時の基準を Task とそろえるため、`datetime.now`（パソコンの時計の時刻）ではなく `utcnow` を使います。

#### タスクと投稿者をたどる

もう一度 `Comment` を置き換えます。`updated_at` の 7 行の下に入ります。

```python
# filepath: app/models/comment.py
# ◆ Comment を置き換え
# ...
        comment="更新日時",
    )

    # === リレーション ===
    task = relationship("Task", back_populates="comments")
    user = relationship("User", back_populates="comments")

    def __repr__(self):
        return f"<Comment {self.id}: {self.content[:30]}...>"
```

`task_id` は番号でしかありません。`relationship("Task")` を書くと、`comment.task` でタスクそのものを取り出せます。Day 16 でプロジェクトとタスクをつないだときと同じ書き方です。SQLAlchemy は `task_id` の外部キーを見て、`task` の表から番号の合う行を探します。

`back_populates="comments"` は「Task の側にある `comments` と対になる」という指定です。Task の側の `comments` は Step 2 で書きます。対になっていると、片方に入れた関係がもう片方にも映ります。

```mermaid
flowchart LR
    C["comment"] -->|comment.task| T["task"]
    T -->|task.comments| C
    C -->|comment.user| U["user"]
    U -->|user.comments| C
```

`__repr__` は `flask shell` でコメントを表示したときの見え方を決めるメソッドです。`self.content[:30]` は本文の先頭から 30 文字です。長いコメントでも 1 行に収まります。

#### 直せる人と消せる人を決める

`Comment` の `__repr__` の下に、2 つのメソッドを足します。

```python
# filepath: app/models/comment.py
# ◆ Comment.__repr__ の後に追加
    def can_edit(self, user):
        # 投稿者本人または管理者のみ編集可能
        return self.user_id == user.id or user.is_admin

    def can_delete(self, user):
        # 投稿者本人、タスク作成者、または管理者のみ削除可能
        return (
            self.user_id == user.id or self.task.created_by == user.id or user.is_admin
        )
```

`# ◆ Comment.__repr__ の後に追加` は「`Comment` の中の `__repr__` の下に、このコードを足す」という印です。

どちらも、渡した `user` がそのコメントを直してよいか・消してよいかを `True` か `False` で返します。明日のビュー関数は、この答えを見てボタンを出すかどうかと、送られてきた操作を受けるかどうかを決めます。

| 人 | `can_edit` | `can_delete` |
|----|-----------|-------------|
| コメントを書いた本人 | `True` | `True` |
| タスクを作った人 | `False` | `True` |
| 管理者（`is_admin` が `True`） | `True` | `True` |
| それ以外の人 | `False` | `False` |

タスクを作った人は、人のコメントを書き換えられません。書き換えると、書いた人が言っていないことを言ったことになるからです。消すことはできます。自分のタスクに付いた関係の無い書き込みを片付けられるようにするためです。

`self.task.created_by` は、上で書いた `relationship` でタスクをたどり、その作成者の番号を読んでいます。

#### 確認方法

`poetry run flask shell` を打ち、`>>>` の後ろを 1 行ずつ打ちます。

```text
>>> from app.models.comment import Comment
>>> Comment.__tablename__
'comments'
>>> list(Comment.__table__.columns.keys())
['id', 'content', 'task_id', 'user_id', 'created_at', 'updated_at']
>>> from app.models.task import Task
>>> task = db.session.get(Task, 1)
```

最後の行で、長いエラーが出ます。最後の行は次のとおりです。

```text
sqlalchemy.exc.InvalidRequestError: Mapper 'Mapper[Task(task)]' has no property 'comments'.  If this property was indicated from other mappers or configure events, ensure registry.configure() has been called.
```

このエラーは、今の時点で正しい結果です。`back_populates="comments"` で「Task の側の `comments` と対になる」と書いたのに、Task にはまだ `comments` がありません。SQLAlchemy はモデルを初めて使うときに対の相手を探し、見つからないと止まります。Step 2 で Task の側を書くと、このエラーは User の側の話に変わります。`exit()` で閉じます。

#### 確認ポイント

- `Comment.__table__.columns.keys()` に 6 つの列の名前が並ぶ
- タスクを取り出そうとすると `has no property 'comments'` のエラーが出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `NameError: name 'Text' is not defined. Did you mean: 'next'?` | 3 行目の `from sqlalchemy import …` に `Text` が無い | 最初のコードの 3 行目のとおり、`DateTime, ForeignKey, Integer, Text` の 4 つを並べる |
| `ModuleNotFoundError: No module named 'app.models.comment'` | `comment.py` を `app/models` の外に作った。または名前が `comments.py` | VS Code の一覧で `app/models/comment.py` の場所と名前を見直す |
| `IndentationError: unexpected indent` | 置き換えのコードで、`# ...` の行まで打った | `# ◆` の行と `# ...` の行は打たず、その間と後ろの行だけを打つ |

### Step 2: Task 側の関係を足す（10分）

Task のモデルに、そのタスクのコメントを取り出す `comments` を足します。Step 1 の `back_populates="comments"` の対になる側です。

`app/models/task.py` の `project = relationship(…)` の行の下に足します。

```python
# filepath: app/models/task.py
# ◆ Task.project の後に追加
    # comments.task_id は空にできないので、タスクを消すときはコメントも一緒に消す
    comments = relationship(
        "Comment", back_populates="task", lazy="dynamic", cascade="all, delete-orphan"
    )
```

`relationship(…)` の中身が長いので、かっこの中で改行して 3 行に分けています。1 行で書いても動きは同じです。

`back_populates="task"` は、Comment の側の `task` と対になるという指定です。2 つの `back_populates` は、お互いの名前を指し合います。

| どこに書いたか | 書いた名前 | `back_populates` が指す名前 |
|---------------|-----------|---------------------------|
| Comment | `task` | Task の `comments` |
| Task | `comments` | Comment の `task` |

`lazy="dynamic"` は「`task.comments` を読んだ時点ではコメントを取り出さず、取り出すための問い合わせ（クエリ）を返す」という指定です。`.all()` を付けると全件のリスト、`.count()` を付けると件数が返ります。コメントが 100 件付いたタスクでも、件数だけ欲しいときに 100 件を読み込まずに済みます。

#### タスクを消すとき、コメントも一緒に消す

`cascade="all, delete-orphan"` は、タスクに対してした操作をコメントにも及ぼす指定です。cascade（カスケード）は「次々に流れ落ちる」という意味の英語です。この指定が要るのは、Day 20 で作ったタスクの削除のためです。

コメントが 2 件付いたタスクを消す場面で考えます。Step 1 で、Comment の `task_id` は `nullable=False`（空にできない）にしました。

| `cascade` | `db.session.delete(task)` の後に SQLAlchemy がすること | 結果 |
|-----------|------------------------------------------------|------|
| 書かない | 2 件のコメントの `task_id` を空にしようとする | `NOT NULL constraint failed: comments.task_id` のエラーで止まる。画面には「タスクの削除に失敗しました。」が出て、タスクも残る |
| `"all, delete-orphan"` | 2 件のコメントも消してから、タスクを消す | タスクとコメントがそろって消える |

```text
sqlalchemy.exc.IntegrityError: (sqlite3.IntegrityError) NOT NULL constraint failed: comments.task_id
```


```mermaid
flowchart LR
    A["db.session.delete(task)"] --> B["task.comments の<br>コメントを全部消す"]
    B --> C["task を消す"]
    C --> D["commit"]
```

指定の中身は 2 つの語でできています。

| 語 | 意味 |
|----|------|
| `all` | タスクを消す・セッションに入れるなどの操作を、そのタスクのコメントにもそのまま行う |
| `delete-orphan` | タスクから外されたコメント（orphan は「みなしご」）も消す。どのタスクにも付いていないコメントを残さない |

コメントはタスクの中でしか意味を持ちません。タスクが無くなった後にコメントだけ残っても、どこにも表示されません。だからタスクと一緒に消します。

#### 確認方法

`poetry run flask shell` を開き直して打ちます。

```text
>>> from app.models.comment import Comment
>>> from app.models.task import Task
>>> task = db.session.get(Task, 1)
```

まだエラーが出ます。最後の行が次のように変わります。

```text
sqlalchemy.exc.InvalidRequestError: Mapper 'Mapper[User(user)]' has no property 'comments'.  If this property was indicated from other mappers or configure events, ensure registry.configure() has been called.
```

`Task(task)` が `User(user)` に変わりました。Task の側の対はそろい、残るのは Comment の `user = relationship("User", back_populates="comments")` の相手です。`exit()` で閉じます。

#### 確認ポイント

- エラーの `Mapper[…]` の中が `Task(task)` から `User(user)` に変わる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `sqlalchemy.exc.InvalidRequestError: Mapper 'Mapper[Comment(comments)]' has no property 'taks'.` で始まる文 | `back_populates="task"` の綴りが違う。最後の `'taks'` が打った名前 | `back_populates="task"` に直す |
| `Mapper 'Mapper[Task(task)]' has no property 'comments'` のまま変わらない | `comments = …` を `class Task` の外に書いた。または保存していない | 字下げを `project = …` と同じ空白 4 つにして保存し、`flask shell` を開き直す |
| `sqlalchemy.exc.ArgumentError: Invalid cascade option(s): 'delete-orphans'` | `cascade="…"` の中の綴りが違う。最後の `'delete-orphans'` が打った語 | `cascade="all, delete-orphan"` に直す |

### Step 3: User 側の関係を足す（9分）

User のモデルにも `comments` を足します。その人が書いたコメントを取り出す入口です。

`app/models/user.py` の `created_projects = relationship(…)` の 6 行の下に足します。

```python
# filepath: app/models/user.py
# ◆ User.created_projects の後に追加
    # コメント関連のリレーションシップ
    comments = relationship("Comment", back_populates="user", lazy="dynamic")
```

Step 2 の行と比べると、`back_populates` が `"task"` から `"user"` に変わっています。Comment の `user` と対になります。

`cascade` は付けません。このアプリにはユーザーを消す画面が無く、User の側で一緒に消すものを決める場面が来ないからです。

これで Comment から出ている 2 本の `relationship` に、両方とも相手がそろいました。

```mermaid
flowchart LR
    subgraph Comment
        A["task"]
        B["user"]
    end
    A <-->|back_populates| T["Task.comments"]
    B <-->|back_populates| U["User.comments"]
```

#### 確認方法

`poetry run flask shell` を開き直して打ちます。

```text
>>> from app.models.comment import Comment
>>> from app.models.task import Task
>>> task = db.session.get(Task, 1)
>>> task
<Task 1 11月号の原稿を書く>
>>> task.comments
<sqlalchemy.orm.dynamic.AppenderQuery object at 0x7f27972b27b0>
>>> print(task.comments)
SELECT comments.id AS comments_id, comments.content AS comments_content, comments.task_id AS comments_task_id, comments.user_id AS comments_user_id, comments.created_at AS comments_created_at, comments.updated_at AS comments_updated_at 
FROM comments 
WHERE ? = comments.task_id
>>> exit()
```

`1` は Day 19 で作ったタスクの番号です。今度はエラーが出ず、タスクを取り出せました。

`task.comments` はコメントのリストではなく、`AppenderQuery`（あとから条件を足せる問い合わせ）でした。`lazy="dynamic"` を指定したからです。`0x7f…` の部分は、あなたの画面では違う文字になります。`print` で中身を見ると、`comments` の表から `task_id` がこのタスクの番号に合う行を探す SQL（データベースへの命令の文）です。`?` の所に `1` が入ります。

ここで `task.comments.all()` を打つと `no such table: comments` のエラーになります。表はまだデータベースに無いからです。表は Step 6 で作ります。

#### 確認ポイント

- `db.session.get(Task, 1)` がエラーにならず、タスクが返る
- `task.comments` が `AppenderQuery` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `sqlalchemy.exc.InvalidRequestError: When initializing mapper Mapper[User(user)], expression 'Coment' failed to locate a name ('Coment').` で始まる文 | `relationship("Comment", …)` のクラス名の綴りが違う。`'Coment'` が打った名前 | `"Comment"` に直す |
| `Mapper 'Mapper[User(user)]' has no property 'comments'` のまま変わらない | `comments = …` を `class User` の外に書いた。または保存していない | 字下げを `created_projects = …` と同じ空白 4 つにして保存し、`flask shell` を開き直す |

### Step 4: models パッケージに Comment を足す（8分）

`app/models/__init__.py` に Comment の import を 1 行足します。この行が無いと、Step 6 の `flask db migrate` が `comments` の表を見つけられません。

```python
# filepath: app/models/__init__.py
# ◆ import に追加
from app.models.comment import Comment
from app.models.project import Project
```

`# ◆ import に追加` は「ファイルの上の import の並びに足す」という印です。2 行目の `from app.models.project import Project` はすでにある行です。その上に 1 行目を足します。名前の ABC 順（comment → project → task → user）に並べています。

`create_app` は `from app import models` でこのパッケージを読み込みます（Day 9）。読み込まれたモデルの表だけが `db.metadata`（アプリが知っている表の一覧）に載ります。`flask db migrate` はこの一覧とデータベースを比べて、足りない表を記録に書きます。

今日のここまでは、`flask shell` で `from app.models.comment import Comment` と自分で打っていました。だから Comment が使えていました。`create_app` から読み込まれるのは、この 1 行を足した後です。

```mermaid
flowchart LR
    A["create_app"] -->|from app import models| B["models/__init__.py"]
    B -->|import| C["Comment・Project・Task・User"]
    C --> D["db.metadata の表の一覧"]
    D -->|比べる| E["flask db migrate"]
```

#### 確認方法

`poetry run flask shell` を開き直して打ちます。

```text
>>> sorted(db.metadata.tables)
['comments', 'project', 'project_members', 'task', 'user']
>>> exit()
```

`comments` が一覧に入りました。この行を足す前に同じ命令を打つと、`comments` の無い 4 つが並びます。そのまま `flask db migrate` を打つと `No changes in schema detected.`（表の形に変わりは無い）で終わり、記録のファイルはできません。

#### 確認ポイント

- `sorted(db.metadata.tables)` に `'comments'` が入る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| 一覧に `'comments'` が無い | ファイルを保存していない。または `flask shell` を開き直していない | 保存して `exit()` し、`poetry run flask shell` を打ち直す |
| `ImportError: cannot import name 'Comment' from 'app.models.comment'` | `comment.py` の `class Comment` の名前の綴りが違う | Step 1 の最初のコードの `class Comment(Base):` と見比べる |

### Step 5: コメントのフォームを書く（20分）

コメントを投稿するフォームと、直すときのフォームを書きます。入力の決まり（空は断る・1000 文字まで）をクラスに書いておけば、明日のビュー関数は `validate_on_submit()` を呼ぶだけで確かめられます（Day 11）。

`app/forms` の中に `comment.py` を新しく作ります。3 つのコードに分けて書き足します。

#### 投稿のフォームと、タスクの番号を運ぶ欄

```python
# filepath: app/forms/comment.py
from wtforms import HiddenField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length

from app.forms.validators import AppForm


class CommentForm(AppForm):

    task_id = HiddenField(
        "タスクID", validators=[DataRequired(message="コメントするタスクがありません")]
    )
```

`HiddenField` は画面に見えない入力欄です。HTML では `<input type="hidden">` になります。利用者は打ちませんが、ボタンを押すと値が一緒に送られます。明日はタスクの詳細画面に投稿のフォームを置き、この欄にタスクの番号を入れておきます。どのタスクへのコメントかを、フォームと一緒に運ぶためです。

`DataRequired(message=…)` は空を断る決まりです。番号が空のまま届いたら、`message` の文をエラーにします。

#### 本文の欄と投稿のボタン

`CommentForm` の `task_id` の下に足します。

```python
# filepath: app/forms/comment.py
# ◆ CommentForm.task_id の後に追加
    content = TextAreaField(
        "コメント",
        validators=[
            DataRequired(message="コメントを入力してください"),
            Length(min=1, max=1000, message="コメントは1000文字以内で入力してください"),
        ],
        render_kw={
            "rows": 4,
            "placeholder": "コメントを入力してください...\n\n例：\n・進捗報告\n・質問や相談\n・完了報告\n・参考情報",
        },
    )

    submit = SubmitField("💬 コメント投稿")
```

`TextAreaField` は何行も打てる入力欄で、HTML では `<textarea>` になります（Day 15 のプロジェクトのフォームの説明の欄）。

| 書き方 | 意味 |
|--------|------|
| `Length(min=1, max=1000, …)` | 1 文字以上 1000 文字以下。外れたら `message` の文をエラーにする |
| `render_kw={…}` | HTML の入力欄に付ける属性を辞書で渡す |
| `"rows": 4` | 入力欄の高さを 4 行分にする |
| `"placeholder": …` | 何も打っていないときに薄い字で出す見本の文。`\n` は改行 |

Comment のモデルの `content` は `Text` で長さを決めていません。長さの上限を決めているのは、このフォームだけです。ブラウザの画面から 1 万文字のコメントを送られても、`validate_on_submit()` が `False` を返すので、ビュー関数は保存まで進みません。

Day 20 で見たとおり、フォームの決まりが守るのはブラウザから送られた値だけです。`flask shell` で `Comment(content=…)` を作ると、フォームを通らないので長さは確かめられず、そのまま保存されます。Task のように `@validates` をモデルに書いていないからです。コメントを入れる入口は明日の投稿と編集の画面だけなので、このアプリではフォームの検査で足りるとしています。

#### 編集のフォーム

`CommentForm` の下に、もう 1 つのクラスを足します。

```python
# filepath: app/forms/comment.py
# ◆ CommentForm の後に追加
class CommentEditForm(AppForm):

    content = TextAreaField(
        "コメント",
        validators=[
            DataRequired(message="コメントを入力してください"),
            Length(min=1, max=1000, message="コメントは1000文字以内で入力してください"),
        ],
        render_kw={"rows": 4},
    )

    submit = SubmitField("更新")
```

編集のフォームには `task_id` がありません。直すコメントは URL の番号で決まり、そのコメントがどのタスクのものかは `comment.task_id` に入っているからです。

フォームのクラスが持つボタンは「更新」の 1 つだけです。編集画面の「キャンセル」は、明日の Day 24 でテンプレートに書く、タスクの詳細画面へ戻るただのリンク（`<a>`）です。Day 20 のタスクの編集画面のキャンセルと同じ作りで、押してもフォームは送られません。だからフォームのクラスにボタンを持たせる必要がありません。

| | `CommentForm`（投稿） | `CommentEditForm`（編集） |
|---|---|---|
| `task_id` | あり（見えない欄） | なし |
| `content` | あり（見本の文つき） | あり |
| フォームのボタン | 投稿 | 更新 |

#### 確認方法

`poetry run flask shell` を開き直します。Day 11 と同じく、`test_request_context()`（ブラウザからリクエストが届いている最中の状態）を作ってからフォームを作ります。

```text
>>> from app.forms.comment import CommentForm
>>> ctx = app.test_request_context()
>>> ctx.push()
>>> form = CommentForm()
>>> form.task_id()
Markup('<input id="task_id" name="task_id" type="hidden" value="">')
>>> form.content.label()
Markup('<label for="content">コメント</label>')
>>> form.submit()
Markup('<input id="submit" name="submit" type="submit" value="💬 コメント投稿">')
>>> ctx.pop()
```

`task_id` の欄は `type="hidden"` になりました。

続けて、本文が空のまま送られたリクエストをまねます。`meta={"csrf": False}` は、`flask shell` で試すときだけ合言葉（`csrf_token`）の確かめを外す書き方です（Day 11）。

```text
>>> data = {"task_id": "1", "content": ""}
>>> ctx = app.test_request_context(method="POST", data=data)
>>> ctx.push()
>>> form = CommentForm(meta={"csrf": False})
>>> form.validate_on_submit()
False
>>> form.errors
{'content': ['コメントを入力してください']}
>>> ctx.pop()
```

`DataRequired` の `message` に書いた文が出ました。本文を入れて送ると、どうなるでしょうか。

```text
>>> data = {"task_id": "1", "content": "見出し案を3つ書きました"}
>>> ctx = app.test_request_context(method="POST", data=data)
>>> ctx.push()
>>> form = CommentForm(meta={"csrf": False})
>>> form.validate_on_submit()
True
>>> form.task_id.data
'1'
>>> form.content.data
'見出し案を3つ書きました'
>>> ctx.pop()
>>> exit()
```

![flask shell でコメントのフォームに空の本文と本文ありのリクエストを読ませた結果](./screenshots/day23/shell-form.png)

`True` が返り、2 つの欄の値を `.data` で読めました。`form.task_id.data` は `'1'` と `'` で囲まれた文字です。`HiddenField` は届いた値を文字のまま持ちます。

編集のフォームも確かめます。`poetry run flask shell` を開き直し、1001 文字の本文が送られたリクエストをまねます。`"あ" * 1001` は「あ」を 1001 個つなげた文字です（Day 20）。

```text
>>> from app.forms.comment import CommentEditForm
>>> data = {"content": "あ" * 1001}
>>> ctx = app.test_request_context(method="POST", data=data)
>>> ctx.push()
>>> form = CommentEditForm(meta={"csrf": False})
>>> form.validate_on_submit()
False
>>> form.errors
{'content': ['コメントは1000文字以内で入力してください']}
>>> form.submit()
Markup('<input id="submit" name="submit" type="submit" value="更新">')
>>> ctx.pop()
>>> exit()
```

`Length` の `max=1000` が 1001 文字を断り、`message` の文が出ました。`task_id` の欄が無くても、`content` だけで検査が済んでいます。ボタンは「更新」の 1 つです。

#### 確認ポイント

- `form.task_id()` が `type="hidden"` の入力欄になる
- 本文が空なら `{'content': ['コメントを入力してください']}` が出る
- 本文を入れると `validate_on_submit()` が `True` を返す
- 編集のフォームに 1001 文字を送ると `{'content': ['コメントは1000文字以内で入力してください']}` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `NameError: name 'HiddenField' is not defined` | 2 行目の `from wtforms import …` に `HiddenField` が無い | `HiddenField, SubmitField, TextAreaField` の 3 つを並べる |
| `RuntimeError: Working outside of request context.` | `ctx.push()` を打つ前に `CommentForm()` を打った | `ctx = app.test_request_context()` と `ctx.push()` を打ってからやり直す |
| `form.errors` が `{'csrf_token': ['The CSRF token is missing.']}` になる | `CommentForm()` に `meta={"csrf": False}` を渡していない | `form = CommentForm(meta={"csrf": False})` を打ち直す |

### Step 6: flask db migrate・upgrade で表を足す（12分）

モデルに書いた `comments` の表を、データベースに作ります。Day 9 と同じく、`flask db migrate` で差を記録に書き、`flask db upgrade` で記録をデータベースに当てます。

`migrations` のフォルダは Day 9 の `flask db init` で作ってあるので、`init` はもう打ちません。

```text
poetry run flask db migrate -m "add comments table"
```

```text
INFO  [alembic.runtime.migration] Context impl SQLiteImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.schemas
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.tables
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.types
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.constraints
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.defaults
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.comments
INFO  [alembic.autogenerate.compare.tables] Detected added table 'comments'
Generating /Users/taro/projects/redmine-clone/migrations/versions/283fa9b063d9_add_comments_table.py ...  done
```

`Detected added table 'comments'` は「`comments` の表がデータベースに無いので、足す記録を書く」という意味です。`-m` の後ろの `"add comments table"` は記録の名前で、ファイルの名前の後ろに付きます。頭の `283fa9b063d9` は記録の番号で、あなたの画面では違う文字になります。

できたファイルを VS Code で開きます。読むだけで、打ちません。`upgrade` の部分は次のとおりです。

```text
def upgrade():
    # ### commands auto generated by Alembic - please adjust! ###
    op.create_table('comments',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('content', sa.Text(), nullable=False, comment='コメント内容'),
    sa.Column('task_id', sa.Integer(), nullable=False, comment='タスクID'),
    sa.Column('user_id', sa.Integer(), nullable=False, comment='投稿者ID'),
    sa.Column('created_at', sa.DateTime(), nullable=False, comment='作成日時'),
    sa.Column('updated_at', sa.DateTime(), nullable=False, comment='更新日時'),
    sa.ForeignKeyConstraint(['task_id'], ['task.id'], ),
    sa.ForeignKeyConstraint(['user_id'], ['user.id'], ),
    sa.PrimaryKeyConstraint('id')
    )
    # ### end Alembic commands ###
```

`sa.Column` の 6 行は、Step 1 で書いた 6 つの列と 1 対 1 で並んでいます。`ForeignKeyConstraint(['task_id'], ['task.id'])` は `ForeignKey("task.id")` から写された外部キーの決まりです。

`relationship` の行は、記録のどこにもありません。`task`・`user`・`comments` は、Python の側でたどるための名前です。表に列を足すものではないからです。だから Step 2 と Step 3 では、Task と User の表は何も変わっていません。

記録をデータベースに当てます。

```text
poetry run flask db upgrade
```

```text
INFO  [alembic.runtime.migration] Context impl SQLiteImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade （前の記録の番号） -> 283fa9b063d9, add comments table
```

![flask db migrate と flask db upgrade の結果](./screenshots/day23/flask-db.png)

`（前の記録の番号）` には、Day 16 でタスクの表を足したときの記録の番号が入ります。画像では `day16` と出ていますが、あなたの画面では 12 文字の番号です。`Generating` の後ろのフォルダの場所も、あなたのパソコンの場所になります。記録は前の記録の番号を覚えていて、古い順に 1 本の列につながります。

```mermaid
flowchart LR
    A["Day 9<br>user"] --> B["Day 14<br>project"]
    B --> C["Day 15<br>project_members"]
    C --> D["Day 16<br>task"]
    D --> E["Day 23<br>comments"]
```

#### 確認方法

表ができたかを `flask shell` で確かめます。

```text
>>> from app.models.task import Task
>>> task = db.session.get(Task, 1)
>>> task.comments.all()
[]
>>> task.comments.count()
0
>>> exit()
```

Step 3 では `no such table: comments` で止まった `task.comments.all()` が、空のリスト `[]` を返しました。表はできていて、まだ 1 行も入っていません。

#### 確認ポイント

- `flask db migrate` の出力に `Detected added table 'comments'` が出る
- `flask db upgrade` の出力に `add comments table` で終わる `Running upgrade` の行が出る
- `task.comments.all()` が `[]` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `INFO  [alembic.env] No changes in schema detected.` | Step 4 の import の行が無い。またはファイルを保存していない | Step 4 をやり直して保存する。記録のファイルはできていないので、そのまま `flask db migrate` を打ち直す |
| `ERROR [flask_migrate] Error: Target database is not up to date.` | `flask db upgrade` を打つ前に、`flask db migrate` をもう 1 回打った | `poetry run flask db upgrade` を打つ |
| `sqlalchemy.exc.OperationalError: (sqlite3.OperationalError) no such table: comments` | `flask db upgrade` を打っていない | `exit()` で閉じ、`poetry run flask db upgrade` を打ってから開き直す |

### Step 7: flask run で画面を開いて確かめる（10分）

コメントを 1 件作り、タスクの側とユーザーの側の両方から取り出します。作ったコメントは、明日の Day 24 でコメント欄を作ると画面に並びます。

#### flask shell でコメントを作る

`poetry run flask shell` を開いて打ちます。番号 `1` は Day 19 で作ったタスクの番号です。

```text
>>> from app.models.comment import Comment
>>> from app.models.task import Task
>>> from app.models.user import User
>>> task = db.session.get(Task, 1)
>>> me = task.creator
>>> me
User('はなこ', 'hanako@example.com')
>>> taro = db.session.execute(db.select(User).filter_by(name="taro")).scalar_one_or_none()
>>> taro
User('taro', 'taro@example.com')
```

`task.creator` はタスクを作った人です。Day 19 のタスクは自分で作ったので、自分のユーザーが返ります。Day 13 の登録画面で作り、名前を `はなこ` に変えたユーザーです。taro は Day 12 に `flask shell` で入れた、もう 1 人のユーザーです。`filter_by(name="taro")` で名前から探しました（Day 9）。`taro` を打って何も出なければ、taro がいません。ナビの「登録」から、ユーザー名 `taro`・メールアドレス `taro@example.com` で登録してから打ち直します。

続けてコメントを作って保存します。

```text
>>> comment = Comment(content="見出し案を3つ書きました", task=task, user=me)
>>> db.session.add(comment)
>>> db.session.commit()
>>> comment
<Comment 1: 見出し案を3つ書きました...>
>>> comment.task_id, comment.user_id
(1, 2)
>>> comment.created_at
datetime.datetime(2026, 10, 31, 6, 40, 49, 682295)
```

`Comment(…)` には `task_id=1` ではなく `task=task` を渡しました。`relationship` の `task` にタスクそのものを入れると、保存するときに SQLAlchemy が番号を `task_id` に写します。`comment.task_id` が `1` になっているのはそのためです。`user_id` の `2` が、はなこの番号です。Day 12 の taro が 1 番、Day 13 に登録したはなこが 2 番になりました。前の Day でユーザーを作り直していると、違う数のこともあります。

`created_at` には保存した時の日時が入りました。`default=datetime.utcnow` が保存のときに呼ばれたからです。あなたの画面では今日の日時になります。

#### タスクとユーザーの両方からたどる

同じ `flask shell` で続けて打ちます。

```text
>>> task.comments.all()
[<Comment 1: 見出し案を3つ書きました...>]
>>> task.comments.count()
1
>>> me.comments.all()
[<Comment 1: 見出し案を3つ書きました...>]
>>> comment.can_edit(me), comment.can_edit(taro)
(True, False)
>>> comment.can_delete(taro)
False
>>> exit()
```

![flask shell でコメントを作り、タスクと書いた人の両方から取り出した結果](./screenshots/day23/shell-comment.png)

タスクと書いた人の両方から、同じ 1 件のコメントを取り出せました。どちらも同じ `<Comment 1: …>` です。`comments` の表の 1 行を、`task_id` で探すか `user_id` で探すかの違いだからです。

taro はコメントを書いた人でもタスクを作った人でもないので、`can_edit` も `can_delete` も `False` です。

#### 詳細画面を開く

```text
poetry run flask run --debug
```

Day 22 の最後に taro でログインしました。ブラウザを開いたままなら、ナビの右端に `taro` と「ログアウト」が出ています。今日の画面は、タスクを作ったはなこで見ます。右端が `taro` なら「ログアウト」を押し、移ったログイン画面で、はなこ（`hanako@example.com`・パスワード `aikotoba456`）としてログインします。右端が「ログイン」なら、それを押してから、はなことしてログインします。ナビの右端が `はなこ`（画像では `hanako`）になったら、ナビの「タスク」から `11月号の原稿を書く` を開きます。

![タスクの詳細画面。見出し「11月号の原稿を書く」の横は灰色の未対応の札、右上は編集・完了にする・削除のボタン、右の白いカードは詳細の表](./screenshots/day23/task-detail.png)

見た目は昨日と同じで、今作ったコメントはまだどこにも出ません。それで正しい状態です。ビューは書き換えずに、今日からコメントを取り出せるようになりました（下で説明します）。取り出したコメントを画面に並べるのは、`detail.html` にコメント欄を書く明日の Day 24 です。

詳細のビュー関数（Day 19）には `hasattr(task, "comments")` の行があります。昨日までは Task に `comments` が無かったので、この行は `False` を返していました。今日からは `True` になり、`sorted(task.comments, …)` が実際にコメントの表を読みます。ターミナルに `"GET /tasks/1/ HTTP/1.1" 200 -` が出ていれば、表を読んだうえで画面を返せています。画面に並べる部分は明日書きます。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- `task.comments.all()` と `me.comments.all()` に同じ `<Comment 1: …>` が出る
- `comment.can_edit(taro)` が `False` を返す
- タスクの詳細画面が、見出しにタスクのタイトルを出して開く

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `sqlalchemy.exc.IntegrityError: (sqlite3.IntegrityError) NOT NULL constraint failed: comments.task_id` | `Comment(…)` に `task=task` を渡し忘れた | `db.session.rollback()` を打ってから、`task=task` を入れて作り直す |
| `AttributeError: 'NoneType' object has no attribute 'comments'` | 番号 1 のタスクが無い（消した） | 一覧の画面にあるタスクの番号で `db.session.get(Task, 番号)` を打つ |
| 詳細画面が `OperationalError` で始まる文になる | Step 6 の `flask db upgrade` を打っていない | Ctrl+C で止め、`poetry run flask db upgrade` を打ってから起動し直す |
| 詳細画面に「編集」「完了にする」「削除」のボタンが出ない | taro でログインしたまま。taro はこのタスクを作った人でも担当でもない | ナビの右端の「ログアウト」を押し、はなこでログインし直す |
| `/login` を開いても、ログイン画面にならずトップページに移る | taro でログインしたまま。Day 12 の `login` は、ログイン中の人をトップページへ送る | ナビの右端の「ログアウト」を押してから、はなこでログインする |

### Step 8: git add と git commit でこの Day の終わりを残す（3分）

今日の変更を記録します。

```text
git status
```

```text
On branch main
Your branch is up to date with 'origin/main'.

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   app/models/__init__.py
	modified:   app/models/task.py
	modified:   app/models/user.py

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/forms/comment.py
	app/models/comment.py
	migrations/versions/283fa9b063d9_add_comments_table.py

no changes added to commit (use "git add" and/or "git commit -a")
```

書き足した 3 つのファイルが `modified`、新しく作った 2 つのファイルと `flask db migrate` が作った記録が `Untracked files` に並びます。記録のファイルも commit に入れます。本番のデータベースにも同じ表を作るとき、この記録を使うからです。

```mermaid
flowchart LR
    A["書き足した 3 つ<br>新しい 2 つ<br>記録 1 つ"] -->|git add .| B["次の記録に入れるもの"]
    B -->|git commit| C["今日の記録"]
```

```text
git add .
git commit -m "Comment モデルとコメントのフォーム"
```

```text
[main 38080e5] Comment モデルとコメントのフォーム
 6 files changed, 139 insertions(+)
 create mode 100644 app/forms/comment.py
 create mode 100644 app/models/comment.py
 create mode 100644 migrations/versions/283fa9b063d9_add_comments_table.py
```

`[main` の後ろの 7 文字と、記録のファイルの番号は、あなたの画面では違う文字になります。`139 insertions` の数も少し変わることがあります。移行のファイル（`migrations/versions/` の中のファイル）はあなたが `flask db migrate` で作るので、行数がこの例と前後します。GitHub（記録をインターネット上に置いておくサービス）にも送るときは `git push` を打ちます（Day 18 と同じ命令です）。

#### 確認ポイント

- `git commit` の出力に `6 files changed` が出る
- もう一度 `git status` を打つと `nothing to commit, working tree clean` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `no changes added to commit` で始まる文 | `git add .` を打たずに `git commit` を打った | `git add .` を打ってから `git commit` を打ち直す |

## 今日手に入れたもの

データベースに `comments` の表ができ、タスク 1 件に何件でもコメントを付けられるようになりました。コメントからは `comment.task` と `comment.user` で、タスクからは `task.comments`、ユーザーからは `user.comments` でたどれます。

コメントの入力の決まりは、投稿と編集の 2 つのフォームに書きました。ブラウザの画面から送られた空の本文と 1000 文字を超える本文は、保存する前に断れます。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| `Text` | 長さの上限を決めない文字の列の型 |
| `default=datetime.utcnow` | 保存のときに値が無ければ、その時の日時を入れる。`()` を付けずに関数を渡す |
| `onupdate` | 行を書き換えて保存するたびに入れ直す値 |
| `lazy="dynamic"` | 読んだ時点ではデータを取り出さず、`.all()` や `.count()` を後から付けられる問い合わせを返す |
| `HiddenField` | 画面に見えないが、ボタンを押すと一緒に送られる入力欄 |
| `render_kw` | フォームの入力欄の HTML に付ける属性（`rows`・`placeholder` など）を渡す辞書 |

## 理解チェック

今日書いたコードと、`flask shell` に出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. Step 1 だけを書いた時点で、タスクを取り出すと `has no property 'comments'` のエラーが出ました。なぜですか。**

A. Comment の `task = relationship("Task", back_populates="comments")` が、Task の側の `comments` を対の相手として探したからです。Task に `comments` が無かったので、SQLAlchemy は関係を組み立てられずに止まりました。

**Q2. `created_at` の `default=datetime.utcnow` を `default=datetime.utcnow()` と書くと、どうなりますか。**

A. ファイルを読み込んだ瞬間の日時が 1 つだけ決まり、その後に作るどのコメントにも同じ日時が入ります。`()` を付けずに関数を渡すと、保存のたびに呼ばれてその時の日時が入ります。

**Q3. Step 4 の import の行を足さずに `flask db migrate` を打つと、どうなりますか。**

A. `No changes in schema detected.` と出て、記録のファイルはできません。`create_app` が Comment を読み込まないので、`db.metadata` の表の一覧に `comments` が載らないからです。

## 次回予告

明日の Day 24 では、今日のモデルとフォームを使って、タスクの詳細画面にコメント欄を作ります。コメントの投稿・編集・削除のビュー関数を書き、`can_edit` と `can_delete` の答えでボタンを出し分けます。

その後、アプリを Render（作ったアプリをインターネットに公開するサービス）に載せて、本番の URL で開きます。

---

## 次に読むもの

- 前の日: [Day 22](./day22_プロジェクトのメンバー画面とプロジェクト詳細の仕上げ.md)
- 次の日: [Day 24](./day24_コメントの投稿・編集・削除とRenderへの公開.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 23: Comment モデルとコメントのフォーム |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑
