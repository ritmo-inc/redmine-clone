# Day 27: 横断検索

Day 26 で、タスクに作業時間を記録できるようになりました。タスクの数が増えると、目当ての 1 件を探す手間も増えます。Day 21 のタスク一覧にもキーワードの欄はあります。ただ、あの欄が探すのはタスクだけで、プロジェクトの名前は探せません。期限の範囲で絞る欄もありません。

今日は `/search/` に検索の画面を作ります。キーワード 1 つで、プロジェクトとタスクをまとめて探せます。状態・優先度・担当者・期限の範囲も組み合わせられます。

## 今日のゴール

Day 27 を終えると、`http://127.0.0.1:5000/search/` に検索の画面が出ます。キーワードの欄に `原稿` と打って「検索」を押すと、タイトルか説明に「原稿」を含むタスクが表で並びます。

![検索画面。キーワードに原稿と入り、下に「2 件見つかりました」とタスク 2 件の表が並ぶ](./screenshots/day27/search-keyword.png)

- [ ] 検索の条件を受け取るフォームクラス `SearchForm` を書く
- [ ] 条件に合うタスクとプロジェクトを探すビュー関数を書く
- [ ] 検索の画面を作り、`search_bp` をアプリに登録する
- [ ] ブラウザで条件を変えて試し、commit・push して本番にも届ける

## なぜこれをやるのか

Day 21 の一覧の絞り込みは「タスクの表を短くする」道具でした。今日の検索は「どこにあるか分からない物を見つける」道具です。探す相手がタスクかプロジェクトかを、使う人が先に決めなくて済みます。

2 つの画面の違いを表にします。

| | Day 21 のタスク一覧 | 今日の検索 |
|---|---|---|
| URL | `/tasks/` | `/search/` |
| 探す相手 | タスク | タスクとプロジェクト |
| 出すタスク | 参加しているプロジェクトの全タスク | 自分が担当者か作成者のタスク |
| 条件 | キーワード・プロジェクト・担当者・状態・優先度 | 左の 5 つと、期限の開始日・終了日 |
| 条件の受け取り方 | `request.args.get` で 1 つずつ | フォームクラス `SearchForm` にまとめて |

出すタスクの範囲が違う点は、今日の画面の決まりです。検索は「自分の仕事」を探す入口なので、自分が担当者か作成者のタスクに絞ります。

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant F as Flask（index）
    participant D as データベース
    B->>F: GET /search/?keyword=原稿
    F->>F: SearchForm(request.args) で条件を読む
    F->>D: タスクを探す（search_tasks）
    F->>D: プロジェクトを探す（search_projects）
    D-->>F: 見つかった行
    F-->>B: 検索画面の HTML
```

検索はデータを書き換えません。だから送り方は GET です。条件が URL の `?` より後ろに残るので、同じ検索をブックマークで開き直せます（Day 21 の絞り込みと同じ理由です）。

### 新しく学ぶ概念

今日は新しい概念を足しません。前の Day までに使った道具を、検索の画面に組み合わせます。

| 使う道具 | 前に使った Day | 今日の使いどころ |
|---------|---------------|-----------------|
| フォームクラス（`FlaskForm`・`SelectField`・`coerce`） | Day 11 | 検索の条件の欄を 1 つのクラスにまとめる |
| クエリ文字列と `request.args` | Day 21 | URL の `?keyword=原稿` をフォームに渡す |
| `filter` を重ねる問い合わせと `ilike` | Day 21 | 入力された条件だけを足していく |
| 表の部品 `task/_table.html` | Day 21 | 見つかったタスクを一覧と同じ表で出す |
| `app.test_request_context` と `login_user` | Day 17 | 画面を作る前に、`flask shell` で検索の関数を試す |

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | 検索フォームを書く | 30分 |
| Step 2 | 検索のビューを書く | 49分 |
| Step 3 | 検索画面を書く | 24分 |
| Step 4 | search_bp を登録する | 9分 |
| Step 5 | flask run で画面を開いて確かめる | 10分 |
| Step 6 | commit・push して Render の自動デプロイを待つ | 5分 |

**合計時間**: 約 127 分です。

表の分は手を動かす時間です。エラーを直す時間として 10 分ほどを足してください。全部で約 137 分になり、2 時間を少し超えます。2 回に分けるなら、Step 2 の確認が終わったところで区切ると、続きを始めやすくなります。

### Step 1: 検索フォームを書く（30分）

検索の条件を受け取るフォームクラス `SearchForm` を書きます。条件は 7 つあります。欄ごとに「空でもよい」「数に直す」「日付に直す」といった決まりが要ります。決まりをクラスに書いておけば、Step 2 のビュー関数は `form.keyword.data` のように、直し終わった値を読むだけで済みます。

`app/forms` の中に `search.py` を新しく作ります。

```text
app/
└── forms/
    ├── comment.py
    ├── project.py
    ├── search.py         ← 今日作る
    ├── task.py
    ├── time_tracking.py
    └── user.py
```

66 行あるので、4 つのコードに分けて書きます。

#### キーワードとプロジェクトの欄

```python
# filepath: app/forms/search.py
# -*- coding: utf-8 -*-

from flask_wtf import FlaskForm
from wtforms import DateField, SelectField, StringField
from wtforms.validators import Length, Optional


class SearchForm(FlaskForm):

    # キーワード検索
    keyword = StringField(
        "キーワード",
        validators=[Optional(), Length(max=100)],
        render_kw={"placeholder": "タスク名、説明で検索...", "class": "form-control"},
    )

    # プロジェクトフィルター
    project_id = SelectField(
        "プロジェクト",
        coerce=int,
        validators=[Optional()],
        render_kw={"class": "form-select"},
    )
```

1 行目の `# -*- coding: utf-8 -*-` は「このファイルは UTF-8 の文字で書いてある」という宣言です。今の Python は宣言が無くても UTF-8 として読みます。打たなくても動きは変わりませんが、Step 2 のファイルの頭とそろえて書きます。

