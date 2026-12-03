# Day 27: 横断検索

Day 26 で、タスクに作業時間を記録できるようになりました。タスクには説明・コメント・作業時間がたまり、数も増えてきました。「あの原稿のタスクはどのプロジェクトだったか」を思い出せないとき、今はプロジェクトを 1 つずつ開いて探すしかありません。

今日は検索の画面 `/search/` を作ります。言葉を 1 つ打つと、プロジェクトをまたいで、自分のタスクとプロジェクトをまとめて探せます。ステータス・優先度・担当者・期限の範囲でも絞れます。

## 今日のゴール

Day 27 を終えると、`http://127.0.0.1:5000/search/` を開いたときに、見出し「検索」と 7 つの入力欄が出ます。キーワードに `原稿` と打って「検索」を押すと、`2 件見つかりました` のように件数が出て、見つかったタスクが表で並びます。

![検索の画面。キーワードに原稿と入り、7 つの欄と検索・リセットのボタンの下に「2 件見つかりました」と見出しのタスク（2件）、表紙の写真を選ぶと 11月号の原稿を書くの 2 行の表が並ぶ](./screenshots/day27/search-keyword.png)

ナビに検索の入口を置くのは Day 29 です。今日はアドレスバーに URL を打って開きます。

- [ ] 7 つの条件を受け取る検索のフォームクラスを書く
- [ ] 条件を組み立てて、タスクとプロジェクトを探すビュー関数を書く
- [ ] 検索の画面を書き、`search_bp` を `create_app` に登録する
- [ ] ブラウザで言葉・ステータス・期限・URL の書き換えを試し、commit・push して本番にも届ける

## なぜこれをやるのか

Day 21 のタスク一覧にも、キーワードの絞り込みがありました。今日の検索とは、探す相手と範囲が違います。

| | Day 21 のタスク一覧 | 今日の検索 |
|---|---|---|
| 探す相手 | タスクだけ | タスクとプロジェクト |
| タスクの範囲 | 自分がメンバーのプロジェクトの、全員のタスク | 自分が作ったか、担当しているタスク |
| 条件の受け取り方 | `request.args.get(…)` で 1 つずつ読む | フォームクラスに読ませて、`validate()` で確かめる |
| 期限の範囲 | 無い | 開始日と終了日で絞れる |

タスク一覧は「このプロジェクトで今何が動いているか」を見る画面です。検索は「自分の仕事の中から、目当ての 1 件を見つける」画面です。だから検索のタスクは、自分が作ったか担当しているものに絞ります。他の人だけのタスクを探したいときは、タスク一覧で探せます。

```mermaid
flowchart LR
    A["アドレスバー<br>/search/?keyword=原稿"] -->|GET| B["search.index"]
    B --> C["SearchForm<br>request.args を読む"]
    C -->|"validate()"| D{"条件がある?"}
    D -->|ある| E["search_tasks<br>search_projects"]
    D -->|ない| F["フォームだけ出す"]
    E --> G["search/index.html"]
    F --> G
```

### 新しく学ぶ概念

今日は新しい概念を足しません。前の Day までに使った道具を、検索という新しい画面に当てはめます。

| 使う道具 | 前に使った Day | 今日の使いどころ |
|---------|---------------|-----------------|
| `request.args`（URL の `?` より後ろの値） | Day 11・Day 21 | 検索の条件を URL から受け取る |
| フォームクラス（`SelectField`・`choices`・`validate()`） | Day 11 | 選択肢に無い値や、読めない日付を断る |
| `ilike`・`or_`（条件を組み立てる検索） | Day 21 | 言葉の部分一致と、「どれか 1 つに合えばよい」条件 |
| `_accessible_projects`（見てよいプロジェクト） | Day 19 | 選択欄と、プロジェクトの検索の範囲 |
| 表の部品 `task/_table.html` | Day 21 | 見つかったタスクを表で並べる |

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

Step 1 から Step 3 までは、まだ `search_bp` を登録していません。`/search/` を開いても `Not Found` のままです。Step 1 と Step 2 は `flask shell` で、Step 3 はテンプレートを読み込めるかで確かめます。画面を開くのは Step 4 からです。

### Step 1: 検索フォームを書く（30分）

検索の 7 つの条件を受け取るフォームクラスを書きます。条件をフォームクラスに受け取らせると、「選択肢に無い値」や「日付として読めない値」を、ビュー関数が自分で調べなくても `validate()` が断ります。

`app/forms` の中に `search.py` を新しく作ります。

```text
app/
└── forms/
    ├── comment.py
    ├── project.py
    ├── search.py          ← 今日作る
    ├── task.py
    ├── time_tracking.py
    └── user.py
```

66 行あるので、4 つのコードに分けて書きます。

#### キーワードとプロジェクトの欄

```python
# filepath: app/forms/search.py
# -*- coding: utf-8 -*-

from wtforms import DateField, SelectField, StringField
from wtforms.validators import Length, Optional

from app.forms.validators import AppForm


class SearchForm(AppForm):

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

1 行目の `# -*- coding: utf-8 -*-` は「このファイルの文字は UTF-8 で書いた」という印です。Python 3 では書かなくても UTF-8 として読みますが、配布のほかのファイルとそろえて書いておきます。

検索の欄は、どれも空のまま送ってかまいません。空の欄は「その条件では絞らない」という意味だからです。そこで `Optional()` を付けます。

| 書き方 | 意味 |
|--------|------|
| `Optional()` | 空なら、ほかの決まりを見ずに通す。空でなければ次の決まりへ進む |
| `Length(max=100)` | 101 文字以上の言葉は断る |
| `coerce=int` | 届いた文字の `"2"` を整数の `2` に直してから `data` に入れる（Day 11） |
| `render_kw={"class": …}` | HTML の入力欄に付ける属性。ここでは Bootstrap の見た目の class |

`project_id` には `choices`（選択肢）を書いていません。選べるプロジェクトは、ログインしている人によって変わるからです。選択肢は Step 2 のビュー関数で、そのつど入れます。

#### ステータスの欄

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
            ("done", "完了"),
        ],
        default="all",
        render_kw={"class": "form-select"},
    )
```

`# ◆ SearchForm.project_id の後に追加` は「`class SearchForm` の中の `project_id` の下に、このコードを足す」という印です。印の行は打ちません。

`choices` の左側の `todo`・`in_progress`・`done` は、`TaskStatus`（Day 15）の値の綴りです。`TaskStatus.DONE` の値が `"done"` です。Task の `status` の列そのものには、Day 16 で見たとおり名前の `TODO`・`IN_PROGRESS`・`DONE` が入っています。Step 2 では `Task.status == "done"` の形で比べます。SQLAlchemy の Enum 列は、渡した `"done"` を `TaskStatus.DONE` として読み、表の中の名前 `DONE` と比べます。だから値の綴りで選択肢を作れば、表の名前と食い違いません。右側は画面に出す文字です。`📋` のような絵文字も、ただの文字として画面に出ます。

