# Day 15: プロジェクトのメンバー（多対多）、状態・優先度の Enum、プロジェクトのフォーム

昨日は `Project` モデルを書きました。プロジェクトを作った人は `created_by` の列で覚えます。作った人は 1 人なので列 1 つで足ります。

プロジェクトに参加する人は 1 人ではありません。taro と hanako が「社内報の作成」に入り、hanako は「新人研修」にも入ることがあります。今日はこの「メンバー」を表に覚えさせます。あわせて明日からのタスクとプロジェクトの画面で使う部品を 2 つ用意します。1 つはタスクの状態と優先度に入れてよい値の一覧です。もう 1 つはプロジェクトの入力フォームです。

今日は画面が増えません。書いたものは `flask shell` で 1 つずつ動かして確かめます。

## 今日のゴール

Day 15 を終えると `flask shell` でプロジェクトにメンバーを足したり外したりできるようになります。プロジェクトからは「メンバーの一覧」を取り出せます。ユーザーからは「入っているプロジェクトの一覧」を取り出せます。

![flask shell でプロジェクトにメンバーを足して外す](./screenshots/day15/s5-members.png)

- [ ] `app/models/project.py` に中間テーブルとメンバーのメソッドを足す
- [ ] `app/models/user.py` に「入っているプロジェクト」の関係を足す
- [ ] `app/models/task.py` を作り、タスクの状態と優先度の Enum を書く
- [ ] `app/forms/project.py` を作り、プロジェクトとメンバー追加のフォームを書く
- [ ] `flask db migrate` と `flask db upgrade` で表を足し、`flask shell` でメンバーを出し入れする
- [ ] `flask run --debug` でログインしてプロフィールを開く
- [ ] 5 つのファイルを commit にする

## なぜこれをやるのか

プロジェクトとメンバーの関係を表の行で考えてみます。

| プロジェクト | メンバー |
|---|---|
| 社内報の作成 | taro・hanako |
| 新人研修 | hanako |

1 つのプロジェクトに何人も入ります。1 人の人も何個ものプロジェクトに入ります。このような関係を多対多（たたいた）と呼びます。

`project` の表へ列を 1 つ足す形では人の番号を 1 つしか入れられません。昨日の `created_by` と同じです。`member1`・`member2` と列を並べる形では人数の上限を先に決めなければなりません。そこでプロジェクトと人の組を 1 行ずつ書く表を別に作ります。この表を中間テーブルと呼びます。

| project_id | user_id |
|---|---|
| 1（社内報の作成） | 1（taro） |
| 1（社内報の作成） | 2（hanako） |
| 2（新人研修） | 2（hanako） |

メンバーを 1 人足すと行が 1 つ増え、外すと行が 1 つ消えます。人数に上限はありません。

```mermaid
erDiagram
    user ||--o{ project_members : "人の番号"
    project ||--o{ project_members : "プロジェクトの番号"
    user {
        int id
        string name
    }
    project {
        int id
        string name
    }
    project_members {
        int project_id
        int user_id
        datetime created_at
    }
```

`project_members` からは `user` と `project` の両方へ一対多の線が出ています。多対多は中間テーブルを挟んだ 2 本の一対多でできています。

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| 多対多と中間テーブル | たたいた・ちゅうかんテーブル | 片方の 1 行が相手の何行ともつながる関係。組を 1 行ずつ書く表（今日の `project_members`）を挟んで表す | 生徒と部活。1 人が 2 つの部に入り、1 つの部に何人もいる。入部届の束が中間テーブル |
| Enum | イーナム | 選べる値を名前つきで固定するクラス。一覧に無い値はエラーになる | 食券機のボタン。並んだボタンの品しか頼めない |
| `@property` | プロパティ | メソッドを `()` 無しで属性のように読ませる書き方 | レシートの合計の欄。自分で足し算しなくても見れば分かる |

多対多は Step 1 と Step 2 で、Enum と `@property` は Step 3 で書きながら説明します。

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | 中間テーブルとメンバーのメソッドを足す | 21分 |
| Step 2 | User 側の関係を足す | 11分 |
| Step 3 | 状態と優先度の Enum を書く | 24分 |
| Step 4 | プロジェクトとメンバー追加のフォームを書く | 17分 |
| Step 5 | flask db migrate・upgrade で表を足す | 12分 |
| Step 6 | flask run で画面を開いて確かめる | 10分 |
| Step 7 | git add と git commit でこの Day の終わりを残す | 3分 |

**合計時間**: 約 98 分です。

表の分は手を動かす時間です。今日は写すコードが 102 行あります。読む時間とエラーを直す時間で 30 分ほどを足してください。全部で約 128 分です。2 回に分けるなら Step 3 の確認が終わったところで区切れます。Step 1 と Step 2 の間では区切らないでください。Step 1 だけを書いた状態ではログインの画面が動かないからです。Step 1 の確認方法で見ます。

### Step 1: 中間テーブルとメンバーのメソッドを足す（21分）

`app/models/project.py` に中間テーブル `project_members` とメンバーを読み書きする 3 つのメソッドを足します。メソッドは足す・外す・入っているか調べるの 3 つです。モデルに持たせておけば後の Day の画面から 1 行で呼べます。

#### 1 つ目のブロック: 中間テーブル

<!-- code-block-length-exception: complete-copy-unit -->
```python
# filepath: app/models/project.py
# ◆ ファイル全体を置き換え
# ...
from app import Base, db

# プロジェクトメンバーシップの中間テーブル
# プロジェクトとユーザーの多対多の関係を表現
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


class Project(Base):
# ...
```

`# ◆ ファイル全体を置き換え` は印の行です。打ちません。2 つの `# ...` も打ちません。上の `# ...` は「ここまでの行は今のまま」という印です。下の `# ...` は「ここから後ろも今のまま」という印です。`class Project(Base):` から下は昨日のまま 1 文字も変えません。