| 書き方 | 意味 |
|--------|------|
| `Optional()` | 空なら、ほかの決まりを確かめずに通す。検索の条件はどれも空でよい |
| `Length(max=100)` | 101 文字以上ならエラーにする |
| `coerce=int` | 届いた文字の `"3"` を数の `3` に直してから `data` に入れる（Day 11） |

`project_id` には `choices`（選択肢）を書いていません。プロジェクトの一覧は、ログインした人によって変わるからです。選択肢は Step 2 のビュー関数が、開いた人に合わせて詰めます。

#### 状態の欄

`project_id` の下に足します。

```python
# filepath: app/forms/search.py
# ◆ SearchForm.project_id の後に追加
    # ステータスフィルター
    status = SelectField(
        "ステータス",
        choices=[
            ("all", "すべて"),
            ("todo", "📋 未対応"),
            ("in_progress", "🔄 進行中"),
            ("done", "✅ 完了"),
        ],
        default="all",
        render_kw={"class": "form-select"},
    )
```

`# ◆ SearchForm.project_id の後に追加` は「`class SearchForm` の中の `project_id` の下に、このコードを足す」という印です。印の行は打ちません。

状態の選択肢は、誰が開いても同じです。だからクラスの中に直接書きます。1 つ目の `"all"` は「状態で絞らない」の印です。`default="all"` で、開いたときに選ばれている値を `"all"` にしています。`📋` のような絵文字も、選択欄の文字としてそのまま出ます。

#### 優先度の欄

`status` の下に足します。

```python
# filepath: app/forms/search.py
# ◆ SearchForm.status の後に追加
    # 優先度フィルター
    priority = SelectField(
        "優先度",
        choices=[
            ("all", "すべて"),
            ("3", "🔴 高い"),
            ("2", "🟡 普通"),
            ("1", "🟢 低い"),
        ],
        default="all",
        render_kw={"class": "form-select"},
    )
```

優先度の値は `"3"` のように文字で書きます。`"all"` と同じ選択欄に並べるので、`coerce=int` で数に直すことはできません（`"all"` は数に直せないからです）。数に直すのは、Step 2 で `"all"` でないと分かった後です。

#### 担当者と期限の欄

`priority` の下に足します。

```python
# filepath: app/forms/search.py
# ◆ SearchForm.priority の後に追加
    # 担当者フィルター
    assigned_to = SelectField(
        "担当者",
        coerce=int,
        validators=[Optional()],
        render_kw={"class": "form-select"},
    )

    # 期間フィルター
    date_from = DateField(
        "期限：開始日", validators=[Optional()], render_kw={"class": "form-control"}
    )

    date_to = DateField(
        "期限：終了日", validators=[Optional()], render_kw={"class": "form-control"}
    )
```

`assigned_to` は `project_id` と同じく、選択肢を Step 2 で詰めます。

`DateField` は日付を受け取る欄です（Day 16 のタスクの期限と同じ部品です）。届いた文字の `2026-11-15` を、Python の日付 `datetime.date(2026, 11, 15)` に直して `data` に入れます。日付として読めない文字なら `data` は `None` です。

```mermaid
flowchart LR
    A["URL の ?date_from=2026-11-15"] -->|DateField| B["form.date_from.data<br>date(2026, 11, 15)"]
    C["URL の ?project_id=1"] -->|coerce=int| D["form.project_id.data<br>1（数）"]
    E["URL の ?status=todo"] -->|そのまま| F["form.status.data<br>'todo'（文字）"]
```

#### 確認方法

検索の画面はまだ無いので、`flask shell` でフォームが URL の値をどう読むかを試します。`poetry run flask shell` を打ち、`>>>` の後ろを 1 行ずつ打ちます。

```text
>>> from flask import request
>>> from app.forms.search import SearchForm
>>> ctx = app.test_request_context("/search/?keyword=原稿&status=todo&date_from=2026-11-15&date_to=abc")
>>> ctx.push()
>>> request.args
ImmutableMultiDict([('keyword', '原稿'), ('status', 'todo'), ('date_from', '2026-11-15'), ('date_to', 'abc')])
>>> form = SearchForm()
>>> form.keyword.data, form.status.data, form.date_from.data
(None, 'all', None)
>>> form = SearchForm(request.args)
>>> form.keyword.data, form.status.data, form.date_from.data
('原稿', 'todo', datetime.date(2026, 11, 15))
>>> form.date_to.data is None
True
>>> ctx.pop()
>>> exit()
```

`app.test_request_context(…)` と `ctx.push()` は、その URL をブラウザで開いたときと同じ状態を作る書き方です（Day 17）。`request.args` に、URL の `?` より後ろの 4 つの値が入りました。

今日の要になる結果がここで出ています。`SearchForm()` と引数なしで作ると、URL に `keyword=原稿` があるのに `keyword` は `None` です。`FlaskForm` が送られてきた値を自分で読むのは、POST のように本文で値が届く送り方のときだけです。GET の値は URL の側にあるので、読ませるには `SearchForm(request.args)` と手で渡します。

渡した後は、7 つの欄が全部埋まりました。`status` は文字の `'todo'`、`date_from` は日付に直っています。`date_to` の `abc` は日付として読めないので `None` になりました。おかしな値が届いてもエラーで止まらず、「その条件は無し」として扱われます。

#### 確認ポイント

- `SearchForm()` では `(None, 'all', None)` が出る
- `SearchForm(request.args)` では `('原稿', 'todo', datetime.date(2026, 11, 15))` が出る
- `form.date_to.data is None` が `True` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ModuleNotFoundError: No module named 'app.forms.search'` | ファイルの名前か場所が違う | `app/forms/search.py` の場所と名前に直し、`flask shell` を開き直す |
| `IndentationError: unexpected indent` | 足したコードの前の空白が、`project_id` の行とそろっていない | `status`・`priority`・`assigned_to` の行の前を、`project_id` と同じ 4 つの空白にそろえる |
| `RuntimeError: Working outside of request context.` | `ctx.push()` を打つ前に `SearchForm()` を打った | `ctx = app.test_request_context(…)` と `ctx.push()` を打ってから作り直す |

### Step 2: 検索のビューを書く（49分）

`/search/` を開いたときに動くビュー関数と、検索の本体の関数を書きます。関数は 4 つに分けます。

| 関数 | 役目 |
|------|------|
| `index` | URL の条件をフォームに入れ、条件があれば検索して画面に渡す |
| `setup_form_choices` | プロジェクトと担当者の選択肢を、開いた人に合わせて詰める |
| `search_tasks` | 条件に合うタスクを探す |
| `search_projects` | キーワードに合うプロジェクトを探す |

`app/routes` の中に `search.py` を新しく作ります。

```text
app/
└── routes/
    ├── comment.py
    ├── main.py
    ├── project.py
    ├── search.py   ← 今日作る
    ├── task.py
    └── user.py