`all` は「ステータスでは絞らない」を表す値です。`default="all"` で、何も選ばずに開いたときも「すべて」が選ばれた状態になります。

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

優先度の列には `3`・`2`・`1` の数が入っています（Day 15 の `TaskPriority`）。それでも `choices` の値を `"3"` と文字で書いたのは、「絞らない」を表す `"all"` と同じ並びに置くためです。`coerce=int` を付けると、`"all"` は整数へ直せないので断られてしまいます。数に直すのは Step 2 のビュー関数です。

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

`assigned_to` は `project_id` と同じ形です。選べる人はプロジェクトのメンバーで決まるので、`choices` は Step 2 で入れます。

`DateField` は日付を受け取る欄です。届いた `2026-11-20` のような文字を、Python の日付の値 `date(2026, 11, 20)` に直して `data` に入れます。`2026-13-01` のように日付として読めない文字なら、`validate()` で断ります。

| 欄の名前 | 種類 | 「絞らない」ときの値 |
|---------|------|-------------------|
| `keyword` | `StringField`（文字） | 空 |
| `project_id` | `SelectField`（`coerce=int`） | `0`（すべてのプロジェクト） |
| `status` | `SelectField` | `"all"` |
| `priority` | `SelectField` | `"all"` |
| `assigned_to` | `SelectField`（`coerce=int`） | `0`（すべての担当者） |
| `date_from`・`date_to` | `DateField`（日付） | 空 |

#### 確認方法

`poetry run flask shell` を開きます。Day 26 の作業時間のフォームと同じく、`test_request_context()`（ブラウザからリクエストが届いている最中の状態）を作ってからフォームを作ります。今日は URL の `?` より後ろに条件を書いた GET のリクエストをまねます。

```text
>>> from flask import request
>>> from app.forms.search import SearchForm
>>> ctx = app.test_request_context("/search/?keyword=原稿&status=todo")
>>> ctx.push()
>>> request.args
ImmutableMultiDict([('keyword', '原稿'), ('status', 'todo')])
>>> form = SearchForm(request.args, meta={"csrf": False})
>>> form.keyword.data, form.status.data, form.priority.data
('原稿', 'todo', 'all')
```

`request.args` に、URL の `keyword=原稿` と `status=todo` が入っています。`SearchForm(request.args, …)` の 1 つ目に `request.args` を渡すと、フォームはそこから欄の値を読みます。URL に無かった `priority` は、`default` の `"all"` になりました。

`meta={"csrf": False}` は合言葉（`csrf_token`）の確かめを外す書き方です。Step 2 のビュー関数でも、同じ書き方をします。理由は Step 2 で説明します。

続けて `validate()` を呼びます。

```text
>>> form.validate()
Traceback (most recent call last):
  File "<console>", line 1, in <module>
  （wtforms のファイルの場所を示す行が続く）
TypeError: Choices cannot be None.
```

`Choices cannot be None.` は「選択肢が空（`None`）のままの選択欄がある」というエラーです。`project_id` と `assigned_to` に `choices` を書いていないからです。ビュー関数では Step 2 で選択肢を入れます。ここでは手で 1 つずつ入れて、もう一度呼びます。

```text
>>> form.project_id.choices = [(0, "すべてのプロジェクト")]
>>> form.assigned_to.choices = [(0, "すべての担当者")]
>>> form.validate()
True
>>> ctx.pop()
```

最後に、URL を手で書き換えたリクエストをまねます。`status=xyz` は選択肢に無い値、`date_to=2026-13-01` は 13 月です。

```text
>>> ctx = app.test_request_context("/search/?status=xyz&date_to=2026-13-01")
>>> ctx.push()
>>> form = SearchForm(request.args, meta={"csrf": False})
>>> form.project_id.choices = [(0, "すべてのプロジェクト")]
>>> form.assigned_to.choices = [(0, "すべての担当者")]
>>> form.validate()
False
>>> form.errors
{'status': ['Not a valid choice.'], 'date_to': ['Not a valid date value.']}
>>> ctx.pop()
>>> exit()
```

`Not a valid choice.` は「選べる値ではない」、`Not a valid date value.` は「日付として読めない」という意味です。画面の選択欄からは `xyz` を選べません。それでもアドレスバーの URL は誰でも書き換えられるので、届いた値はフォームクラスで確かめます。

#### 確認ポイント

- `form.keyword.data, form.status.data, form.priority.data` が `('原稿', 'todo', 'all')` になる
- 選択肢を入れる前の `validate()` は `TypeError: Choices cannot be None.` になる
- `status=xyz&date_to=2026-13-01` の `validate()` は `False` で、2 つの欄にエラーが入る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ModuleNotFoundError: No module named 'app.forms.search'` | ファイルを `app/forms` の外に作った。または名前が違う | VS Code の一覧で `app/forms/search.py` の場所と名前を見直す |
| `NameError: name 'DateField' is not defined` | 4 行目の `from wtforms import …` に `DateField` が無い | `DateField, SelectField, StringField` の 3 つを並べる |
| `form.priority.data` が `'all'` にならず `None` になる | `default="all"` の行が抜けた | 優先度のコードと見比べて、`default="all",` を足す |

### Step 2: 検索のビューを書く（49分）

検索の画面を出すビュー関数 `index` と、それを支える 3 つの関数を `app/routes/search.py` に書きます。

| 関数 | すること |
|------|---------|
| `index` | URL の条件をフォームに読ませ、条件があれば探して、画面に渡す |
| `setup_form_choices` | プロジェクトと担当者の選択欄に、選べる物を入れる |
| `search_tasks` | 条件を 1 つずつ足して、自分のタスクを探す |
| `search_projects` | 見てよいプロジェクトの中から、言葉で探す |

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

130 行あるので、9 つのコードに分けて書きます。

#### import と Blueprint

```python
# filepath: app/routes/search.py
# -*- coding: utf-8 -*-

from datetime import datetime, time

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

`search_bp` は検索の Blueprint（Day 6 で作った、ルートを機能ごとにまとめる入れ物）です。`url_prefix="/search"` なので、この Blueprint の URL はどれも `/search` で始まります。

| import | 使う場所 |
|--------|---------|
| `datetime, time` | 期限の終了日を「その日の最後の時刻」にする（下の `search_tasks`） |
| `or_` | 「どれか 1 つに合えばよい」条件。Day 21 では `db.or_` と書いたものと同じ |
| `_accessible_projects` | Day 19 で `task.py` に書いた、見てよいプロジェクトを返す関数 |