打つのは `from app import Base, db` の下に 1 行あけて書く `# プロジェクトメンバーシップの中間テーブル` から `)` までの 18 行です。`)` の後は 2 行あけて昨日の `class Project(Base):` に続けます。

`project_members` はクラスではありません。`db.Table`（クラスを作らずに表だけを決める書き方）で作ります。この表の 1 行は「どのプロジェクトに誰が入っているか」の組です。行そのものに名前を付けて画面に出すことはありません。属性もメソッドも要らないのでクラスにせず表の形だけを書きます。

1 行目の `"project_members"` はデータベースの中の表の名前です。続く `db.Column` は列です。Day 8 の `User` の列と同じく「列の名前・型・決まり」の順に書きます。

| 列 | していること |
|----|--------------|
| `project_id` | `ForeignKey("project.id")` で `project` の表の `id` を指す |
| `user_id` | `ForeignKey("user.id")` で `user` の表の `id` を指す |
| `created_at` | 組を作った時刻。Day 8 と同じ `datetime.utcnow` で、行を足すときに自動で入る |

`ForeignKey`（外部キー）は「この列の値はあの表の `id` のどれか」という決まりです。`project_id` と `user_id` の両方に `primary_key=True` を付けています。2 つの列の組で主キーにするという意味です。同じプロジェクトと同じ人の組は表に 1 行しか入りません。同じ人を 2 回足そうとするとデータベースが断ります。

`ondelete="CASCADE"` は「指している先の行が消えたらこの組の行も一緒に消す」という決まりです。この決まりが無ければプロジェクトを消した後も組の行が残ります。どこにも無いプロジェクトのメンバーが表に残ってしまいます。

#### 2 つ目のブロック: メンバーの関係と 3 つのメソッド

```python
# filepath: app/models/project.py
# ◆ Project.creator の後に追加
    # プロジェクトメンバー（多対多の関係）
    members = db.relationship(
        "User",
        secondary=project_members,
        lazy="subquery",
        back_populates="member_projects",
    )

# ◆ Project.__repr__ の後に追加
    def add_member(self, user):
        if user not in self.members:
            self.members.append(user)

    def remove_member(self, user):
        if user in self.members:
            self.members.remove(user)

    def is_member(self, user):
        return user in self.members
```

印が 2 つあります。どちらも打ちません。上の印で昨日の `creator = db.relationship(…)` の下に `members` を足します。下の印で `__repr__` の下に 3 つのメソッドを足します。どちらも `class Project` の中なので行の頭に空白 4 つを入れます。間の空行は 1 行です。

`members` は昨日の `creator` と同じ `db.relationship`（ほかの表の行を属性として読む書き方）です。違うのは `secondary=project_members` の 1 行です。この 1 行があるので SQLAlchemy は `project` から `user` を探すときに `project_members` の表を通ります。

```mermaid
flowchart LR
    P["project の行<br>id=1 社内報の作成"] -->|"project_id=1 の組を探す"| M["project_members<br>(1,1) と (1,2)"]
    M -->|"user_id の 1 と 2"| U["user の行<br>taro と hanako"]
```

| 引数 | 意味 |
|------|------|
| `"User"` | 相手のモデルのクラスの名前 |
| `secondary=project_members` | 1 つ目のブロックで作った中間テーブルを通って探す |
| `lazy="subquery"` | プロジェクトを表から取り出すときに、メンバーも一緒に取り出す。`members` はふつうのリストになる |
| `back_populates="member_projects"` | 相手の `User` 側の対になる属性の名前。Step 2 で書く |

3 つのメソッドはリストの操作だけでできています。`in` は「リストに入っているか」を `True` か `False` で返します。`append` はリストの最後に足し、`remove` はリストから取り除きます。`members` のリストに人を足して `commit` すれば SQLAlchemy が `project_members` に組の行を 1 つ書きます。

`add_member` は足す前に `if user not in self.members:` で「まだ入っていないか」を見ます。同じ組は表に 2 行入りません。1 つ目のブロックで決めたとおりです。確かめずに足すと `commit` のときにデータベースが断ってエラーになります。`remove_member` も同じです。入っていない人を `remove` するとエラーになるので先に確かめます。

#### 確認方法

`redmine-clone` の中で `poetry run flask shell` を打ち、`>>>` の後ろを 1 行ずつ打ちます。

```text
>>> from app.models.project import project_members
>>> project_members.columns.keys()
['project_id', 'user_id', 'created_at']
>>> db.session.execute(db.select(User).filter_by(email="hanako@example.com")).scalar_one()
Traceback (most recent call last):
（ここに長い行が続きます）
sqlalchemy.exc.InvalidRequestError: Mapper 'Mapper[User(user)]' has no property 'member_projects'.  If this property was indicated from other mappers or configure events, ensure registry.configure() has been called.
```

![Step 1 だけを書いた状態の flask shell](./screenshots/day15/s1-shell.png)

`project_members.columns.keys()` は表の列の名前の一覧です。書いた 3 つの列が出ました。

3 行目は hanako をメールアドレスで探す行です。Day 13 のプロフィールの編集で名前を `はなこ` に変えたので、名前ではなくメールアドレスで探します。行の最後の `scalar_one()` は、Day 9 の `scalar_one_or_none()` と同じく 1 件ならその `User` を返します。違うのは 0 件のときで、`None` を返さずに `NoResultFound` のエラーで止まります。hanako は必ず表にいるはずなので、いなければその場で気づけるこちらを使います。この行は、わざとエラーになる状態で打っています。最後の行の `has no property 'member_projects'` は「`User` に `member_projects` という属性が無い」という意味です。`members` の `back_populates="member_projects"` が、まだ書いていない `User` 側の属性を名指ししているからです。