```

#### ファイルの頭と search_bp

```python
# filepath: app/routes/search.py
# -*- coding: utf-8 -*-

from datetime import timedelta

from flask import Blueprint, render_template, request
from flask_login import current_user, login_required
from sqlalchemy import or_

from app import db
from app.forms.search import SearchForm
from app.models.project import Project
from app.models.task import Task
from app.routes.task import _accessible_projects

search_bp = Blueprint("search", __name__, url_prefix="/search")
```

`search_bp` は検索の URL をまとめる Blueprint（URL のまとまり）です。`url_prefix="/search"` なので、この後の `@search_bp.route("/")` は `/search/` になります。

`from sqlalchemy import or_` の `or_` は「どれか 1 つに合う」の条件を作る関数です。Day 21 で書いた `db.or_` と同じ物で、`db.` を付けずに呼べるよう名前を直接読み込んでいます。

`_accessible_projects` は Day 19 に `app/routes/task.py` で書いた関数です。管理者なら全部のプロジェクト、それ以外の人なら参加しているプロジェクトを返します。同じ決まりを 2 か所に書かないよう、タスクの側の関数を読み込んで使います。

#### 入口のビュー関数 index

まず前半を書きます。`search_bp = …` の行の下に、空行を 2 行あけて足します。

```python
# filepath: app/routes/search.py
# ◆ ファイル全体を置き換え
# ...
search_bp = Blueprint("search", __name__, url_prefix="/search")


@search_bp.route("/")
@login_required
def index():
    # FlaskForm は GET では URL の値を読まないので、request.args を渡して全部の欄に入れる
    form = SearchForm(request.args)
    # 空白だけのキーワードは条件なしとして扱う
    form.keyword.data = (form.keyword.data or "").strip()

    # フォーム選択肢の設定
    setup_form_choices(form)

    # 検索結果
    tasks = []
    projects = []
    total_count = 0
```

`# ◆ ファイル全体を置き換え` は「ファイルの 1 行目から最後の行までをこのとおりにする」という印です（Day 7）。先頭の `# ...` は「ここまでの行は今のまま」という意味で、import の行と `search_bp` の行はそのまま残ります。印の行と `# ...` の行は打ちません。

`SearchForm(request.args)` は、Step 1 の `flask shell` で確かめた書き方です。

次の行の `(form.keyword.data or "")` は、キーワードが `None` なら空の文字 `""` に置き換えます。`None` には `.strip()` が使えないからです。`.strip()` は前後の空白を取り除きます。空白だけを打って検索しても、空の文字になって「キーワードは無し」と扱われます。

`tasks`・`projects`・`total_count` は、何も探さなかったときの値です。条件が 1 つも無いとき（検索の画面を開いた直後）は、この空の値のまま画面に渡ります。

#### 条件があるときだけ探す

`total_count = 0` の下に、探す処理と、画面を返す `return` を足します。

```python
# filepath: app/routes/search.py
# ◆ index を置き換え
# ...
    total_count = 0

    # 検索条件が指定されている場合は検索実行
    if (
        form.keyword.data
        or form.project_id.data
        or form.status.data != "all"
        or form.priority.data != "all"
        or form.assigned_to.data
        or form.date_from.data
        or form.date_to.data
    ):
        # タスク検索
        tasks = search_tasks(form)

    return render_template(
        "search/index.html",
        form=form,
        tasks=tasks,
        projects=projects,
        total_count=total_count,
    )
```

`# ◆ index を置き換え` は「`index` の中身を、このコードで置き換える」という印です。先頭の `# ...` は「ここまでの行はそのまま」という意味です。`total_count = 0` は今ある行で、足す場所の目印です。印の行と `# ...` の行は打ちません。

`return render_template(…)` は、検索の画面のテンプレートに 4 つの値を渡します。テンプレートは Step 3 で作ります。

`if (` から `):` までは、7 つの条件を `or` でつないだ 1 つの条件です。長いので `( )` で囲んで行を分けています。どれか 1 つでも入っていれば中に進みます。

| 条件 | 入っていると言えるとき |
|------|----------------------|
| `form.keyword.data` | 空の文字でない |
| `form.project_id.data` | `0`（すべてのプロジェクト）でも `None` でもない |
| `form.status.data != "all"` | 「すべて」以外を選んだ |
| `form.date_from.data` | 日付として読めた |

どれも入っていないのに検索すると、自分のタスクが全部並んでしまいます。それは検索の結果ではなく、ただの一覧です。だから条件が無いときは探さずに、空の結果を渡します。

続けて、プロジェクトを探す行と件数の行を足します。

```python
# filepath: app/routes/search.py
# ◆ index を置き換え
# ...
        tasks = search_tasks(form)

        # プロジェクト検索（キーワードがある場合のみ）
        if form.keyword.data:
            projects = search_projects(form.keyword.data)

        total_count = len(tasks) + len(projects)

    return render_template(
# ...
```

プロジェクトを探すのは、キーワードがあるときだけです。プロジェクトには担当者も期限も無いので、状態や期限で絞った検索にプロジェクトを混ぜても意味がありません。`total_count` はタスクとプロジェクトの件数の合計で、画面の「何件見つかりました」に使います。