`_accessible_projects` は名前が `_` で始まります。`task.py` の中で使う部品という印でした。検索でも「見てよいプロジェクト」の決まりは同じなので、書き直さずに読み込んで使います。決まりを 1 か所にしておけば、後で直すときも 1 か所で済みます。

#### 画面を出すビュー関数の骨組み

`search_bp` の行の下に足します。

```python
# filepath: app/routes/search.py
# ◆ ファイルを書き換え（... の行は残す）
# ...
search_bp = Blueprint("search", __name__, url_prefix="/search")


@search_bp.route("/")
@login_required
def index():
    # URL の値（request.args）を全部の欄に入れる。何も保存しない GET なので CSRF の検査は外す
    form = SearchForm(request.args, meta={"csrf": False})
    # 空白だけのキーワードは条件なしとして扱う
    form.keyword.data = (form.keyword.data or "").strip()

    # フォーム選択肢の設定
    setup_form_choices(form)

    # 検索結果
    tasks = []
    projects = []
    total_count = 0
```

`# ◆ ファイルを書き換え（... の行は残す）` は、ファイルの中でどの関数にも入っていない行（ここでは `search_bp` の行の下）に足すときの印です。先頭の `# ...` は「ここまでの行はそのまま」という意味です。印の行と `# ...` の行は打ちません。`search_bp` の行は、足す場所の目印として書いてあります。

`@search_bp.route("/")` と `url_prefix` を合わせて、URL は `/search/` です。`methods` を書いていないので、受けるのは GET だけです。検索はデータベースを書き換えないので、GET で十分です。GET なら条件が URL に残るので、ブックマークやブラウザの「戻る」で同じ結果の画面をもう一度開けます（Day 21 の絞り込みと同じ考え方です）。

`SearchForm(request.args, …)` の `request.args` が今日の要です。フォームクラスは、何も渡さないと POST で届いた `request.form` だけを読みます。GET の条件は URL に入って届くので、`request.args` を渡して読ませます。

`meta={"csrf": False}` で合言葉の確かめを外すのには、2 つの理由があります。

1 つ目は、守る物が無いことです。CSRF の保護（Day 12）は、他人が作ったページからの「書き換え」のリクエストを止めるためのものです。検索は何も書き換えないので、止める物がありません。

2 つ目は、確かめると検索が使えなくなることです。合言葉を確かめると、URL に合言葉の欄が無い GET はいつも `validate()` で断られます。合言葉を URL に入れれば通りますが、ブラウザの履歴に合言葉が残ってしまいます。

| | 書き換える POST（Day 26 の「開始」など） | 今日の検索の GET |
|---|---|---|
| データベース | 書き換える | 読むだけ |
| 合言葉 | `csrf_token` を確かめる | 確かめない（`meta={"csrf": False}`） |
| 条件の届き方 | `request.form` | `request.args`（URL） |

`(form.keyword.data or "").strip()` は、キーワードの前後の空白を取り除きます（Day 21 の `.strip()`）。空白だけを打って送ると空の文字になり、次のコードで「条件なし」と見なされます。`or ""` は、`data` が `None` なら空の文字へ置き換えるための書き方です。`None` のままでは `.strip()` を呼べず、エラーで止まります。

`setup_form_choices(form)` は、この後で書く関数です。Step 1 の確認で見たとおり、選択肢が空のままでは `validate()` がエラーになります。だから `validate()` より前に呼びます。

#### 条件があれば探す

`index` を置き換えて、`total_count = 0` の下に、探す処理と `return` を足します。

```python
# filepath: app/routes/search.py
# ◆ index を置き換え
# ...
    total_count = 0

    # 条件があれば検索する。validate() は選択肢に無い値（status=xyz）や読めない日付を断る
    if form.validate() and (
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

`# ◆ index を置き換え` は「`index` の中身を、このコードで置き換える」という印です。先頭の `# ...` は「ここまでの行はそのまま」という意味です。

`if` の条件は 2 つの部分が `and` でつながっています。

| 部分 | 意味 |
|------|------|
| `form.validate()` | 届いた値が全部、フォームの決まりに合っている |
| `( … or … )` の 7 行 | 7 つの欄のどれか 1 つでも「絞る」値になっている |

2 つ目の部分は、どの欄も「絞らない」値のときに探さないためのものです。条件が 1 つも無いまま探すと、自分のタスクが全部出てしまいます。それはタスク一覧と同じ画面です。初めて `/search/` を開いた人には、フォームだけを見せます。

`form.project_id.data` は、「すべてのプロジェクト」なら `0` です。`0` は `if` の中では偽（成り立たない）と見なされるので、`0` のときは「絞らない」になります。`assigned_to` も同じです。

1 つ目の `validate()` が `False` になる例は、Step 1 で見た `status=xyz` です。`validate()` が無いと何が起きるかは、優先度で考えると分かります。`priority=abc` が届くと、下の `search_tasks` の `int(form.priority.data)` が `int("abc")` になります。`int` は数に直せない文字で `ValueError` を出すので、画面は 500 のエラーになります。`validate()` が先に断るので、ここまで進みません。

#### プロジェクトも探す

もう一度 `index` を置き換えて、タスクを探す行の下に、プロジェクトを探す行を足します。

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

最後の `# ...` は「ここから下はそのまま」という意味です。

プロジェクトには、ステータスも優先度も期限もありません。プロジェクトを探す手がかりは名前と説明の言葉だけなので、キーワードがあるときだけ探します。`total_count` は、見つかったタスクとプロジェクトの数の合計です。画面の `〇 件見つかりました` に使います。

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

#### 選択欄に、選べる物を入れる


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

プロジェクトの選択欄には、`_accessible_projects()` が返すプロジェクトを名前の順に並べます。`sorted(…, key=lambda p: p.name)` は、Day 19 のコメントの並べ替えと同じ書き方です。`lambda p: p.name` は「`p` を受け取って `p.name` を返す」小さな関数でした。

`[(0, "すべてのプロジェクト")] + [ … ]` は、2 つのリストを `+` でつないで 1 つにします。先頭に「すべて」の `0` を置き、その後ろに `(番号, 名前)` の組を並べます。

担当者の選択欄には、それらのプロジェクトのメンバーを並べます。

| 行 | していること |
|----|-------------|
| `{member.id: member for p in projects for member in p.members}` | 内包表記（Day 7）の辞書の形。プロジェクトを 1 つずつ回し、その中のメンバーを 1 人ずつ回して、`番号: 人` の組を作る |
| `members.values()` | 辞書の右側（人）だけを取り出す |
| `u.display_name or u.name` | 表示名があれば表示名、無ければユーザー名 |