どれかのモデルで最初に表を読む時点で SQLAlchemy は全部のモデルの `relationship` の対がそろっているかを確かめます。今回は `User` を読もうとした時点で `Project` の `members` の相手が見つからずに止まりました。Step 2 で `User` 側を書くと同じ行が通ります。`exit()` で閉じてから Step 2 へ進みます。

この状態で `flask run` してログインしても同じエラーになります。ログインの処理が `User` を読むからです。ブラウザで確かめるのは Step 6 にします。

#### 確認ポイント

- `project_members.columns.keys()` が `['project_id', 'user_id', 'created_at']` を返す
- hanako を取り出す行が `has no property 'member_projects'` で止まる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `NameError: name 'project_members' is not defined` | 1 つ目のブロックの中間テーブルが無いか、代入の左側を `project_member` などと打ち違えた | 1 つ目のブロックを `class Project(Base):` より上に書き、左側を `project_members` にする |
| `sqlalchemy.exc.NoForeignKeysError: Could not determine join condition between parent/child tables on relationship Project.members` | `ForeignKey("projects.id")` のように表の名前を変えて打った | `"project.id"` と `"user.id"` に直す。表の名前は `__tablename__` に書いた名前で、`s` は付かない |

### Step 2: User 側の関係を足す（11分）

`app/models/user.py` にユーザーから「自分が入っているプロジェクト」を読む属性 `member_projects` を足します。Step 1 の `members` はプロジェクトから人を見る向きでした。今度は人からプロジェクトを見る向きを同じ中間テーブルで読めるようにします。

```python
# filepath: app/models/user.py
# ◆ User.created_projects の後に追加
    # プロジェクトメンバーシップ（多対多関係）
    member_projects = relationship(
        "Project",
        secondary="project_members",
        lazy="dynamic",
        back_populates="members",
    )
```

印の行は打ちません。昨日書いた `created_projects = relationship(…)` の下に空行を 1 行あけて足します。`class User` の中なので行の頭に空白 4 つを入れます。

Step 1 の `members` と並べると 2 つの属性が対になっていることが分かります。

| | `Project.members` | `User.member_projects` |
|---|---|---|
| 相手 | `"User"` | `"Project"` |
| 通る表 | `project_members`（変数） | `"project_members"`（文字） |
| `back_populates` | `"member_projects"` | `"members"` |
| `lazy` | `"subquery"` | `"dynamic"` |

`back_populates` は互いに相手の属性の名前を指します。片方を書き換えればもう片方は SQLAlchemy が合わせます。たとえば `p.members` に hanako を足せば `hanako.member_projects` にもそのプロジェクトが現れます。

`secondary` が文字の `"project_members"` になっている理由は `user.py` が `project_members` の変数を import していないことです。表の名前を文字で書けば SQLAlchemy が全部のモデルを読み終えた後で名前から表を探します。`user.py` から `project.py` を import しなくて済みます。

`lazy="dynamic"` は「探し方」だけを返す指定です。属性を読んだ時点では表を読みません。2 つの属性で読み方を変えたのは使われ方が違うからです。プロジェクトの画面を開くたびにアプリは見ている人がメンバーかどうかを `members` の全員と照らして確かめます。プロジェクトを開けばメンバーは必ず要るので `lazy="subquery"` で一緒に取り出しておきます。ユーザーが入っているプロジェクトの一覧を使う画面は一部だけです。だから `lazy="dynamic"` にして要るときだけ `.all()` を付けて取り出します。

#### 確認方法

`poetry run flask shell` を開き直してから Step 1 でエラーになった行をもう一度打ちます。

```text
>>> hanako = db.session.execute(db.select(User).filter_by(email="hanako@example.com")).scalar_one()
>>> hanako
User('はなこ', 'hanako@example.com')
>>> hanako.member_projects
<sqlalchemy.orm.dynamic.AppenderQuery object at 0x7ffb4f737b60>
```

![User 側を足すと hanako を取り出せる](./screenshots/day15/s2-shell.png)

hanako が取り出せました。`relationship` の対がそろったからです。

`hanako.member_projects` を打つと出るのはリストではなく `AppenderQuery`（まだ表を読んでいない探し方の入れ物）です。これが `lazy="dynamic"` の動きです。`0x7f…` の部分はあなたの画面では違う文字です。ここで `.all()` を付けると `no such table: project_members` のエラーになります。中間テーブルはまだデータベースに無いからです。表は Step 5 で作ります。`exit()` で閉じます。

#### 確認ポイント

- hanako を取り出す行がエラーにならず、`User('はなこ', 'hanako@example.com')` が出る
- `hanako.member_projects` が `AppenderQuery` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `sqlalchemy.exc.InvalidRequestError: Mapper 'Mapper[Project(project)]' has no property 'member'.` | `back_populates="members"` の `s` を落とした | `back_populates="members"` に直す |
| `expression 'project_member' failed to locate a name` | `secondary="project_member"` と表の名前を打ち違えた | `secondary="project_members"` に直す |
| `has no property 'member_projects'` がまだ出る | `user.py` を保存していないか、`member_projects` を別の名前で打った | 保存してから `flask shell` を開き直す。属性の名前は Step 1 の `back_populates` と同じ `member_projects` にする |

### Step 3: 状態と優先度の Enum を書く（24分）

`app/models/task.py` を作り、タスクの状態（未対応・進行中・完了）と優先度（低・中・高）を書きます。タスクの表は明日作ります。表より先に状態と優先度に入れてよい値の一覧を決めておきます。