```mermaid
flowchart TD
    A["GET /search/?…"] --> B["form = SearchForm(request.args)"]
    B --> C["setup_form_choices(form)"]
    C --> D{"条件が 1 つでもある?"}
    D -->|無い| G["空の結果で画面を出す"]
    D -->|ある| E["tasks = search_tasks(form)"]
    E --> F{"キーワードがある?"}
    F -->|ある| H["projects = search_projects(…)"]
    F -->|無い| I["total_count を数える"]
    H --> I
    I --> J["結果を渡して画面を出す"]
```

#### 選択肢を詰める setup_form_choices

`index` の下に足します。

```python
# filepath: app/routes/search.py
# ◆ index の後に追加
def setup_form_choices(form):
    projects = sorted(_accessible_projects(), key=lambda p: p.name)
    form.project_id.choices = [(0, "すべてのプロジェクト")] + [
        (p.id, p.name) for p in projects
    ]

    members = {member.id: member for p in projects for member in p.members}
    users = sorted(members.values(), key=lambda u: u.display_name or u.name)
    form.assigned_to.choices = [(0, "すべての担当者")] + [
        (u.id, u.display_name or u.name) for u in users
    ]
```

1 行目は、使えるプロジェクトを名前の順に並べます。`sorted(…, key=lambda p: p.name)` は「`p.name` の順に並べ替える」書き方です（Day 19 のコメントの並べ替えと同じ形です）。

選択肢の先頭は `(0, "すべてのプロジェクト")` です。値の `0` は `index` の `if` で「入っていない」と扱われるので、選んでもプロジェクトで絞りません。

担当者の選択肢は、使えるプロジェクトのメンバーを全部集めて作ります。`{member.id: member for … }` は辞書を 1 行で作る内包表記（Day 7 のリストの内包表記の辞書版）です。2 つのプロジェクトに同じ人がいても、鍵の `member.id` が同じなので 1 人にまとまります。`display_name or u.name` は、表示名があれば表示名、無ければユーザー名を使います。

#### タスクを探す search_tasks

まず「自分のタスク」と「キーワード」の 2 つの条件を書きます。`setup_form_choices` の下に足します。

```python
# filepath: app/routes/search.py
# ◆ setup_form_choices の後に追加
def search_tasks(form):
    query = db.select(Task)

    # 自分が関わるタスクのみ
    query = query.filter(
        or_(Task.assignee_id == current_user.id, Task.created_by == current_user.id)
    )

    # キーワード検索
    if form.keyword.data:
        keyword = f"%{form.keyword.data}%"
        query = query.filter(
            or_(Task.title.ilike(keyword), Task.description.ilike(keyword))
        )

    query = query.order_by(Task.updated_at.desc()).limit(100)
    return db.session.execute(query).scalars().all()
```

形は Day 21 の一覧と同じです。`db.select(Task)` で問い合わせを作り、条件があるたびに `query = query.filter(…)` で足していきます。`filter` を重ねると、条件は AND（全部に合う）でつながります。

| 条件 | 意味 |
|------|------|
| `or_(Task.assignee_id == …, Task.created_by == …)` | 担当者か作成者が自分。自分の仕事だけを探す |
| `Task.title.ilike(keyword)` | タイトルが `%原稿%` の形に合う。`%` は「何文字でもよい」の印 |
| `or_(…title…, …description…)` | タイトルか説明のどちらかに合う |

`ilike` は英字の大文字と小文字を区別しません（Day 21）。本番の PostgreSQL では、`like` にすると `write` で `Write report` が見つからなくなります。手元の SQLite はどちらでも見つかるので、手元で試しても差は見えません。だから最初から `ilike` で書きます。

最後の行の `order_by(Task.updated_at.desc())` は、書き換えた日時の新しい順に並べます。`limit(100)` は「最大 100 件まで」です。キーワードが 1 文字だと、たくさんのタスクが当たることがあります。画面に何千行も並べないよう、上限を決めておきます。

#### 選択欄の条件を足す

`search_tasks` の中に、プロジェクト・状態・優先度・担当者の 4 つの条件を足します。

```python
# filepath: app/routes/search.py
# ◆ search_tasks を置き換え
# ...
            or_(Task.title.ilike(keyword), Task.description.ilike(keyword))
        )

    # プロジェクトフィルター
    if form.project_id.data:
        query = query.filter(Task.project_id == form.project_id.data)

    # ステータスフィルター
    if form.status.data and form.status.data != "all":
        query = query.filter(Task.status == form.status.data)

    # 優先度フィルター
    if form.priority.data and form.priority.data != "all":
        query = query.filter(Task.priority == int(form.priority.data))

    # 担当者フィルター
    if form.assigned_to.data:
        query = query.filter(Task.assignee_id == form.assigned_to.data)

    query = query.order_by(Task.updated_at.desc()).limit(100)
# ...
```

キーワードの条件の閉じ括弧 `)` と `query = query.order_by(` の行の間に、4 つの `if` を入れます。

どの `if` も、「すべて」を選んだときは中に進みません。プロジェクトと担当者は `0`、状態と優先度は `"all"` が「すべて」です。

状態は `form.status.data` の文字の `"todo"` のまま比べます。`TaskStatus` は `str` も継いでいるので、`TaskStatus.TODO` と文字の `"todo"` は同じものとして比べられます（Day 15）。だから `TaskStatus("todo")` に直さなくても当たります。優先度の列は数なので、`int(…)` で文字の `"3"` を数の `3` に直してから比べます。

#### 期限の条件を足す

最後に、期限の開始日と終了日の条件を足します。

```python
# filepath: app/routes/search.py
# ◆ search_tasks を置き換え
# ...
        query = query.filter(Task.assignee_id == form.assigned_to.data)

    # 期限フィルター
    if form.date_from.data:
        query = query.filter(Task.due_date >= form.date_from.data)
    if form.date_to.data:
        # due_date は日時なので、終了日の 00:00 より後も含めるよう翌日の 0 時より前で比べる
        query = query.filter(Task.due_date < form.date_to.data + timedelta(days=1))

    query = query.order_by(Task.updated_at.desc()).limit(100)
# ...
```