辞書にしたのは、同じ人を 1 回だけにするためです。hanako が 2 つのプロジェクトのメンバーなら、`for` の中で hanako は 2 回出てきます。辞書の鍵は 1 つの番号に 1 つしか持てないので、2 回目は同じ鍵に上書きされ、選択欄に hanako が 2 つ並ぶことはありません。

#### 自分のタスクを、言葉で探す

`setup_form_choices` の下に足します。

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

最初の `filter` が、検索のタスクの範囲を決めます。`or_(担当者が自分, 作成者が自分)` なので、自分が担当しているか、自分が作ったタスクだけが残ります。同じプロジェクトのタスクでも、他の人が作って他の人が担当しているものは出ません。管理者でも同じです。

キーワードの条件は Day 21 のタスク一覧と同じ形です。

| 書き方 | 意味 |
|--------|------|
| `f"%{form.keyword.data}%"` | 打った言葉の前後に `%` を付ける。`%` は「何文字でもよい」の印で、`%原稿%` は「どこかに原稿を含む」 |
| `Task.title.ilike(keyword)` | タイトルがその形に合う。`ilike` は英字の大文字と小文字を区別しない |
| `or_(A, B)` | タイトルか説明のどちらかに言葉があれば残す |

`ilike` を使うのは、`Web` と打った人も `WEB` と打った人も、同じタスクを見つけられるようにするためです。SQLite では `lower(…) LIKE lower(…)` の形になり、両方を小文字にそろえてから比べます（Day 21 の確認で見た形です）。日本語には大文字と小文字が無いので、`原稿` はそのまま比べます。

`filter` を重ねた条件どうしは AND でつながります。「自分のタスクで、しかも言葉を含む」です。

`order_by(Task.updated_at.desc())` は、更新した日時の新しい順に並べます。最近さわったタスクほど、探している物である見込みが高いからです。

`.limit(100)` は、多くても 100 件までしか取り出さない指定です。たとえば期限の開始日だけを古い日にして探すと、何千件も当てはまることがあります。1 件ずつ表の行を作るので、件数が多いほど画面を作る時間が延び、ページも縦に長くなります。100 件を超えるときは、条件を足して絞り直してもらいます。

#### ステータス・優先度・プロジェクトで絞る

`search_tasks` を置き換えて、キーワードの条件の下に 3 つの条件を足します。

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

    query = query.order_by(Task.updated_at.desc()).limit(100)
# ...
```

どの条件も「絞る値のときだけ `filter` を足す」形です。絞らない欄は `if` に入らないので、条件が増えません。

| 欄 | 条件を足すとき | 足す条件 |
|----|---------------|---------|
| `project_id` | `0` でない | そのプロジェクトのタスク |
| `status` | `"all"` でない | 列の値が `"todo"` などと同じ |
| `priority` | `"all"` でない | 列の値が `int(…)` で数に直した `3` などと同じ |

`int(form.priority.data)` で数に直せるのは、Step 1 の `choices` の `"3"`・`"2"`・`"1"` だけがここまで届くからです。`"all"` は `if` で除き、それ以外の文字は `index` の `validate()` が断っています。

#### 担当者と期限で絞る

もう一度 `search_tasks` を置き換えて、優先度の条件の下に足します。

```python
# filepath: app/routes/search.py
# ◆ search_tasks を置き換え
# ...
        query = query.filter(Task.priority == int(form.priority.data))

    # 担当者フィルター
    if form.assigned_to.data:
        query = query.filter(Task.assignee_id == form.assigned_to.data)

    # 期限フィルター
    if form.date_from.data:
        query = query.filter(Task.due_date >= form.date_from.data)
    if form.date_to.data:
        # due_date は日時なので、終了日の 23:59:59.999999（time.max）まで含めて比べる
        end_of_day = datetime.combine(form.date_to.data, time.max)
        query = query.filter(Task.due_date <= end_of_day)

    query = query.order_by(Task.updated_at.desc()).limit(100)
# ...
```

期限の開始日は `>=`（その日より後か、その日）で比べます。終了日は、比べる前に 1 行をはさみます。

Task の `due_date` の列は日付ではなく日時（Day 16 の `db.DateTime`）です。タスクの画面で期限に `2026-11-20` を選ぶと、列には `2026-11-20 00:00:00`（その日の 0 時ちょうど）が入ります。一方、検索の欄の `date_to.data` は時刻の無い日付です。この 2 つを `<=` でそのまま比べると、SQLite では 11 月 20 日が期限のタスクが外れてしまいます（下の確認方法で、実際に外れるのを見ます）。

そこで終了日を、その日の最後の時刻にしてから比べます。

| 書き方 | 意味 |
|--------|------|
| `time.max` | 1 日の最後の時刻 `23:59:59.999999` |
| `datetime.combine(日付, 時刻)` | 日付と時刻を 1 つの日時にする |
| `end_of_day` | `2026-11-20 23:59:59.999999`。11 月 20 日のどの時刻の期限も、これ以下になる |

```mermaid
flowchart LR
    A["date_to.data<br>2026-11-20（日付）"] -->|"datetime.combine(…, time.max)"| B["end_of_day<br>2026-11-20 23:59:59.999999"]
    B --> C{"due_date <= end_of_day"}
    D["期限 2026-11-20 00:00:00"] --> C
    C -->|含まれる| E["検索結果に残る"]