状態をただの文字で持つ形を考えます。ある画面は `"done"`、別の画面は `"Done"` と書いても Python はどちらも受け付けます。完了したタスクを `"done"` で探す絞り込みには `"Done"` のタスクが出てきません。入れてよい値を一覧にしておけば一覧に無い値は使った時点でエラーになります。この一覧を作る道具が Enum（イーナム。選べる値を名前つきで固定するクラス）です。

#### 1 つ目のブロック: 状態の値と日本語の名前

```python
# filepath: app/models/task.py
from enum import Enum


class TaskStatus(str, Enum):

    TODO = "todo"
    IN_PROGRESS = "in_progress"
    # IN_REVIEW status removed as it's not used in the application (YAGNI)
    DONE = "done"

    @property
    def label(self) -> str:
        return {
            self.TODO: "未対応",
            self.IN_PROGRESS: "進行中",
            self.DONE: "完了",
        }[self]
```

`app/models/task.py` を新しく作って書きます。1 行目の `# filepath: …` の行は打ちません。

クラスの継承は Day 8 の `class Base(DeclarativeBase):` で見ました。`class TaskStatus(str, Enum):` は親を 2 つ書いています。`Enum` を継ぐと、クラスの中の `TODO = "todo"` の 1 行 1 行が「選べる値」になります。`str` も継いでいるので、`TaskStatus.DONE` は文字の `"done"` と同じものとして比べられます。データベースの列には文字のまま入れられ、フォームから届いた `"done"` とも比べられます。

英語のコメントの行は「レビュー中の状態は使っていないので外した」という作者の記録です。最後の `YAGNI`（ヤグニ）は You Aren't Gonna Need It（それは要らなくなる）の頭文字で、「今使わない物は作らない」という考え方を指します。コメントなので動きは変わりません。このまま写します。

`@property`（メソッドを属性のように読ませるデコレーター）を付けた `label` は、`TaskStatus.TODO.label` のように `()` を付けずに呼べます。中身は辞書（Day 7 の `{}`）で、キーが状態、値が画面に出す日本語です。`[self]` で自分の状態をキーにして日本語を引きます。

#### 2 つ目のブロック: 色の名前と文字への直し方

```python
# filepath: app/models/task.py
# ◆ TaskStatus.label の後に追加
    @property
    def badge_color(self) -> str:
        return {
            self.TODO: "secondary",
            self.IN_PROGRESS: "primary",
            self.DONE: "success",
        }[self]

    def __str__(self) -> str:
        return self.value
```

印の行は打ちません。1 つ目のブロックの `label` の下に空行を 1 行あけて足します。行の頭は空白 4 つです。

`badge_color` は Bootstrap（class の名前で見た目を付ける部品。Day 3 で読みました）の色の名前を返します。`success` は緑、`primary` は青、`secondary` は灰色です。タスクの一覧の画面で状態を色つきの札で出すときに使います。

`__str__` は `str(…)` で文字に直したときの形を決めるメソッドです。これが無いと `str(TaskStatus.DONE)` は `'TaskStatus.DONE'` になります。テンプレートの `{{ 値 }}` も同じ直し方で文字にします。だから画面に `TaskStatus.DONE` と出てしまいます。`self.value` を返すと `'done'` になります。

#### 3 つ目のブロック: 優先度

```python
# filepath: app/models/task.py
# ◆ TaskStatus の後に追加
class TaskPriority(int, Enum):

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

印の行は打ちません。`TaskStatus` のクラスの下に空行を 2 行あけて足します。こちらはクラスの外なので `class` の行は行の頭から書きます。

`TaskStatus` と同じ形です。違うのは親が `str` ではなく `int` なところです。優先度は数なので `TaskPriority.HIGH > TaskPriority.LOW` のように大きさを比べられます。この比べ方は優先度の高い順で並べるときに使います。`TaskPriority` には `__str__` を書きません。表には `.value` の数を入れ、画面では `label` の「高」を使います。Enum のまま文字に直す場面が無いのはこのためです。

```mermaid
flowchart LR
    A["TaskStatus.DONE"] -->|".value"| B["'done'<br>表に入れる値"]
    A -->|".label"| C["'完了'<br>画面に出す文字"]
    A -->|".badge_color"| D["'success'<br>札の色"]
```

1 つの値から表に入れる文字・画面の日本語・色の 3 つを引けます。画面ごとに「done なら完了で緑」と書き分けずに済みます。

#### 確認方法

`poetry run flask shell` を開き、`>>>` の後ろを 1 行ずつ打ちます。

```text
>>> from app.models.task import TaskStatus, TaskPriority
>>> list(TaskStatus)
[<TaskStatus.TODO: 'todo'>, <TaskStatus.IN_PROGRESS: 'in_progress'>, <TaskStatus.DONE: 'done'>]
>>> TaskStatus.TODO.label
'未対応'
>>> TaskStatus("done")
<TaskStatus.DONE: 'done'>
>>> TaskStatus("done").badge_color
'success'
>>> TaskStatus.DONE == "done"
True
>>> str(TaskStatus.IN_PROGRESS)
'in_progress'
>>> TaskPriority(3).label
'高'
>>> TaskPriority.HIGH > TaskPriority.LOW
True
>>> TaskStatus("review")
Traceback (most recent call last):
ValueError: 'review' is not a valid TaskStatus
```

![Enum を flask shell で試す](./screenshots/day15/s3-enum.png)

`list(TaskStatus)` は選べる値の一覧です。書いた 3 つが出ました。`TaskStatus("done")` は文字から Enum の値を引く書き方です。表から読んだ `"done"` をこの形で `TaskStatus.DONE` に戻します。

最後の `TaskStatus("review")` は一覧に無い値なので `ValueError` で断られました。`Traceback` と最後の行の間には `File …` の行がいくつか出ます。打ち間違えた状態の名前は使った時点でこのエラーになります。`exit()` で閉じます。

#### 確認ポイント

- `TaskStatus.TODO.label` が `'未対応'`、`str(TaskStatus.IN_PROGRESS)` が `'in_progress'` を返す
- `TaskStatus("review")` が `ValueError` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `<bound method TaskStatus.label of <TaskStatus.TODO: 'todo'>>` と出る | `label` の上の `@property` を落とした | `def label` の上の行に `@property` を足す |
| `str(TaskStatus.IN_PROGRESS)` が `'TaskStatus.IN_PROGRESS'` になる | `__str__` を書いていないか、`TaskStatus` の外に書いた | `__str__` を `badge_color` の下に、空白 4 つ下げて書く |
| `ModuleNotFoundError: No module named 'app.models.task'` | ファイルを `app/models/` の外に作った | `app/models/task.py` の場所に移す |

### Step 4: プロジェクトとメンバー追加のフォームを書く（17分）

`app/forms/project.py` を作り、プロジェクトの入力フォームとメンバーを足すフォームの 2 つを書きます。画面はまだありません。Day 11 で `app/forms/user.py` を先に書いてから画面を作ったのと同じ順です。フォームを先にそろえます。

#### 1 つ目のブロック: プロジェクトのフォーム

<!-- code-block-length-exception: complete-copy-unit -->
```python
# filepath: app/forms/project.py
# -*- coding: utf-8 -*-