開始日は「期限が開始日より後か同じ」の `>=` です。終了日は少し工夫しています。

タスクの `due_date` は日付だけでなく時刻も持つ「日時」の列です（Day 16）。期限が `11月20日 15:00` のタスクを、終了日 `11月20日` で探す場面を考えます。

| 比べ方 | 比べる相手 | `11/20 15:00` のタスク |
|-------|-----------|----------------------|
| `due_date <= 終了日` | `11/20 00:00` | 15:00 は 00:00 より後なので外れる |
| `due_date < 終了日 + 1日` | `11/21 00:00` | 15:00 は 21 日の 00:00 より前なので入る |

「11 月 20 日まで」と言われたら、20 日の夜まで含めるのがふつうの感覚です。そこで終了日に `timedelta(days=1)`（1 日の長さ。Day 26）を足し、翌日の 0 時より前で比べます。

#### プロジェクトを探す search_projects

`search_tasks` の下に足します。

```python
# filepath: app/routes/search.py
# ◆ search_tasks の後に追加
def search_projects(keyword):
    pattern = f"%{keyword}%"
    project_ids = [p.id for p in _accessible_projects()]
    query = (
        db.select(Project)
        .filter(
            Project.id.in_(project_ids),
            or_(Project.name.ilike(pattern), Project.description.ilike(pattern)),
        )
        .order_by(Project.updated_at.desc())
        .limit(10)
    )
    return db.session.execute(query).scalars().all()
```

`Project.id.in_(project_ids)` は「番号がこのリストのどれか」の条件です（Day 21）。使えるプロジェクトの中からだけ探すので、参加していないプロジェクトの名前は検索にも出ません。`filter` に 2 つの条件を `,` で並べると、AND でつながります。

#### 確認方法

検索の画面はまだ無いので、`flask shell` で `search_tasks` と `search_projects` を呼びます。`current_user` を使う関数なので、Day 17 と同じく `login_user` でログインした状態を作ってから呼びます。`poetry run flask shell` を打ち、`>>>` の後ろを 1 行ずつ打ちます。

```text
>>> from flask import request
>>> from flask_login import login_user
>>> from app.forms.search import SearchForm
>>> from app.models.user import User
>>> from app.routes.search import search_projects, search_tasks
>>> hanako = db.session.execute(db.select(User).filter_by(email="hanako@example.com")).scalar_one()
>>> ctx = app.test_request_context("/search/?keyword=原稿")
>>> ctx.push()
>>> login_user(hanako)
True
>>> [t.title for t in search_tasks(SearchForm(request.args))]
['表紙の写真を選ぶ', '11月号の原稿を書く']
>>> [p.name for p in search_projects("社内")]
['社内報']
>>> ctx.pop()
```

`hanako@example.com` は、自分がログインに使っているメールアドレスに置き換えます。

キーワード `原稿` で 2 件のタスクが見つかりました。`11月号の原稿を書く` はタイトルに、`表紙の写真を選ぶ` は説明（`春の原稿と並べて選ぶ`）に「原稿」を含みます。並びは書き換えた日時の新しい順なので、あなたの画面では逆のこともあります。

続けて、期限の開始日だけで探します。

```text
>>> ctx = app.test_request_context("/search/?date_from=2026-11-15")
>>> ctx.push()
>>> login_user(hanako)
True
>>> [(t.title, t.due_date) for t in search_tasks(SearchForm(request.args))]
[('印刷所に入稿する', datetime.datetime(2026, 11, 20, 0, 0))]
>>> ctx.pop()
>>> exit()
```

期限が 11 月 15 日より後のタスクだけが残りました。あなたのタスクの期限は、作ったときに選んだ日付です。`2026-11-15` の所を、自分のタスクの期限の前後の日付に変えて試します。

#### 確認ポイント

- キーワード `原稿` で、タイトルか説明に「原稿」を含むタスクが並ぶ
- `search_projects("社内")` で、名前に「社内」を含むプロジェクトが返る
- `date_from` を付けると、期限がその日より前のタスクが外れる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ImportError: cannot import name 'search_tasks' from 'app.routes.search'` | `def search_tasks` の綴りが違うか、ファイルを保存していない | 綴りを見比べて保存し、`flask shell` を開き直す |
| `AttributeError: 'NoneType' object has no attribute 'id'` | `login_user(hanako)` を打つ前に `search_tasks` を呼んだ | `ctx.push()` の後に `login_user(hanako)` を打ってから呼び直す |
| `NameError: name 'timedelta' is not defined` | ファイルの頭の `from datetime import timedelta` が抜けた | 最初のコードの 3 行目を見直す |
| `sqlalchemy.exc.NoResultFound: No row was found when one was required` | そのメールアドレスのユーザーがいない | 自分がログインに使っているメールアドレスに置き換える |

### Step 3: 検索画面を書く（24分）

条件の欄と結果を出す画面を作ります。上に条件の欄を並べ、下にプロジェクトとタスクの結果を出します。

`app/templates` の中に `search` フォルダを作り、その中に `index.html` を作ります。

```text
app/
└── templates/
    ├── search/
    │   └── index.html   ← 今日作る
    └── task/
        └── _table.html  （Day 21 で作った表の部品）