```

#### 見てよいプロジェクトを、言葉で探す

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

プロジェクトの範囲は `_accessible_projects()` で決めます。管理者ならすべてのプロジェクト、それ以外の人は自分がメンバーのプロジェクトです。

| 行 | していること |
|----|-------------|
| `[p.id for p in _accessible_projects()]` | 見てよいプロジェクトの番号のリストを作る（内包表記） |
| `Project.id.in_(project_ids)` | 番号がそのリストのどれか（Day 21 の `in_`） |
| `or_(名前に合う, 説明に合う)` | 名前か説明のどちらかに言葉を含む |
| `.limit(10)` | 多くても 10 件まで |

`.filter(A, B)` のように `filter` に 2 つの条件を並べると、AND でつながります。`filter` を 2 回重ねたのと同じ意味です。

`query = ( … )` の外側の `(` と `)` は、長い 1 つの式を何行かに分けて書くためのかっこです。行の頭の `.filter`・`.order_by`・`.limit` は、前の行の続きとして読まれます。

#### 確認方法

まだ `search_bp` を登録していないので、ビュー関数の中の 3 つの関数を `flask shell` から直接呼んで確かめます。`poetry run flask shell` を開き、`>>>` の後ろを 1 行ずつ打ちます。`hanako@example.com` は、自分がログインに使っているメールアドレスに置き換えます。

```text
>>> from flask import request
>>> from flask_login import login_user
>>> from app.forms.search import SearchForm
>>> from app.models.user import User
>>> from app.routes.search import search_projects, search_tasks, setup_form_choices
>>> hanako = db.session.execute(db.select(User).filter_by(email="hanako@example.com")).scalar_one()
>>> ctx = app.test_request_context("/search/?keyword=原稿")
>>> ctx.push()
>>> login_user(hanako)
True
>>> form = SearchForm(request.args, meta={"csrf": False})
>>> setup_form_choices(form)
>>> form.assigned_to.choices
[(0, 'すべての担当者'), (1, 'hanako'), (2, 'taro')]
>>> form.validate()
True
>>> search_tasks(form)
[<Task 4 表紙の写真を選ぶ>, <Task 1 11月号の原稿を書く>]
>>> search_projects("社内")
[<Project 社内報>]
>>> ctx.pop()
```

`login_user(hanako)`（Day 10）で、このリクエストを hanako がログインして送ったことにしています。`search_tasks` は `current_user` を使うので、ログインした状態でないと呼べません。

`setup_form_choices` が担当者の選択欄に `hanako` と `taro` を入れたので、今度は `validate()` が `True` になりました。`search_tasks` はタイトルに「原稿」を含む `11月号の原稿を書く` と、説明に「原稿」を含む `表紙の写真を選ぶ`（Day 21 で作ったタスク）を返しています。名前・番号・件数は、あなたのデータベースの中身によって違います。

上の出力は、自分のユーザーの名前が `hanako` で、番号が 1 の作者の手元で採ったものです。この教材の手順どおりなら、担当者の選択欄は `[(0, 'すべての担当者'), (1, 'taro'), (2, 'はなこ')]` になります。番号は Day 12 の taro が 1、Day 13 のはなこが 2 です。並びは Step 2 の `sorted(…)` が決める名前の順で、英字の `taro` がひらがなの `はなこ` より前に来ます。`search_projects("社内")` が返すプロジェクトも、あなたの手元では`社内ポータルの改修（第2期）`です。

続けて、期限の比べ方を確かめます。`2026, 11, 20` の所は、1 行目で出た `11月号の原稿を書く` の期限の日に置き換えて打ちます。

```text
>>> from datetime import date, datetime, time
>>> from app.models.task import Task
>>> db.session.execute(db.select(Task.due_date).filter_by(title="11月号の原稿を書く")).scalar_one()
datetime.datetime(2026, 11, 20, 0, 0)
>>> db.session.execute(db.select(Task.title).filter(Task.due_date <= date(2026, 11, 20))).scalars().all()
['先月号の感想を集める', '表紙の写真を選ぶ']
>>> end_of_day = datetime.combine(date(2026, 11, 20), time.max)
>>> end_of_day
datetime.datetime(2026, 11, 20, 23, 59, 59, 999999)
>>> db.session.execute(db.select(Task.title).filter(Task.due_date <= end_of_day)).scalars().all()
['11月号の原稿を書く', '先月号の感想を集める', '表紙の写真を選ぶ']
>>> exit()
```

上の 2 つのリストに並ぶタスクは、作者の手元の期限の日で決まったものです。あなたの画面では、Day 21 でどの日を期限に入れたかによって、並ぶタスクが違います。見るのは 2 つのリストの違いです。2 つ目のリストにだけ `11月号の原稿を書く` が増えていれば、正しく動いています。

期限が `2026-11-20 00:00` のタスクは、日付の `date(2026, 11, 20)` で比べたときに外れました。SQLite は日時を `2026-11-20 00:00:00.000000` の形の文字で持ち、日付の `2026-11-20` も文字のまま比べます。文字の比べ方では、後ろに続きがある `2026-11-20 00:00…` のほうが大きいと判断されるからです。`time.max` を付けた `end_of_day` で比べると、`11月号の原稿を書く` も入りました。

#### 確認ポイント

- `login_user(hanako)` の後、`form.validate()` が `True` を返す
- `search_tasks(form)` が、タイトルか説明に「原稿」を含む自分のタスクを返す
- 期限の日の日付で比べたときに外れたタスクが、`end_of_day` で比べると入る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ImportError: cannot import name '_accessible_projects' from 'app.routes.task'` | 名前の綴りが違う。先頭の `_` が抜けた | `task.py` の `def _accessible_projects():` と見比べる |
| `AttributeError: 'AnonymousUserMixin' object has no attribute 'id'` | `login_user(hanako)` を打つ前に `search_tasks` を呼んだ | `login_user(hanako)` を打ってから呼び直す |
| `IndentationError: unexpected indent` | 置き換えのコードで、`# ...` の行まで打った | `# ◆` の行と `# ...` の行は打たず、その間の行だけを打つ |

### Step 3: 検索画面を書く（24分）

`index` が出す検索画面のテンプレートを書きます。上に 7 つの欄のフォーム、下に見つかったプロジェクトとタスクを並べます。

`app/templates` の中に `search` のフォルダを作り、その中に `index.html` を新しく作ります。

```text
app/
└── templates/
    ├── base.html
    ├── project/
    ├── search/
    │   └── index.html   ← 今日作る
    ├── task/
    └── user/
```

40 行あるので、3 つのコードに分けて書きます。

#### 検索のフォーム