from wtforms import SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional

from app.forms.validators import AppForm


class ProjectForm(AppForm):

    # プロジェクト名（必須項目、100文字まで）
    name = StringField("プロジェクト名", validators=[DataRequired(), Length(max=100)])

    # プロジェクトの説明（任意項目、1000文字まで）
    description = TextAreaField("説明", validators=[Optional(), Length(max=1000)])

    # プロジェクトの状態（進行中 or 完了）
    status = SelectField(
        "ステータス",
        choices=[("active", "進行中"), ("completed", "完了")],
        validators=[DataRequired()],
    )

    # 送信ボタン
    submit = SubmitField("保存")
```

`app/forms/project.py` を新しく作って書きます。

最初に打つ `# -*- coding: utf-8 -*-` は「このファイルの文字は UTF-8 で書いてある」と Python に伝える行です。今の Python は書かなくても UTF-8 として読みます。無くても動きは同じです。`app/models/project.py` の 1 行目にもある行です。そろえて写します。

読み込みの `AppForm` は Day 11 と同じ、`app/forms/validators.py` にあるフォームクラスの親です。このアプリのフォームは全部この親を継承します。

欄の決まりは昨日の `Project` モデルの列に合わせてあります。

| 欄 | 決まり | 合わせた列 |
|----|--------|-----------|
| `name` | 空は不可・100 文字まで | `db.String(100), nullable=False` |
| `description` | 空でもよい・1000 文字まで | `db.Text` |
| `status` | `active` か `completed` のどちらか | `default="active"` の `status` |

列は 100 文字までです。フォームが 101 文字を通すと保存のときに困ります。本番の PostgreSQL は `value too long for type character varying(100)` のエラーで保存を断ります。手元の SQLite は長さを見ないので 101 文字のまま入ります。フォームで先に断れば利用者は画面のエラーの文を見て直せます。

`TextAreaField` は複数行を打てる入力欄（`<textarea>`）です。`Optional()` は「空ならこの後ろの決まりを見ない」という決まりです。説明を書かずに送ると `Length(max=1000)` を確かめずに通します。

`SelectField` は選択肢から選ぶ欄（`<select>`）です。Day 11 で名前だけ出ました。`choices` の 1 組は `(送る値, 画面の文字)` です。画面には「進行中」「完了」が並び、選ぶと `active` か `completed` が届きます。`choices` に無い値が届くと断ります。

#### 2 つ目のブロック: メンバーを足すフォーム

```python
# filepath: app/forms/project.py
# ◆ ProjectForm の後に追加
class ProjectMemberForm(AppForm):

    # 追加するユーザーの選択（必須）
    user_id = SelectField("ユーザー", coerce=int, validators=[DataRequired()])

    # 送信ボタン
    submit = SubmitField("追加")
```

印の行は打ちません。`ProjectForm` のクラスの下に空行を 2 行あけて足します。

`user_id` も `SelectField` です。ただし `choices` を書いていません。選択肢は表に入っている人の一覧です。人が登録するたびに変わります。クラスに書いた値はアプリの起動のときに 1 回決まるだけです。だからメンバーの画面を開くたびにビュー関数が `choices` を入れます。

`coerce=int` は届いた文字を数へ直す指定です。ブラウザから届く値は `"2"` のような文字です。`User` の `id` は数なので比べる前に数の `2` へ直します。

#### 確認方法

`poetry run flask shell` を開きます。Day 11 と同じく POST で値が届いた状態を作ります。`meta={"csrf": False}` で合言葉の確かめを外して試します。

```text
>>> from app.forms.project import ProjectForm, ProjectMemberForm
>>> data = {"name": "", "status": "archived"}
>>> ctx = app.test_request_context(method="POST", data=data)
>>> ctx.push()
>>> form = ProjectForm(meta={"csrf": False})
>>> form.validate_on_submit()
False
>>> form.errors
{'name': ['This field is required.'], 'status': ['Not a valid choice.']}
>>> ctx.pop()
```

空の名前は `DataRequired()` に断られました。`choices` に無い `archived` は `SelectField` に断られました。

続けてメンバーを足すフォームを試します。先に表の人の一覧から選択肢を作ります。

次のブロックの 1 行目は内包表記（リストを 1 行で作る書き方）です。表の全員について `(番号, 名前)` の組を集めたリストを作ります。`choices` の番号はあなたの表と違うことがあります。`ctx = …` の行の `"2"` には `choices` に出た hanako の番号を入れて打ちます。