```

#### 条件の欄

まず条件の欄だけを書きます。

```jinja
{# filepath: app/templates/search/index.html #}
{% extends "base.html" %} {% block title %}検索{% endblock %}
{% block content %}
<div class="container mt-4">
  <h1 class="h3 mb-3">検索</h1>
  <form method="GET" action="{{ url_for('search.index') }}" class="row g-2 mb-4">
    {% for field in [form.keyword, form.project_id, form.status, form.priority,
    form.assigned_to, form.date_from, form.date_to] %}
    <div class="col-md-3">
      {{ field.label(class="form-label") }}
      {{ field(class="form-select" if field.type == "SelectField" else "form-control") }}
    </div>
    {% endfor %}
    <div class="col-md-3 d-flex align-items-end gap-2">
      <button type="submit" class="btn btn-primary">検索</button>
      <a href="{{ url_for('search.index') }}" class="btn btn-outline-secondary">リセット</a>
    </div>
  </form>
</div>
{% endblock %}
```

`<form method="GET">` なので、「検索」を押すと欄の名前と値が `?keyword=原稿&status=all…` の形で URL に付きます。それを Step 2 の `SearchForm(request.args)` が読みます。

`{% for field in [ … ] %}` は、7 つの欄を同じ形で 1 つずつ出す書き方です（Day 18 のプロジェクトのフォームと同じ形です）。リストが長いので、2 行に分けて書いています。Jinja の `{% %}` の中は改行してもかまいません。

`field.type` は欄の種類の名前です。選択欄（`SelectField`）なら `form-select`、それ以外なら `form-control` のクラスを付けて、Bootstrap の見た目をそろえます。

「リセット」は `/search/` へのただのリンクです。`?` より後ろが無い URL を開き直すので、全部の欄が空に戻ります。

#### 結果のタスクの表

`</form>` の下に、件数とタスクの表を足します。

```jinja
{# filepath: app/templates/search/index.html #}
{# ◆ block content を置き換え #}
{# ... #}
  </form>

  {% if total_count > 0 %}
  <p><strong>{{ total_count }}</strong> 件見つかりました</p>
  {% if tasks %}
  <h2 class="h5">タスク（{{ tasks|length }}件）</h2>
  {% with selectable = false %}{% include "task/_table.html" %}{% endwith %}
  {% endif %}
  {% elif request.args %}
  <p class="text-muted">検索結果が見つかりませんでした。条件を変えてもう一度お試しください。</p>
  {% endif %}
</div>
{% endblock %}
```

`{# ◆ block content を置き換え #}` は「`{% block content %}` から `{% endblock %}` までを、このコードで置き換える」という印です。`{# ... #}` は「ここまでの行はそのまま」という意味です。印の行と `{# ... #}` の行は打ちません。

結果の出し方は 3 通りです。

| 状態 | `total_count` | `request.args` | 画面 |
|------|--------------|----------------|------|
| 検索の画面を開いた直後 | `0` | 空 | 条件の欄だけ |
| 探して見つかった | 1 以上 | 条件あり | 「何件見つかりました」と結果 |
| 探して見つからなかった | `0` | 条件あり | 「検索結果が見つかりませんでした。」 |

`{% elif request.args %}` の `elif` は「上の `if` に当てはまらず、こちらには当てはまるとき」です（Python の `elif` と同じ意味です。Day 20）。開いた直後は URL に `?` より後ろが無いので、`request.args` は空です。だから「見つかりませんでした」は出しません。まだ何も探していない人に「見つからない」と言わないための分け方です。

タスクの表は、Day 21 で作った部品 `task/_table.html` を読み込みます。`selectable = false` なので、一括完了のチェックボックスの列は出ません。検索の画面には一括完了のボタンが無いからです。

#### 結果のプロジェクトの一覧

件数の行と、タスクの表の間に、プロジェクトの一覧を足します。

```jinja
{# filepath: app/templates/search/index.html #}
{# ◆ block content を置き換え #}
{# ... #}
  <p><strong>{{ total_count }}</strong> 件見つかりました</p>
  {% if projects %}
  <h2 class="h5">プロジェクト（{{ projects|length }}件）</h2>
  <ul>
    {% for project in projects %}
    <li>
      <a href="{{ url_for('project.detail', project_id=project.id) }}">{{ project.name }}</a>
      <small class="text-muted">{{ project.tasks|length }} タスク ／ {{ project.progress }}% 完了</small>
    </li>
    {% endfor %}
  </ul>
  {% endif %}
  {% if tasks %}
{# ... #}
```

`件見つかりました` の行と `{% if tasks %}` の行は今ある行で、足す場所の目印です。その間に `{% if projects %}` から `{% endif %}` までの 11 行を入れます。

プロジェクトの名前は詳細画面へのリンクにします。横の小さな文字は、タスクの数と `progress`（Day 16 で書いた、完了したタスクの割合）です。

#### 確認方法

`search_bp` はまだアプリに登録していないので、画面は Step 4 で開きます。ここではテンプレートの書き間違いが無いかを `flask shell` で確かめます。

```text
>>> app.jinja_env.get_template("search/index.html")
<Template 'search/index.html'>
>>> exit()
```

`app.jinja_env.get_template(…)` は、テンプレートを読んで組み立てる命令です。`{% if %}` と `{% endif %}` の数が合わないような書き間違いがあれば、ここでエラーになります。`<Template 'search/index.html'>` が出れば、Jinja として読める形になっています。

#### 確認ポイント

- `get_template("search/index.html")` で `<Template 'search/index.html'>` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateNotFound: search/index.html` | `search` フォルダを `templates` の外に作った。またはファイル名が違う | `app/templates/search/index.html` の場所と名前に直す |
| `jinja2.exceptions.TemplateSyntaxError: Unexpected end of template` | `{% endif %}` か `{% endfor %}` が足りない | 3 つのコードと見比べて、`{% if %}` と `{% for %}` の数だけ閉じる行があるか数える |
| `jinja2.exceptions.TemplateSyntaxError: Encountered unknown tag 'endblock'.` | `{% endwith %}` が抜けた | `{% include "task/_table.html" %}` の後ろに `{% endwith %}` を足す |

### Step 4: search_bp を登録する（9分）

Step 2 で作った `search_bp` を、`create_app` でアプリに登録します。登録しないと、`/search/` を開いても Flask はその URL を知りません。

```python
# filepath: app/__init__.py
# ◆ create_app を置き換え
# ...
    from app.routes.project import project_bp
    from app.routes.search import search_bp
    from app.routes.task import task_bp
# ...
    app.register_blueprint(task_bp)
    app.register_blueprint(search_bp)

    return app
```

足すのは 2 行です。`from app.routes.project import project_bp` の下に `search_bp` を読み込む行を、`app.register_blueprint(task_bp)` の下に登録の行を足します。読み込みの行は、ほかの Blueprint の行と同じくアルファベット順に並べています。

#### 確認方法

```text
poetry run flask routes
```

並んだ行の中に、次の 1 行があります。

```text
search.index               GET        /search/
```

`search.index` は「`search_bp` の `index` 関数」の名前です。`/search/` の URL に GET で届くと、この関数が動きます。

続けて画面を開きます。

```text
poetry run flask run --debug
```

ログインして、アドレス欄に `http://127.0.0.1:5000/search/` と打って開きます。ナビにはまだ検索のリンクが無いので、URL を直接打ちます。

![検索画面。キーワード・プロジェクト・ステータス・優先度・担当者・期限の開始日と終了日の欄と、検索・リセットのボタンが並ぶ](./screenshots/day27/search-form.png)

見出し「検索」の下に 7 つの欄と 2 つのボタンが並びます。まだ何も探していないので、結果は出ません。

プロジェクトの選択欄を開くと、`すべてのプロジェクト` の下にプロジェクトの名前が並びます。担当者の選択欄には、プロジェクトのメンバーが並びます。Step 2 の `setup_form_choices` が詰めた選択肢です。期限の欄の表示（`年/月/日` や `mm/dd/yyyy`）は、ブラウザによって違います。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- `flask routes` に `search.index` と `/search/` の行が出る
- `/search/` を開くと、7 つの欄と「検索」「リセット」のボタンが出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `/search/` を開くと「ページが見つかりません」 | `app.register_blueprint(search_bp)` の行が無いか、保存していない | 足した 2 行を見直して保存し、`flask run` を起動し直す |
| `NameError: name 'search_bp' is not defined` | 登録の行は足したが、読み込みの行が無い | `from app.routes.search import search_bp` を `from app.routes.project` の下に足す |
| プロジェクトか担当者の選択欄が空で、何も選べない | Step 2 の `setup_form_choices` の `choices` の行が抜けた | `form.project_id.choices` と `form.assigned_to.choices` の 2 か所を見直す |

### Step 5: flask run で画面を開いて確かめる（10分）

条件を変えながら、検索が正しく絞り込むかを試します。

```text
poetry run flask run --debug
```

ログインして `http://127.0.0.1:5000/search/` を開きます。

#### キーワードで探す

キーワードの欄に `原稿` と打ち、「検索」を押します。この Day の最初の「今日のゴール」の画像と同じ画面になります。`2 件見つかりました` の下に、タイトルか説明に「原稿」を含むタスクが並びます。

アドレス欄の URL は、次のように変わります。

```text
http://127.0.0.1:5000/search/?keyword=原稿&project_id=0&status=all&priority=all&assigned_to=0&date_from=&date_to=
```

7 つの欄が全部 URL に付いています。選択欄は「すべて」の値（`0` や `all`）、空の欄は `=` の後ろが空です。Step 2 の `if` は、この形を全部「条件なし」と読みます。

次にキーワードを `社内` に変えて「検索」を押します。`プロジェクト（1件）` の見出しの下に、プロジェクトの名前が出ます。プロジェクトの名前を押すと、プロジェクトの詳細画面に移ります。

#### 期限で探す

「リセット」を押して欄を空に戻し、期限の開始日に、自分のタスクの期限より後の日付を選んで「検索」を押します。

![期限の開始日だけで探した結果。1 件見つかりましたの下に、期限が開始日より後のタスク 1 件だけが並ぶ](./screenshots/day27/search-date.png)

画像は開始日を `2026/11/15` にした結果です。期限が 11 月 20 日のタスクだけが残り、期限が 11 月 10 日・12 日のタスクは外れました。キーワードを空にしても、日付だけで検索が走ります。

#### 見つからないとき

キーワードに、どのタスクにも無い言葉（たとえば `広告`）を打って「検索」を押します。結果の代わりに `検索結果が見つかりませんでした。条件を変えてもう一度お試しください。` が出ます。

![検索画面。キーワードに広告と入り、下に「検索結果が見つかりませんでした」の文が出る](./screenshots/day27/search-none.png)

#### 別のユーザーで探す

ナビの「ログアウト」を押し、taro でログインし直します。アドレス欄に `http://127.0.0.1:5000/search/?keyword=原稿` と打って開きます。

![taro でログインして原稿を検索した結果。1 件見つかりましたの下に、taro が担当者の表紙の写真を選ぶだけが並ぶ](./screenshots/day27/search-taro.png)

hanako では 2 件だったのに、taro では `表紙の写真を選ぶ` の 1 件だけです。`11月号の原稿を書く` は、担当者も作成者も taro ではありません。`search_tasks` の最初の条件が、自分の仕事でないタスクを外しました。確かめたら Ctrl+C で止めます。

ターミナルには、検索のたびに次のような行が増えます。

```text
127.0.0.1 - - [02/Nov/2026 12:23:29] "GET /search/?keyword=原稿&project_id=0&status=all&priority=all&assigned_to=0&date_from=&date_to= HTTP/1.1" 200 -
```

検索は GET なので、Day 26 のボタンのような `POST` と `302` の行はありません。1 回の検索は 1 本の GET で終わります。

#### 確認ポイント

- キーワード `原稿` で、タイトルか説明に「原稿」を含むタスクが並ぶ
- キーワード `社内` で、`プロジェクト（1件）` の見出しとプロジェクトのリンクが出る
- 期限の開始日だけで探すと、期限がその日より前のタスクが外れる
- どれにも無い言葉では「検索結果が見つかりませんでした。」が出る
- taro で探すと、taro が担当者か作成者のタスクだけが出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| 何を打っても「検索結果が見つかりませんでした。」 | `index` の最初の行が `SearchForm()` になっていて、URL の値がフォームに入っていない | `form = SearchForm(request.args)` に直す（Step 1 の確認方法と同じ理由です） |
| 期限で探しても絞られない | `index` の `if (` の中に `form.date_from.data` か `form.date_to.data` が無い | Step 2 の 2 つ目のコードの `if (` の 7 行を見直す |
| プロジェクトの横が `4 タスク ／ % 完了` のように、`%` の前が空になる | テンプレートの `project.progress` の綴りが違う。Jinja は無い名前を空の文字として出し、エラーにしない | Step 3 の 3 つ目のコードと見比べて直す |

### Step 6: commit・push して Render の自動デプロイを待つ（5分）

今日の変更を記録して GitHub に送ります。送ると Render が新しいコードで本番を作り直します。

```text
git status
```

```text
On branch main
Your branch is up to date with 'origin/main'.

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   app/__init__.py

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/forms/search.py
	app/routes/search.py
	app/templates/search/

no changes added to commit (use "git add" and/or "git commit -a")
```

`app/__init__.py` が `modified`、新しく作った 2 つのファイルと 1 つのフォルダが `Untracked files` に並びます。`app/templates/search/` は、中の `index.html` ごとフォルダ単位で出ています。

```text
git add .
git commit -m "横断検索"
git push
```

```text
[main 0217035] 横断検索
 4 files changed, 237 insertions(+)
 create mode 100644 app/forms/search.py
 create mode 100644 app/routes/search.py
 create mode 100644 app/templates/search/index.html
```

`[main` の後ろの 7 文字は、あなたの画面では違う文字になります。`git push` の最後には `main -> main` で終わる行が出ます。

```mermaid
flowchart LR
    A["git push"] --> B["GitHub の main"]
    B -->|autoDeploy: true| C["Render が build し直す"]
    C --> D["startCommand の flask db upgrade<br>（今日は足す表も列も無い）"]
    D --> E["gunicorn が新しい版で起動"]
```

今日はモデルを変えていないので、`migrations` のファイルは増えていません。`flask db upgrade` は何も変えずに、次の `gunicorn` の起動へ進みます。

#### 確認方法

この教材を作るときには、Render の画面の表示そのものは確かめられていません。`git status`・`git commit`・`git push` の出力は、手元に作った送り先で同じ命令を打って確かめたものです。そのため、本番に届いたかは本番の画面で判断します。

本番の URL（`https://` から始まり、`.onrender.com` で終わるもの）の後ろに `/search/` を付けて開き、本番に登録したユーザーでログインします。

| `/search/` を開いた画面 | 動いている版 |
|-----------------|-------------|
| 「ページが見つかりません」 | 前の版。数分待って開き直す |
| 見出し「検索」と 7 つの欄 | 今日の版 |

本番のデータベースは手元とは別なので、手元のタスクは本番には出ません。本番で作ったタスクのタイトルの一部をキーワードに打って探します。

#### 確認ポイント

- `git commit` の出力に `4 files changed, 237 insertions(+)` が出る
- 本番の `/search/` に見出し「検索」と 7 つの欄が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| 10 分以上待っても本番の `/search/` が「ページが見つかりません」のまま | Render の作り直しが失敗し、前の版が動き続けている | ダッシュボードでサービスのログを開き、赤い行の最初のエラーを読む。手元の `poetry run flask run --debug` で同じエラーが出ないかも確かめる |
| 本番で探しても何も見つからない | 本番に、自分が担当者か作成者のタスクが無い | 本番のタスク一覧の「新しいタスク」で 1 件作り、そのタイトルの一部で探す |
| `fatal: The current branch main has no upstream branch.` | Day 18 の `git push` で `-u` を付けなかった | `git push -u origin main` を打つ |

## 今日手に入れたもの

`/search/` に検索の画面ができました。キーワード 1 つで、タイトルか説明に言葉を含むタスクと、名前か説明に言葉を含むプロジェクトをまとめて探せます。状態・優先度・担当者・期限の範囲を組み合わせると、条件は AND で重なります。

GET のフォームでは、`FlaskForm` に `request.args` を渡さないと URL の値が入りません。この 1 点を押さえておけば、GET で条件を受け取るほかの画面も、同じフォームクラスの形で書けます。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| 横断検索 | 種類の違う物（タスクとプロジェクト）を、1 つの入力でまとめて探すこと |
| `SearchForm(request.args)` | GET で届いた URL の値をフォームの欄に入れる書き方。`FlaskForm` は GET の値を自分では読まない |
| `limit(100)` | 問い合わせの結果を最大 100 件までにする書き方 |
| 辞書の内包表記 | `{鍵: 値 for … in …}` の形で辞書を 1 行で作る書き方。同じ鍵は 1 つにまとまる |
| `get_template()` | テンプレートを読んで組み立てる命令。書き間違いがあればエラーになる |
| `{% elif %}` | Jinja で「上の `if` に当てはまらず、こちらに当てはまるとき」を書く印 |

## 理解チェック

今日書いたコードと、画面に出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. `index` の最初の行を `form = SearchForm()` にすると、`/search/?keyword=原稿` を開いたときに何が起きますか。**

A. 何も検索されず、結果が出ません。`FlaskForm` は GET の URL の値を自分では読まないので、`form.keyword.data` が `None` のままです。7 つの条件がどれも「入っていない」になり、`if` の中に進みません。

**Q2. 終了日の条件を `Task.due_date <= form.date_to.data` にすると、どのタスクが外れてしまいますか。**

A. 期限が終了日の 0 時より後のタスクです。`due_date` は時刻も持つ日時なので、`11月20日 15:00` は `11月20日 00:00` より後になり、「20 日まで」の検索から外れます。翌日の 0 時より前で比べると、20 日の夜までが入ります。

**Q3. hanako と taro で同じキーワード `原稿` を探したのに、件数が違いました。なぜですか。**

A. `search_tasks` が、担当者か作成者がログイン中の人のタスクだけを探すからです。`11月号の原稿を書く` は hanako が作って hanako が担当しているので、taro の検索には出ません。

## 次回予告

明日の Day 28 では、ダッシュボードを作ります。担当のタスクの数・完了の数・未完了の数と、プロジェクトごとの進み具合を 1 つの画面にまとめます。

検索は「知りたい物が決まっている」ときの入口でした。明日の画面は、何を知りたいか決まる前に開く入口です。

---

## 次に読むもの

- 次の日: [Day 28](./day28_ダッシュボードとhealth.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 27: 横断検索 |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年11月2日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