```html
{# filepath: app/templates/search/index.html #}
{% extends "base.html" %} {% block title %}検索{% endblock %}
{% block content %}
<div class="page">
  <h1 class="page-title mb-4">検索</h1>
  <form method="GET" action="{{ url_for('search.index') }}" class="row g-2 mb-4 filter-bar">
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

`<form method="GET">` が、Step 2 の「条件は URL で届く」につながる行です。GET で送ると、ブラウザは欄の名前と値を `?keyword=原稿&project_id=0&status=all…` の形で URL の後ろに付けて開きます。それを `index` の `request.args` が読みます。

`{% for field in [ … ] %}` は、7 つの欄を並べたリストを 1 つずつ回します。リストが長いので 2 行に分けて書いています。1 回回るごとに、ラベルと入力欄の組が 1 つできます。

| 行 | 意味 |
|----|------|
| `{{ field.label(class="form-label") }}` | 欄の名前（`キーワード` など）の `<label>` |
| `field.type == "SelectField"` | 欄の種類の名前。選択欄なら `"SelectField"` |
| `"form-select" if … else "form-control"` | 選択欄には `form-select`、それ以外には `form-control` の class を付ける |

`if … else …` を 1 行に書く形は、条件が成り立てば左、成り立たなければ右の値になります。Bootstrap は選択欄と文字の欄で見た目の class が違うので、ここで選び分けます。`DateField` の欄は `type="date"` の入力欄になり、ブラウザがカレンダーから日付を選べる形にします。

「リセット」は、条件の付かない `/search/` へのリンクです。押すとフォームが空に戻ります。

#### 件数とタスクの表

`block content` を置き換えて、`</form>` の下に結果の部分を足します。

```html
{# filepath: app/templates/search/index.html #}
{# ◆ block content を置き換え #}
{# ... #}
  </form>

  {% if total_count > 0 %}
  <p><strong>{{ total_count }}</strong> 件見つかりました</p>
  {% if tasks %}
  <h2 class="section-title">タスク（{{ tasks|length }}件）</h2>
  {% with selectable = false %}{% include "task/_table.html" %}{% endwith %}
  {% endif %}
  {% elif request.args %}
  <p class="text-muted">検索結果が見つかりませんでした。条件を変えてもう一度お試しください。</p>
  {% endif %}
</div>
{# ... #}
```

`{# ◆ block content を置き換え #}` は「`{% block content %}` から `{% endblock %}` までを、このコードで置き換える」という印です。`{# ... #}` は「ここは今の行のまま」という意味です。印の行と `{# ... #}` の行は打ちません。

結果の部分は、3 つの場合に分かれます。

| 場合 | 出るもの |
|------|---------|
| `total_count > 0`（1 件以上見つかった） | 件数と、見つかったタスクの表 |
| 0 件で、`request.args` がある（条件を付けて開いた） | 「検索結果が見つかりませんでした。…」 |
| 0 件で、`request.args` が無い（`/search/` だけで開いた） | 何も出さない。フォームだけ |

`request.args` はテンプレートの中でもそのまま読めます。`?` より後ろが何も無ければ空なので、`{% elif %}` は成り立ちません。初めて開いた人に「見つかりませんでした」を出さないための分け方です。

タスクの表は、Day 21 で部品にした `task/_table.html` を読み込みます。`selectable = false` を渡すので、一括完了のチェックボックスの列は出ません。検索の画面には一括完了のボタンが無いからです。

#### 見つかったプロジェクト

もう一度 `block content` を置き換えて、件数の行の下にプロジェクトの一覧を足します。

```html
{# filepath: app/templates/search/index.html #}
{# ◆ block content を置き換え #}
{# ... #}
  <p><strong>{{ total_count }}</strong> 件見つかりました</p>
  {% if projects %}
  <h2 class="section-title">プロジェクト（{{ projects|length }}件）</h2>
  <ul class="list-group mb-4">
    {% for project in projects %}
    <li class="list-group-item">
      <a href="{{ url_for('project.detail', project_id=project.id) }}" class="search-hit">{{ project.name }}</a>
      <small class="text-muted">{{ project.tasks|length }} タスク ／ {{ project.progress }}% 完了</small>
    </li>
    {% endfor %}
  </ul>
  {% endif %}
  {% if tasks %}
{# ... #}
```

プロジェクトは `<ul>`（並び）で、名前をプロジェクトの詳細画面へのリンクにします。`<ul>` の `list-group` と `<li>` の `list-group-item` は、並びを点の付かない白い枠の一覧にする Bootstrap の class です。リンクの `search-hit` は、見つかった名前を太い字にする `tokens.css` の class です。横の小さな字は、そのプロジェクトのタスクの数と、Day 16 で Project のモデルに書いた `progress`（完了したタスクの割合）です。

並ぶ順は、プロジェクトが先、タスクが後です。

```text
検索
├── 7 つの欄と「検索」「リセット」
├── 〇 件見つかりました
├── プロジェクト（〇件）   ← キーワードがあり、見つかったときだけ
└── タスク（〇件）         ← 見つかったときだけ。Day 21 の表の部品
```

#### 確認方法

`search_bp` をまだ登録していないので、画面は開けません。ここでは、テンプレートを Jinja が読めるかだけを確かめます。`poetry run flask shell` を開いて打ちます。

```text
>>> app.jinja_env.get_template("search/index.html")
<Template 'search/index.html'>
>>> exit()
```

`app.jinja_env.get_template(…)` は、テンプレートを読み込んで、Jinja の決まりどおりに書けているかを調べます。`<Template 'search/index.html'>` が返れば、`{% if %}` と `{% endif %}` の数などが合っています。中の `url_for('search.index')` は画面を作るときに初めて呼ばれるので、登録前でもここではエラーになりません。

#### 確認ポイント

- `get_template("search/index.html")` が `<Template 'search/index.html'>` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateNotFound: search/index.html` | `search` のフォルダを `templates` の外に作った。または名前が違う | `app/templates/search/index.html` の場所と名前に直す |
| `jinja2.exceptions.TemplateSyntaxError: Unexpected end of template. Jinja was looking for the following tags: 'endif'.` で始まる文 | `{% endif %}` が足りない | 3 つのコードと見比べて、`{% if %}` の数だけ `{% endif %}` があるか数える |
| `jinja2.exceptions.TemplateSyntaxError: Encountered unknown tag 'endblock'.` で始まる文 | `{% endwith %}` が抜けた | `{% include "task/_table.html" %}` の後ろに `{% endwith %}` を足す |

### Step 4: search_bp を登録する（9分）

`app/__init__.py` の `create_app` に、検索の Blueprint の import と登録を 1 行ずつ足します。登録すると、Flask が `/search/` の URL を `index` に結び付けます。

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

`# ...` は「ここは今の行のまま」の印で、打ちません。足す場所は 2 か所です。

| 足す行 | 場所 |
|------|------|
| `from app.routes.search import search_bp` | `project_bp` の import の行と `task_bp` の import の行の間 |
| `app.register_blueprint(search_bp)` | `task_bp` の登録の行と `return app` の行の間 |

import の行は、ほかの Blueprint と同じく名前の順（アルファベット順）に並べます。`search` の `s` は `project` の `p` と `task` の `t` の間に入ります。

```text
app/__init__.py の create_app の終わり
├── from app.routes.… import …_bp   ← search_bp の行を足す
├── app.register_blueprint(…)       ← search_bp の行を足す
└── return app
```

#### 確認方法

```text
poetry run flask routes
```

`flask routes`（Day 4）は、アプリが知っている URL の一覧を出します。並びの中に次の行があれば、登録できています。

```text
search.index               GET        /search/
```

`search.index` は「`search` の Blueprint の `index` 関数」という名前です。テンプレートの `url_for('search.index')` は、この名前から `/search/` を作ります。

#### 確認ポイント

- `flask routes` の一覧に `search.index`・`GET`・`/search/` の行がある

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `NameError: name 'search_bp' is not defined` | 登録の行だけ足して、import の行を足していない | `from app.routes.search import search_bp` を `project_bp` の import の下に足す |
| 一覧に `search.index` が無い | 登録の行を足していない。または保存していない | `app.register_blueprint(search_bp)` を足して保存し、もう一度 `flask routes` を打つ |
| `ValueError: The name 'search' is already registered for this blueprint.` で始まる文 | `register_blueprint(search_bp)` を 2 回書いた | 2 つある行の片方を消す |

### Step 5: flask run で画面を開いて確かめる（10分）

検索の画面をブラウザで開き、条件を変えながら試します。

```text
poetry run flask run --debug
```

はなこ（`hanako@example.com`）でログインして、アドレスバーに `http://127.0.0.1:5000/search/` を打ちます。Day 26 の最後のままなら、もうはなこでログインしています。ナビの右端が `taro` なら「ログアウト」を押してから、はなこでログインし直します。見出し「検索」の下に、キーワード・プロジェクト・ステータス・優先度・担当者・期限の開始日と終了日の 7 つの欄と、「検索」「リセット」のボタンが並びます。条件を付けずに開いたので、下には何も出ません。

![検索の画面。見出しの検索の下に、キーワード・プロジェクト・ステータス・優先度・担当者・期限の開始日と終了日の欄と、検索とリセットのボタンだけが並ぶ](./screenshots/day27/search-form.png)

#### 言葉で探す

キーワードに `原稿` と打ち、「検索」を押します。`2 件見つかりました` と見出し `タスク（2件）` が出て、`表紙の写真を選ぶ` と `11月号の原稿を書く` が表に並びます。この Day の最初の「今日のゴール」の画像と同じ形です。プロジェクトの名前と説明には「原稿」が無いので、プロジェクトの欄は出ません。

アドレスバーの URL は `/search/?keyword=原稿&project_id=0&status=all&priority=all&assigned_to=0&date_from=&date_to=` になりました。ターミナルにも同じ URL の GET が出ます。

```text
127.0.0.1 - - [01/Nov/2026 00:39:29] "GET /search/?keyword=原稿&project_id=0&status=all&priority=all&assigned_to=0&date_from=&date_to= HTTP/1.1" 200 -
```

7 つの欄の値が全部 URL に入っています。「すべて」の欄は `0` や `all`、空の欄は `date_from=` のように空で届きます。どれも Step 2 の `if` の中で「絞らない」と見なされます。

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant V as search.index
    participant D as データベース
    B->>V: GET /search/?keyword=原稿&…
    V->>V: SearchForm(request.args) と validate()
    V->>D: 自分のタスクで、タイトルか説明に原稿を含むもの
    V->>D: 見てよいプロジェクトで、名前か説明に原稿を含むもの
    V-->>B: 200 と、件数・表のある画面
```

キーワードを `社内` に変えて探すと、今度は見出し `プロジェクト（1件）` の下に`社内ポータルの改修（第2期）`のリンクが出ます。横に `〇 タスク ／ 〇% 完了` の小さな字が並びます。

#### 大文字と小文字を区別しない

ナビの「タスク」から「新しいタスク」を開き、次のタスクを 1 つ作ります。

| タイトル | プロジェクト | 担当者 | 期限 |
|---------|-------------|-------|------|
| Web版の目次を作る | 社内ポータルの改修（第2期） | 自分 | 今日より後の日付 |

`http://127.0.0.1:5000/search/` に戻り、キーワードに大文字で `WEB` と打って探します。`1 件見つかりました` と出て、`Web版の目次を作る` が並びます。タイトルは `Web` なのに見つかったのは、`ilike` が両方を小文字にそろえてから比べたからです。

![キーワードに大文字の WEB と入れた検索の画面。1 件見つかりましたの下に、Web版の目次を作るの 1 行の表が並ぶ](./screenshots/day27/search-case.png)

#### ステータスと期限で絞る

「リセット」を押して欄を空にし、ステータスだけを「完了」にして探します。キーワードは空のままです。`先月号の感想を集める` の 1 件が並びます。Day 21 では `印刷所に入稿する` も完了にしました。ただ Day 26 でタイマーを「開始」したときに「進行中」に変わったので、ここには出ません。

もう一度「リセット」を押します。期限の開始日と終了日の両方に、`11月号の原稿を書く` の期限の日を入れて探します。`11月号の原稿を書く` が並べば、Step 2 の `time.max` が働いています。開始日と終了日が同じ日でも、その日が期限のタスクが残ります。

#### URL を書き換える

アドレスバーの URL を、手で `http://127.0.0.1:5000/search/?status=xyz` に書き換えて開きます。赤いエラーの画面にはならず、フォームの下に「検索結果が見つかりませんでした。条件を変えてもう一度お試しください。」が出ます。`validate()` が `xyz` を断ったので、探さずに画面を出しました。`?priority=abc` に書き換えても同じです。

![URL を status=xyz に書き換えて開いた検索の画面。欄は空のままで、下に検索結果が見つかりませんでしたの灰色の文が出る](./screenshots/day27/search-invalid.png)

#### 他の人のタスクは出ない

ログアウトして、taro でログインし直します。`/search/` でキーワードに `原稿` と打って探すと、出るのは taro が担当の `表紙の写真を選ぶ` だけです。`11月号の原稿を書く` は、作ったのも担当しているのも hanako なので出ません。

最後にログアウトして、アドレスバーに `http://127.0.0.1:5000/search/` を打ちます。ログイン画面に移り、URL は `/login?next=%2Fsearch%2F` になります。`index` に付けた `@login_required`（Day 13）が、ログイン画面へ送ったからです。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- `/search/` の見出しが「検索」で、7 つの欄が並ぶ。条件の無いときは結果の部分に何も出ない
- `原稿` で探すと `〇 件見つかりました` と `タスク（〇件）` が出る
- `WEB` で探すと `Web版の目次を作る` が見つかる
- `?status=xyz` に書き換えるとエラーにならず、「検索結果が見つかりませんでした。…」が出る
- taro で探すと、hanako だけのタスクは出ない

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `werkzeug.routing.exceptions.BuildError: Could not build url for endpoint 'search.index'` | Step 4 の登録の行が無い | Step 4 のコードと見比べて、`app.register_blueprint(search_bp)` を足す |
| 何を探しても「検索結果が見つかりませんでした」になる | Step 2 の `if` で `form.status.data != "all"` の `"all"` の綴りが Step 1 の `choices` と違う。または探したタスクの作成者でも担当者でもない | 綴りを見比べる。自分が担当のタスクの言葉で探し直す |
| 期限の終了日を入れると、その日が期限のタスクが出ない | `end_of_day` の行が抜けて、`form.date_to.data` とそのまま比べている | Step 2 の期限のコードと見比べて、`datetime.combine(…, time.max)` の行を足す |

### Step 6: commit・push して Render の自動デプロイを待つ（5分）

今日の変更を記録して GitHub に送ります。送ると Render が新しいコードで本番を作り直します。

Day 24 で本番に載せられず、「本番に載せられないときの進め方」で手元に切り替えた人は、`git push` までを打ち、下の「確認方法」の本番の URL を開くところから後は飛ばします。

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

書き足した `app/__init__.py` が `modified`、新しく作った 2 つのファイルと `search` のフォルダが `Untracked files` に並びます。`migrations` のファイルは増えていません。今日はモデルに列を足していないからです。

```text
git add .
git commit -m "横断検索"
git push
```

```text
[main f6332c9] 横断検索
 4 files changed, 239 insertions(+)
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

公開のときに書いた `render.yaml` の `autoDeploy: true` が、push のたびに Render を作り直しに向かわせます。今日は新しい記録のファイルが無いので、`flask db upgrade` はデータベースを何も変えずに次の `gunicorn` へ進みます。

#### 確認方法

この教材を作るときには、Render の画面の表示そのものは確かめられていません。`git status`・`git commit`・`git push` の出力は、手元に作った送り先で同じ命令を打って確かめたものです。そのため、本番に届いたかは本番の画面で判断します。

公開のときに開いた本番の URL（`https://` から始まり、`.onrender.com` で終わるもの）の後ろに `/search/` を付けて開き、本番に登録したユーザーでログインします。

| 本番の `/search/` | 動いている版 |
|-----------------|-------------|
| `Not Found` の画面 | 前の版。数分待って開き直す |
| 見出し「検索」と 7 つの欄 | 今日の版 |

本番のデータベースは手元とは別なので、手元で作ったタスクは本番にはありません。本番に自分のタスクがあれば、そのタイトルの言葉で探して表に出ることを確かめます。

本番にタスクがまだ無ければ、先に作ります。プロジェクトも無いときは、ナビの「プロジェクト」の「新規プロジェクト」で 1 件作ってから、ナビの「タスク」の「新しいタスク」でそのプロジェクトのタスクを作ります。プロジェクトが無いまま「新しいタスク」を押すと、`タスクを作成するプロジェクトがありません。` が出て、プロジェクト一覧に戻されます。

#### 確認ポイント

- `git commit` の出力に `4 files changed, 239 insertions(+)` が出る
- 本番の `/search/` に見出し「検索」と 7 つの欄が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| 10 分以上待っても本番の `/search/` が `Not Found` のまま | Render の作り直しが失敗し、前の版が動き続けている | ダッシュボードでサービスのログを開き、いちばん上のエラーの行を読む。赤い色で見つからなければ、`Traceback` か `Error` を含む行を探す。手元の `poetry run flask run --debug` で同じエラーが出ないかも確かめる |
| 本番で何を探しても見つからない | 本番のデータベースに、自分が作ったか担当しているタスクが無い | 本番にプロジェクトが無ければ「新規プロジェクト」で先に作る。そのあと本番のタスク一覧の「新しいタスク」で 1 件作ってから探す |
| `fatal: The current branch main has no upstream branch.` | Day 18 の `git push` で `-u` を付けなかった | `git push -u origin main` を打つ |

## 今日手に入れたもの

`/search/` で、プロジェクトをまたいで自分のタスクとプロジェクトを探せるようになりました。言葉は大文字と小文字を区別せずに、タイトルと説明から探します。ステータス・優先度・担当者・期限の範囲でも絞れます。

条件は URL に残るので、よく使う条件の画面はブックマークしておけます。URL を書き換えて選択肢に無い値を送っても、フォームクラスが断るのでエラーの画面にはなりません。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| 横断検索 | プロジェクトのような区切りをまたいで、まとめて探すこと |
| `SearchForm(request.args, …)` | フォームクラスに、URL の `?` より後ろの値を読ませる書き方 |
| `meta={"csrf": False}` | そのフォームだけ、合言葉（`csrf_token`）の確かめを外す指定 |
| `Optional()` | 欄が空なら、ほかの決まりを見ずに通すフォームの決まり |
| `DateField` | 日付を受け取るフォームの欄。HTML では `type="date"` になる |
| `time.max` | 1 日の最後の時刻 `23:59:59.999999` |
| `datetime.combine(日付, 時刻)` | 日付と時刻を 1 つの日時にする関数 |
| `.limit(件数)` | 問い合わせで取り出す行の数の上限 |
| `app.jinja_env.get_template(…)` | テンプレートを読み込み、Jinja の書き方の誤りが無いかを調べる |

## 理解チェック

今日書いたコードと、画面に出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. 検索のフォームを `method="GET"` にしたのはなぜですか。GET を選んだ結果、ビュー関数で書き足したことは何ですか。**

A. 検索はデータベースを書き換えないうえに、GET なら条件が URL に残ってブックマークや「戻る」で同じ結果を開けるからです。GET の条件は `request.form` ではなく URL に入って届くので、`SearchForm(request.args, …)` で URL の値を読ませました。合言葉の欄も URL には無いので、`meta={"csrf": False}` で確かめを外しました。

**Q2. `?priority=abc` の URL を開いても 500 のエラーにならないのはなぜですか。**

A. `index` が探す前に `form.validate()` を呼び、`abc` が `priority` の `choices` に無いので `False` になるからです。探さないので、`search_tasks` の `int(form.priority.data)` まで進みません。

**Q3. 期限の終了日を `Task.due_date <= form.date_to.data` とそのまま比べないのはなぜですか。**

A. `due_date` は日時の列で、期限の日の 0 時ちょうどが入っているからです。時刻の無い日付とそのまま比べると、SQLite ではその日が期限のタスクが外れました。`datetime.combine(終了日, time.max)` でその日の最後の時刻にしてから比べると、その日のどの時刻の期限も含まれます。

## 次回予告

明日の Day 28 では、ログインした人が自分の仕事の数をひと目で見られるダッシュボードの画面を作ります。

今日の検索は、探したい物が決まっているときの入口でした。明日は「残りはいくつあるか」を、データベースに数えさせて並べます。

---

## 次に読むもの

- 前の日: [Day 26](./day26_作業時間の記録.md)
- 次の日: [Day 28](./day28_ダッシュボードとhealth.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 27: 横断検索 |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年11月1日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