3 つ目に打つ `ctx = …` の行の `data={"user_id": "2"}` の `2` は、hanako の番号です。2 つ目に打つ `choices` の結果で `'はなこ'` の左の数を見て、`2` でなければその数に変えて `ctx = …` の行を打ちます。

```text
>>> choices = [(u.id, u.name) for u in db.session.scalars(db.select(User)).all()]
>>> choices
[(1, 'taro'), (2, 'はなこ')]
>>> ctx = app.test_request_context(method="POST", data={"user_id": "2"})
>>> ctx.push()
>>> form = ProjectMemberForm(meta={"csrf": False})
>>> form.validate_on_submit()
Traceback (most recent call last):
TypeError: Choices cannot be None.
>>> form.user_id.choices = choices
>>> form.validate_on_submit()
True
>>> form.user_id.data
2
>>> ctx.pop()
```

![フォームを flask shell で試す](./screenshots/day15/s4-form.png)

1 行目は内包表記（リストを 1 行で作る書き方）です。表の全員について `(番号, 名前)` の組を集めたリストを作ります。`db.session.scalars(db.select(User))` は Day 9 の `db.session.execute(db.select(User)).scalars()` の短い形です。同じく各行を `User` にして返します。

`choices` を入れる前の `validate_on_submit()` は `TypeError: Choices cannot be None.` で止まりました。選択肢が無いと届いた値が選べる値かどうかを決められないからです。メンバーの画面のビュー関数が毎回 `choices` を入れるのはこのためです。


入れた後は `True` になりました。`form.user_id.data` は文字の `"2"` ではなく数の `2` です。`coerce=int` が直しました。`exit()` で閉じます。

#### 確認ポイント

- `ProjectForm` の `form.errors` に `name` と `status` のエラーが出る
- `ProjectMemberForm` は `choices` を入れる前は `TypeError`、入れた後は `True` になり、`form.user_id.data` が数の `2` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `{'user_id': ['Not a valid choice.']}` | `data={"user_id": "2"}` の番号が `choices` に無い | `choices` に出た hanako の番号に変えて、`ctx = …` の行から打ち直す |
| `ImportError: cannot import name 'TextareaField' from 'wtforms'` | `TextAreaField` の `A` を小文字で打った | `TextAreaField`（T・A・F が大文字）に直す |
| `{'csrf_token': ['The CSRF token is missing.']}` が出る | `meta={"csrf": False}` を付けずにフォームを作った | `form = ProjectForm(meta={"csrf": False})` の形で打ち直す |

### Step 5: flask db migrate・upgrade で表を足す（12分）

Step 1 で書いた `project_members` の表をデータベースに作ります。Day 9 と同じ 2 つの命令です。`flask db migrate` がモデルと今の表を比べて差を記録ファイルに書き、`flask db upgrade` がその記録をデータベースに当てます。

```text
poetry run flask db migrate -m "add project members"
```

```text
INFO  [alembic.autogenerate.compare.tables] Detected added table 'project_members'
Generating /Users/taro/projects/redmine-clone/migrations/versions/2131eae4fbf9_add_project_members.py ...  done
```

`INFO` の行はほかにもいくつか出ます。大事なのは上の 2 行です。`Detected added table 'project_members'` は「`project_members` の表がデータベースに無いので足す記録を書く」という意味です。`Generating` の後ろのパスはあなたが `redmine-clone` を置いた場所です。Windows では `C:\Users\…` で始まります。

見つかった差はこの 1 つの表だけです。Step 3 の Enum は表ではないので記録に入りません。Step 4 のフォームも同じです。`members` と `member_projects` の 2 つの `relationship` も表の列ではないので入りません。データベースに足すのは組の行を入れる表 1 つです。

```text
poetry run flask db upgrade
```

```text
INFO  [alembic.runtime.migration] Context impl SQLiteImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade 5fbec48112af -> 2131eae4fbf9, add project members
```

![flask db migrate と upgrade の出力](./screenshots/day15/migrate.png)

上の 2 行は SQLite のデータベースへ記録を当てるたびに出る知らせです。3 行目の `5fbec48112af` は昨日の記録の番号、`2131eae4fbf9` は今作った記録の番号です。どちらもあなたの画面では違う文字になります。

作られた記録ファイルの中は読むだけです。打ちません。

```text
def upgrade():
    # ### commands auto generated by Alembic - please adjust! ###
    op.create_table('project_members',
    sa.Column('project_id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(), nullable=True),
    sa.ForeignKeyConstraint(['project_id'], ['project.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('project_id', 'user_id')
    )
```

最後の `PrimaryKeyConstraint('project_id', 'user_id')` が Step 1 の 2 つの `primary_key=True` から作られた「2 つの列の組で主キー」の決まりです。

#### 確認方法

表ができたのでプロジェクトにメンバーを出し入れします。`poetry run flask shell` を開き、`>>>` の後ろを 1 行ずつ打ちます。

```text
>>> from app.models.project import project_members
>>> taro = db.session.execute(db.select(User).filter_by(name="taro")).scalar_one()
>>> hanako = db.session.execute(db.select(User).filter_by(email="hanako@example.com")).scalar_one()
>>> p = Project(name="社内報の作成", creator=taro)
>>> p.add_member(taro)
>>> p.add_member(hanako)
>>> p.add_member(hanako)
>>> db.session.add(p)
>>> db.session.commit()
>>> p.members
[User('taro', 'taro@example.com'), User('はなこ', 'hanako@example.com')]
>>> p.is_member(hanako)
True
>>> hanako.member_projects.all()
[<Project 社内報の作成>]
>>> db.session.execute(db.select(project_members)).all()
[(1, 1, datetime.datetime(2026, 10, 31, 7, 13, 38, 523188)), (1, 2, datetime.datetime(2026, 10, 31, 7, 13, 38, 523191))]
```

hanako を 2 回足しても `p.members` の hanako は 1 人です。2 回目は `add_member` の `if user not in self.members:` が足さずに抜けました。

`hanako.member_projects.all()` にはプロジェクトの側から足した「社内報の作成」が出ました。反対の向きの `member_projects` にも同じプロジェクトが出たのは `back_populates` で対にしたからです。

最後の行は中間テーブルの行をそのまま読んでいます。`(プロジェクトの番号, 人の番号, 足した時刻)` の組が 2 行あります。番号と時刻はあなたの画面では違います。時刻は日本の時計より 9 時間前に見えます。`datetime.utcnow` が世界標準時（UTC）で時刻を入れるからです。

続けて hanako を外してからプロジェクトを消します。

```text
>>> p.remove_member(hanako)
>>> db.session.commit()
>>> p.is_member(hanako)
False
>>> hanako.member_projects.all()
[]
>>> db.session.delete(p)
>>> db.session.commit()
>>> db.session.execute(db.select(project_members)).all()
[]
```

外した hanako の組の行は消え、プロジェクトを消すと taro の組の行も消えました。手元の SQLite で組の行を消しているのは SQLAlchemy です。プロジェクトを消す前に `project_members` の組の行を消す命令を送っています。本番の PostgreSQL では表に書いた `ondelete="CASCADE"` の決まりも働きます。

中間テーブルが空に戻ったので明日からの Day で作るプロジェクトと混ざりません。`exit()` で閉じます。

```mermaid
sequenceDiagram
    participant S as flask shell
    participant P as Project の p
    participant T as project_members の表
    S->>P: add_member(taro)・add_member(hanako)
    S->>T: commit で (1,1) と (1,2) を書く
    S->>P: remove_member(hanako)
    S->>T: commit で (1,2) を消す
    S->>T: delete(p) と commit で (1,1) も消す
```

#### 確認ポイント

- `flask db migrate` の出力に `Detected added table 'project_members'` が出る
- hanako を 2 回足しても `p.members` に hanako は 1 人
- プロジェクトを消した後の `db.session.execute(db.select(project_members)).all()` が `[]` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `INFO  [alembic.env] No changes in schema detected.` | Step 1 の `project.py` を保存していない | 保存してから `flask db migrate` を打ち直す |
| `ERROR [flask_migrate] Error: Target database is not up to date.` | `flask db upgrade` を打つ前に `flask db migrate` をもう 1 回打った | `poetry run flask db upgrade` を打つ |
| `sqlalchemy.exc.OperationalError: (sqlite3.OperationalError) no such table: project_members` | `flask db upgrade` を打っていない | `exit()` で閉じ、`poetry run flask db upgrade` を打ってから開き直す |

### Step 6: flask run で画面を開いて確かめる（10分）

今日足した `relationship` を入れた状態で昨日までの画面が動くことを確かめます。ログインの送信（`POST /login`）ではビュー関数がメールアドレスで `User` を表から読みます。ログインした後は画面を開くたびに Flask-Login が Cookie の番号から `User` を読みます。Step 1 で見たとおり `User` を読むときに全部のモデルの `relationship` の対が確かめられます。対が合っていなければここでエラーの画面になります。

`poetry run flask run --debug` で起動します。Day 14 の終わりに taro でログインしたので、ブラウザはまだ taro のセッションの Cookie を持っています。ログインしたままだと `/login` はトップページへ移るだけで、ログインの欄が出ません。先にログアウトします。アドレス欄へ `http://127.0.0.1:5000/logout` を打って開きます。

| 出た画面 | 意味 |
|---------|------|
| ログイン画面に水色の枠で「ログアウトしました。」 | taro のままだったので、ログアウトした |
| ログイン画面に黄色の枠で「このページにアクセスするにはログインが必要です。」 | ブラウザを閉じたときなどに Cookie が消え、もうログアウトしていた |

どちらの画面でも、ここからはログインしていない状態です。続けて次の順に開きます。

1. `http://127.0.0.1:5000/login` を開き、`hanako@example.com` とパスワード `aikotoba456` で送る
2. `http://127.0.0.1:5000/profile` を開く

パスワードは Day 13 の Step 5 で変えたものです。1 はトップページへ移り「おかえりなさい、はなこさん！」の知らせが出ます。2 は見出し「プロフィール」の画面です。名前の `はなこ` とメールアドレスが表に出ます。

![ログインした hanako のプロフィール](./screenshots/day15/profile.png)

ターミナルには次の記録が出ます。最初に開いた `/logout` の `GET /logout … 302` と `GET /login … 200` の 2 行は、この 4 行より上に出ます。画像はその後の 4 行です。

```text
127.0.0.1 - - [31/Oct/2026 07:13:42] "GET /login HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 07:13:43] "POST /login HTTP/1.1" 302 -
127.0.0.1 - - [31/Oct/2026 07:13:43] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 07:13:43] "GET /profile HTTP/1.1" 200 -
```

![ログインしてプロフィールを開いたときのターミナルの記録](./screenshots/day15/flask-run.png)

`POST /login` の `302` はログインに成功してトップページへ移った印です。`GET /profile` の `200` は Cookie の番号から hanako を表から読んでプロフィールを作れた印です。時刻はあなたの画面と違います。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- ログインするとトップページへ移る
- `/profile` で見出し「プロフィール」の画面が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `/login` を開くとトップページが出て、ログインの欄が出ない | まだ taro でログインしている | `http://127.0.0.1:5000/logout` を開いてログアウトしてから、`/login` を開き直す |
| ログインで `Internal Server Error` の画面になる | Step 1 と Step 2 の `back_populates` の名前が合っていない | ターミナルの最後の行の `has no property '…'` の名前を見て、Step 1 か Step 2 の名前を直す |
| 「メールアドレスまたはパスワードが正しくありません。Invalid credentials.」が出る | hanako のパスワードを Day 13 で変えていない | 古いパスワード `himitsu123` で送る |
| `Address already in use` | 別のターミナルで `flask run` が動いたままになっている | そのターミナルで Ctrl+C を押して止める |

### Step 7: git add と git commit でこの Day の終わりを残す（3分）

今日の変更を記録します。先に `git status` で変わったファイルを見ます。

```text
git status
```

```text
On branch main
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   app/models/project.py
	modified:   app/models/user.py

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/forms/project.py
	app/models/task.py
	migrations/versions/2131eae4fbf9_add_project_members.py

no changes added to commit (use "git add" and/or "git commit -a")
```

`modified:` は昨日の記録から書き換えたファイル、`Untracked files:` は今日作った新しいファイルです。`migrations/versions/` の記録ファイルも記録に入れます。記録ファイルが無いと別のパソコンや本番のデータベースに同じ表を作れません。Day 9 で見たとおりです。

```mermaid
flowchart LR
    A["project.py・user.py（書き換え）<br>task.py・forms/project.py・記録ファイル（新しい）"] -->|git add .| B["次の記録に入れるもの"]
    B -->|git commit| C["今日の記録"]
```

```text
git add .
git commit -m "プロジェクトのメンバーと状態・優先度とフォームを足す"
git log --oneline -1
```

```text
[main 96aed70] プロジェクトのメンバーと状態・優先度とフォームを足す
 5 files changed, 165 insertions(+)
 create mode 100644 app/forms/project.py
 create mode 100644 app/models/task.py
 create mode 100644 migrations/versions/2131eae4fbf9_add_project_members.py
96aed70 プロジェクトのメンバーと状態・優先度とフォームを足す
```

`165 insertions(+)` のうち 35 行は `flask db migrate` が書いた記録ファイルの行です。先頭の 7 文字はあなたの画面では違う文字になります。

![git status から git log までの結果](./screenshots/day15/git-commit.png)

#### 確認ポイント

- `git log --oneline -1` に `プロジェクトのメンバーと状態・優先度とフォームを足す` が出る
- `git status` を打ち直すと `nothing to commit, working tree clean` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `5 files changed` ではなく `4 files changed` になる | `flask db migrate` を打たずに commit した | Step 5 をやり直してから `git add .` と `git commit` をもう一度打つ |
| `git status` の一覧に `instance/` が出る | 配布の `.gitignore` を書き換えたか消した | 配布の ZIP から `.gitignore` を `redmine-clone` の直下へ戻す |

## 今日手に入れたもの

プロジェクトにメンバーを何人でも足せるようになりました。プロジェクトからは `members` で、ユーザーからは `member_projects` で相手を読めます。足す・外す・入っているかを調べる 3 つのメソッドもモデルに入りました。

タスクの状態と優先度は `TaskStatus` と `TaskPriority` の一覧から選ぶ形になりました。1 つの値から表に入れる文字・画面の日本語・札の色を引けます。プロジェクトの入力フォームとメンバーを足すフォームもそろいました。明日からの画面は今日の部品を呼ぶ形で作ります。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| 多対多 | 片方の 1 行が相手の何行ともつながり、相手の 1 行もこちらの何行ともつながる関係 |
| 中間テーブル | 多対多の組を 1 行ずつ書く表。今日の `project_members` |
| `db.Table` | クラスを作らずに表の形だけを決める書き方 |
| `secondary` | `relationship` に通る中間テーブルを教える引数 |
| `lazy="subquery"` | 元の行と一緒に相手を全部取り出す読み方。属性はリストになる |
| `lazy="dynamic"` | 属性を読んだときは探し方だけを返す読み方。`.all()` で取り出す |
| Enum | 選べる値を名前つきで固定するクラス。一覧に無い値は `ValueError` になる |
| `@property` | メソッドを `()` 無しの属性のように読ませるデコレーター |
| `SelectField` | 選択肢から選ぶ欄。`choices` に `(送る値, 画面の文字)` の組を並べる |

## 理解チェック

今日書いたコードと出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. `project` の表に `member_id` の列を 1 つ足す形でプロジェクトのメンバーを表せないのはなぜですか。**

A. 1 つの列には人の番号を 1 つしか入れられないからです。メンバーは何人もいるのでプロジェクトと人の組を 1 行ずつ書く中間テーブルを別に作ります。

**Q2. `add_member` の `if user not in self.members:` を消して同じ人を 2 回足してから `commit` すると何が起きますか。**

A. 中間テーブルに同じ組の行を 2 つ書こうとしてデータベースに断られます。`project_id` と `user_id` の組を主キーにしたので同じ組は 1 行しか入りません。

**Q3. `TaskStatus` の `__str__` を消すとテンプレートの `{{ status }}` に何が出ますか。**

A. `done` ではなく `TaskStatus.DONE` が出ます。`str` と `Enum` を継いだ値を `str()` で文字に直すとクラスの名前と値の名前の形になるからです。

## 次回予告

今日の `TaskStatus` と `TaskPriority` はまだどこからも使っていません。明日はタスクの表を作るモデルを書き、状態と優先度の列に今日の Enum をつなぎます。

タスクは 1 つのプロジェクトに属し、担当の人が付きます。今日の多対多とは違う一対多の線がタスクから何本も出ます。

---

## 次に読むもの

- 前の日: [Day 14](./day14_ナビの仕上げ・Projectモデル・gunicorn.md)
- 次の日: [Day 16](./day16_Taskモデル・作成者と担当者・タスクのフォーム.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 15: プロジェクトのメンバー（多対多）、状態・優先度の Enum、プロジェクトのフォーム |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
