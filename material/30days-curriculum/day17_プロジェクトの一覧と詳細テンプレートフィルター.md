# Day 17: プロジェクトの一覧と詳細、テンプレートフィルター

昨日まででプロジェクトとタスクを表に保存する準備がそろいました。表の中身はまだ `flask shell` からしか見られません。

今日はプロジェクトを画面に出します。作るのは一覧の画面と詳細の画面です。詳細の画面は 1 つのプロジェクトを開いたときの画面です。画面ができると新しい問題が 2 つ出てきます。

1 つ目は「誰に見せてよいか」です。メンバーでない taro が URL を打って hanako のプロジェクトを開けてはいけません。2 つ目は「打たれた文字をそのまま画面に出してよいか」です。説明の欄に打たれた `<script>` をブラウザが命令として動かしてはいけません。今日はこの 2 つを防ぐ処理もコードに入れます。

## 今日のゴール

Day 17 を終えるとログインした人は自分の入っているプロジェクトの一覧と詳細を画面で見られます。メンバーでない人が詳細の URL を開くと、中身の代わりに「403 アクセスできません」の画面が出ます。

![hanako でログインして開いたプロジェクトの詳細](./screenshots/day17/detail.png)

- [ ] `app/routes/project.py` を作って権限を確かめる関数と一覧・詳細のビュー関数を書く
- [ ] `app/templates/project/list.html` に一覧の画面を書く
- [ ] `app/templates/project/detail.html` に詳細の画面を書く
- [ ] `app/__init__.py` に 2 つのフィルターを足して `project_bp` を登録する
- [ ] `flask run --debug` で hanako と taro の 2 人で開いて見え方の違いを確かめる
- [ ] 4 つのファイルを commit にする

## なぜこれをやるのか

Day 13 までにアプリは来た人が taro だと確かめられるようになりました。これを認証と呼びます。今日足すのはその次の「taro はこのプロジェクトを見てよいか」の判定です。こちらは認可（にんか）と呼びます。

```mermaid
flowchart LR
    A["/projects/1/ を開く"] --> B{"ログインしているか<br>（認証）"}
    B -->|いいえ| C["ログイン画面へ"]
    B -->|はい| D{"このプロジェクトを<br>見てよいか（認可）"}
    D -->|いいえ| E["403 アクセスできません<br>の画面を返す"]
    D -->|はい| F["詳細の画面を返す"]
```

認証は `@login_required` が受け持ちます。認可の答えはプロジェクトごとに違います。だから関数を 1 つ書いて判定させます。

画面に出す値にも気を配ります。プロジェクトの説明は利用者が打った文字です。そこに入った HTML のタグはタグとして働かせずに文字のまま出す必要があります。Jinja は `<` を `&lt;` に直す処理を初めから自動で行います。今日は改行を `<br>` に変える自作のフィルターを書きます。そのフィルターで Jinja のこの処理を止めてしまわない書き方を覚えます。

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| 認可 | にんか | ログインした人がその操作をしてよいかを判定すること。今日は `check_project_access` 関数 | 学校の部室の鍵。生徒証で生徒だと分かっても鍵を借りられるのはその部の部員だけ |
| テンプレートフィルター | テンプレートフィルター | `{{ 値\|名前 }}` の形で画面に出す前の値を作り変える関数 | 料理の盛り付け。中身は同じでも皿に載せる前に切り分ける |
| XSS と自動エスケープ | エックスエスエス・じどうエスケープ | XSS は打たれた文字に HTML の命令を混ぜてほかの人の画面で動かす攻撃。自動エスケープは `<` を `&lt;` のような無害な文字に直す Jinja の働き | 掲示板に貼られた紙。紙に「この掲示板をはがせ」と書いてあっても読む人は命令として従わない |

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | 一覧と詳細のビューを書く | 30分 |
| Step 2 | 一覧画面を書く | 18分 |
| Step 3 | 詳細画面を書く | 20分 |
| Step 4 | フィルターを足し、project_bp を登録する | 17分 |
| Step 5 | flask run で画面を開いて確かめる | 10分 |
| Step 6 | git add と git commit でこの Day の終わりを残す | 3分 |

**合計時間**: 約 98 分です。

表の分は手を動かす時間です。今日は写すコードが 141 行あります。読む時間とエラーを直す時間で 40 分ほどを足してください。全部で約 138 分です。2 回に分けるなら Step 1 の確認が終わったところで区切れます。

### Step 1: 一覧と詳細のビューを書く（30分）

`app/routes/project.py` を新しく作って関数を 3 つ書きます。権限を確かめる関数・一覧のビュー関数・詳細のビュー関数です。1 つのファイルに 81 行あります。5 つのブロックに分けて書きます。

```text
redmine-clone/
└── app/
    └── routes/
        ├── main.py
        ├── project.py   ← 今作る
        └── user.py
```

#### 1 つ目のブロック: 読み込む部品と project_bp

```python
# filepath: app/routes/project.py
from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    url_for,
)
from flask_login import current_user, login_required

from app import db
from app.models.project import Project
from app.models.task import Task, TaskStatus
from app.models.user import User

project_bp = Blueprint("project", __name__, url_prefix="/projects")
```

`url_prefix="/projects"` は「このファイルの URL は全部 `/projects` から始める」という指定です。ビュー関数に `@project_bp.route("/")` と書くと URL は `/projects/` になります。

`from flask import (` から `)` までは、読み込む名前が多いので 1 行に 1 つずつ並べた書き方です。Day 12 の `user.py` と同じ形です。

`current_app`・`flash`・`redirect`・`url_for` と `User` は今日は使いません。`current_app`・`flash`・`redirect`・`url_for` は Day 18 でこのファイルに作成・編集・削除を足すとき、`User` は Day 22 でメンバーを足す画面を書くときに使います。VS Code が薄い色で出しても、そのまま進みます。

#### 2 つ目のブロック: 見てよいかを判定する関数

```python
# filepath: app/routes/project.py
# ◆ project_bp を置き換え
project_bp = Blueprint("project", __name__, url_prefix="/projects")


def check_project_access(project):
    if not current_user.is_authenticated:
        return False

    # 管理者またはプロジェクト作成者はアクセス可能
    if current_user.is_admin or project.created_by == current_user.id:
        return True

    # プロジェクトメンバーもアクセス可能
    for member in project.members:
        if member.id == current_user.id:
            return True

    return False
```

`# ◆ project_bp を置き換え` は「`project_bp = …` の行を、このコードで置き換える」という印です。この行は打ちません。コードの 1 行目は今ある行と同じなのでそのまま残し、その下に空行を 2 行あけて `def check_project_access(project):` から書きます。

この関数は「今ログインしている人はこのプロジェクトを見てよいか」に `True` か `False` で答えます。上から順に 3 つの条件を見ます。1 つ目に当たれば `False`、2 つ目か 3 つ目に当たれば `True` を返して抜けます。

| 順 | 条件 | 当たる人 |
|----|------|---------|
| 1 | `not current_user.is_authenticated` | ログインしていない人。`False` で断る |
| 2 | `current_user.is_admin` か `project.created_by == current_user.id` | 管理者かプロジェクトを作った人 |
| 3 | `project.members` の中に同じ `id` の人がいる | メンバー |

判定はビュー関数の中へ直接書かずに別の関数へ分けました。今日の詳細の画面と Day 22 のメンバーの画面の 2 か所で「このプロジェクトを見てよいか」を確かめるからです。同じ判定を何か所にも書いておくと直すときに 1 か所だけ直し忘れることがあります。直し忘れた画面からは見せてはいけない人にも中身が見えてしまいます。関数にしておけば直すのは 1 か所です。

#### 3 つ目のブロック: 一覧のビュー関数

```python
# filepath: app/routes/project.py
# ◆ check_project_access の後に追加
@project_bp.route("/")
@login_required
def list_projects():
    # 現在のユーザーがアクセスできるプロジェクトを取得（管理者は全件、それ以外は自分がメンバーのプロジェクト）
    query = db.select(Project)
    if not current_user.is_admin:
        query = query.filter(Project.members.any(id=current_user.id))
    projects = db.session.execute(query.order_by(Project.name)).scalars().all()

    return render_template("project/list.html", projects=projects)
```

`check_project_access` の下に空行を 2 行あけて書きます。

`Project.members.any(id=current_user.id)` は「メンバーの中にこの `id` の人が 1 人でもいるプロジェクト」という探す条件です。SQLAlchemy が中間テーブル `project_members` を通って探す命令を組み立てます。一覧には自分がメンバーとして入っているプロジェクトだけが名前の順に並びます。ただし管理者だけは `is_admin` でこの絞り込みを飛ばすので、全部のプロジェクトが並びます。Day 19 でタスクの作成画面に並べるプロジェクトを集めるときも、同じ考え方で管理者だけ絞り込みを飛ばします。管理者はどのプロジェクトも詳細・編集・削除ができるので、一覧からたどれないとその権限を使う道がありません。

一覧では `check_project_access` を呼びません。探す条件で初めから絞れば表から読む行が少なくて済みます。全部のプロジェクトを取ってから 1 つずつ確かめるより速く終わります。

この条件はメンバーしか見ていません。作成者でもメンバーに入っていなければ一覧には出ません。詳細は `check_project_access` の 2 つ目の条件で開けます。それでも一覧からはたどれません。だからプロジェクトを作るときは作った人もメンバーに入れます。Day 18 で作る作成の画面も作った人をメンバーに入れます。

#### 4 つ目のブロック: 詳細のビュー関数（前半）

```python
# filepath: app/routes/project.py
# ◆ list_projects の後に追加
@project_bp.route("/<int:project_id>")
@project_bp.route("/<int:project_id>/")
@login_required
def detail(project_id):
    project = db.get_or_404(Project, project_id)

    # アクセス権限をチェック
    if not check_project_access(project):
        abort(403)

    # プロジェクトのタスク一覧を取得
    query = db.select(Task).filter_by(project_id=project_id)
    tasks = db.session.execute(query.order_by(Task.created_at.desc())).scalars().all()
```

`list_projects` の下に空行を 2 行あけて書きます。

`<int:project_id>` は URL の一部を引数として受け取る書き方です。`/projects/3/` を開くと `project_id` に数の `3` が入ります。`int:` は「数だけを受け取る」という指定です。`/projects/abc/` のような数でない URL は 404 になります。そのとき `detail` 関数は呼ばれません。`route` を 2 つ重ねたのは URL の最後の `/` の有無で画面が変わらないようにするためです。

関数の中は 3 段です。

1. `db.get_or_404` でプロジェクトを 1 つ取り出す。無い番号なら 404 の画面にする
2. `check_project_access` が `False` なら `abort(403)` で 403 の画面にする
3. そのプロジェクトのタスクを作った時刻の新しい順に取り出す

2 が 1 より後ろにある順番には意味があります。権限を確かめるにはプロジェクトの作成者とメンバーを知る必要があるからです。

`abort` は渡した番号のエラーをその場で起こす Flask の関数です。名前は Day 7 で紹介しました。使うのは今日が初めてです。Python ではエラーが起きた行で関数が止まり、下の行には進みません。だから `abort(403)` の後に `return` は要りません。起きた 403 は Day 7 で登録した `render_error` に届き、`403 アクセスできません` の画面になります。

見てよい人でなければ、画面そのものを出しません。この教材のアプリは断り方を 2 つに分けています。

| 場面 | 断り方 | 例 |
|---|---|---|
| 画面を開こうとした | `abort(403)` で 403 の画面 | 今日の詳細、Day 18 の編集の画面 |
| ボタンを押して処理を頼んだ | `flash` で知らせを積み、そのデータの詳細の画面へ送る | Day 18 の削除 |

画面を開こうとした人に見せられる中身はありません。だから 403 の画面で「見る権限が無い」ことをそのまま伝えます。ボタンの処理を断ったときは、そのデータの詳細の画面に戻れば、知らせを読んで別の操作を選べます。

#### 5 つ目のブロック: 詳細のビュー関数（後半）

```python
# filepath: app/routes/project.py
# ◆ detail を置き換え
    # ...
    tasks = db.session.execute(query.order_by(Task.created_at.desc())).scalars().all()

    # 基本的な統計情報を計算
    total_tasks = len(tasks)
    # Enum で厳密比較（数値マジックナンバー排除）
    done_tasks = sum(1 for task in tasks if task.status == TaskStatus.DONE)
    in_progress_tasks = sum(
        1 for task in tasks if task.status == TaskStatus.IN_PROGRESS
    )

    stats = {
        "total_tasks": total_tasks,
        "done_tasks": done_tasks,
        "in_progress_tasks": in_progress_tasks,
        "completion_rate": ((done_tasks / total_tasks * 100) if total_tasks > 0 else 0),
        # 作業時間の合計（time_spent は分）
        "total_minutes": sum(task.time_spent or 0 for task in tasks),
    }

    return render_template(
        "project/detail.html", project=project, tasks=tasks, statistics=stats
    )
```

`# ...` は「ここまでの行は今のまま」という印です。この行は打ちません。4 つ目のブロックの最後の `tasks = …` の行の下に空行を 1 行あけて `# 基本的な統計情報を計算` から続けます。

取り出したタスクから画面の上に出す数を 5 つ作って辞書 `stats` にまとめます。

| キー | 中身 |
|------|------|
| `total_tasks` | タスクの数。`len(tasks)` |
| `done_tasks` | 状態が「完了」のタスクの数 |
| `in_progress_tasks` | 状態が「進行中」のタスクの数 |
| `completion_rate` | 完了の割合（0〜100）。タスクが 0 件なら 0 |
| `total_minutes` | 作業時間（分）の合計 |

`sum(1 for task in tasks if …)` は条件に合うタスク 1 つにつき `1` を足して数を出す書き方です。Day 7 で読んだ内包表記の `[]` を外した形です。

条件の `task.status == TaskStatus.DONE` は Day 15 で作った Enum の値と比べています。文字の `"done"` と書いても今は同じ結果になります。違いは打ち間違えたときに出ます。`TaskStatus.DOEN` と打つと詳細の画面を開いた時点で `AttributeError` が出て気づけます。文字で `"doen"` と打った場合はエラーが出ません。完了の数が黙って 0 になります。コードの上のコメントの「マジックナンバー排除」は「意味の分からない値を直接書かない」という意味です。

`completion_rate` の `if total_tasks > 0 else 0` はタスクが 0 件のときに `0 / 0` の割り算をしないための条件です。0 で割ると Python は `ZeroDivisionError` で止まります。作ったばかりのプロジェクトはタスクが 0 件です。この条件が無いと詳細の画面が開けません。

`time_spent or 0` は作業時間が空（`None`）のタスクを 0 分として足すための書き方です。

#### 確認方法

`project_bp` はまだアプリに登録していません。画面はまだ開けません。代わりに `flask shell` で `check_project_access` を直接呼びます。hanako と taro で答えが変わることを確かめます。

まず確かめに使うプロジェクトを 1 つ入れます。`poetry run flask shell` を開いて `>>>` の後ろを 1 行ずつ打ちます。

```text
>>> from app.models.task import Task, TaskStatus
>>> taro = db.session.execute(db.select(User).filter_by(name="taro")).scalar_one()
>>> hanako = db.session.execute(db.select(User).filter_by(email="hanako@example.com")).scalar_one()
>>> p = Project(name="社内報の作成", description="11月号の記事を集める\n<b>締め切り</b>は20日", creator=hanako)
>>> p.add_member(hanako)
>>> db.session.add(p)
>>> db.session.add(Task(title="表紙の写真を選ぶ", project=p, creator=hanako, status=TaskStatus.DONE, time_spent=90))
>>> db.session.add(Task(title="記事の割り付け", project=p, creator=hanako, time_spent=45))
>>> db.session.commit()
>>> p.id
1
```

hanako が作ってメンバーにも入れたプロジェクトです。`p.add_member(hanako)` の行は一覧へ出すために打ちます。一覧の探す条件はメンバーしか見ないからです。タスクは 2 つ付けました。1 つは完了で 90 分、もう 1 つは未着手で 45 分です。説明には改行の `\n` と、わざと入れた `<b>` のタグがあります。この説明は Step 3 と Step 5 で使います。

`p.id` は `1` になります。Day 16 の終わりにプロジェクトの表を空に戻したからです。空の表に入れた最初の行には `1` が付きます。Step 5 ではこの `1` を URL に使います。

1 行目の import で読むのは `TaskStatus` のためです。`Task`・`Project`・`User` は Day 16 で見たとおり `flask shell` が最初から用意しています。

続けて同じ `flask shell` で判定を呼びます。

```text
>>> from flask_login import login_user, logout_user
>>> from app.routes.project import check_project_access
>>> ctx = app.test_request_context("/")
>>> ctx.push()
>>> login_user(hanako)
True
>>> check_project_access(p)
True
>>> logout_user()
True
>>> login_user(taro)
True
>>> check_project_access(p)
False
>>> ctx.pop()
>>> exit()
```

![flask shell で hanako と taro の判定を見た結果](./screenshots/day17/s1-access.png)

`app.test_request_context("/")` と `push()` は Day 10 で使った「ブラウザから開いたときと同じ状態」を作る書き方です。`current_user` はこの状態の中でしか読めません。

hanako が `True` になったのは判定の 2 つ目の条件です。`p` は `creator=hanako` で作ったので `project.created_by == current_user.id` が当たります。3 つ目のメンバーの条件までは進みません。taro は作成者ではなく、メンバーにも入っていません。3 つの条件のどれにも当たらないので最後の `return False` に着きます。

#### 確認ポイント

- `p.id` に `1` が出る（入れたプロジェクトに番号が付いた）
- hanako の `check_project_access(p)` が `True`、taro が `False` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ImportError: cannot import name 'check_project_access' from 'app.routes.project'` | `project.py` を保存していないか、関数の名前を打ち間違えた | 保存してから `exit()` で閉じて `flask shell` を開き直す。プロジェクトはもう入っている。`from app.models.task …` から `p.id` までは打ち直さない（打ち直すと同じ名前のプロジェクトが 2 つになる）。`taro = …` と `hanako = …` の 2 行と `p = db.session.get(Project, 1)` を打って `p` を取り出す。その後で `from flask_login …` から打つ |
| `IndentationError: unexpected indent` | 2 つ目以降のブロックの行頭の空白がずれた | `def` の行を行頭から書く。中の行は空白 4 つにそろえる |
| `AttributeError: 'NoneType' object has no attribute 'is_authenticated'` | `ctx.push()` を打つ前に `check_project_access` を呼んだ。この状態の外では `current_user` が `None` になる | `ctx = app.test_request_context("/")` と `ctx.push()` を打ってから呼ぶ |
| `NameError: name 'TaskStatus' is not defined` | 1 行目の `from app.models.task import …` を打っていない。`status=TaskStatus.DONE` の行で止まる | `from app.models.task import Task, TaskStatus` を打つ。続けてエラーになった `db.session.add(Task(…))` の行から打つ。その前の行は打ち直さない |

### Step 2: 一覧画面を書く（18分）

`app/templates/project/list.html` を作ってプロジェクトを表に並べる画面を書きます。Step 1 の `list_projects` が `render_template("project/list.html", projects=projects)` で呼ぶテンプレートです。

```text
redmine-clone/
└── app/
    └── templates/
        ├── base.html
        └── project/
            └── list.html   ← 今作る（project フォルダも今作る）
```

#### 1 つ目のブロック: 見出しと表の枠

```jinja
{# filepath: app/templates/project/list.html #}
{% extends "base.html" %} {% block title %}プロジェクト一覧{% endblock %}
{% block content %}
<div class="page">
  <div class="page-header">
    <h1 class="page-title">プロジェクト一覧</h1>
  </div>
  <table class="table table-hover table-card">
    <thead>
      <tr><th>プロジェクト名</th><th>説明</th><th>ステータス</th><th>作成日</th><th></th></tr>
    </thead>
    <tbody>
    </tbody>
  </table>
</div>
{% endblock %}
```

1 行目の `{# filepath: … #}` の行は打ちません。

見出しを囲む `page-header` の `<div>` は、見出しを左、ボタンを右に並べる配布の `tokens.css` の class です。見出しの `page-title` は見出しの大きさと太さを決めます。今日はボタンがありません。Day 18 で右側に「新規プロジェクト」のボタンを足します。表の見出しの最後の空の `<th></th>` も Day 18 で編集・削除のボタンを置く列です。

`<table>` の `table-card` は、表そのものを白い面・枠・角の丸みのカードにする `tokens.css` の class です。表を `<div>` で囲まなくても、class を 1 つ足すだけでカードの見た目になります。

#### 2 つ目のブロック: 表の中身

```jinja
{# filepath: app/templates/project/list.html #}
{# ◆ block content を置き換え #}
{# ... #}
    <tbody>
      {% for project in projects %}
      <tr>
        <td><a href="{{ url_for('project.detail', project_id=project.id) }}">{{ project.name }}</a></td>
        <td>{{ project.description|truncate(50) }}</td>
        <td><span class="status-badge status-{{ 'success' if project.status == 'completed' else 'primary' }}">{{ "完了" if project.status == "completed" else "進行中" }}</span></td>
        <td>{{ project.created_at.strftime('%Y-%m-%d') }}</td>
      </tr>
      {% else %}
      <tr><td colspan="5" class="text-muted">プロジェクトはまだありません。</td></tr>
      {% endfor %}
    </tbody>
{# ... #}
```

`{# ... #}` は打たない印です。1 つ目のブロックの `<tbody>` と `</tbody>` の間に `{% for project in projects %}` から `{% endfor %}` までの 10 行を入れます。

`{% for %}` に `{% else %}` を書くと `projects` が空のときだけ `else` の下の行が出ます。プロジェクトに入っていない人には「プロジェクトはまだありません。」の 1 行が出ます。`colspan="5"` は 1 つのマスを 5 列分の幅につなげる指定です。

`|` の右に書いた `truncate(50)` がテンプレートフィルターです。左の値を受け取って作り変えた値を画面に出します。

| 書き方 | 出るもの |
|--------|---------|
| `project.description\|truncate(50)` | 説明の先頭 50 文字ほど。長い説明は切って最後に `...` を付ける |
| `project.created_at.strftime('%Y-%m-%d')` | 作った日時を `2026-10-31` の形の文字にする。これはフィルターでなく日時のメソッド。時刻は Day 15 で見た世界標準時（UTC）で入っている。だから日本の朝 9 時より前に入れたプロジェクトは前の日の日付で出る |
| `"完了" if … else "進行中"` | 状態の `completed` を「完了」、それ以外を「進行中」にする |

フィルターは Jinja に初めから入っているものが多くあります。`{{ projects|length }}` と書けば一覧の件数が出ます。Step 4 では入っていないフィルターを 2 つ自分で作ります。

#### 確認方法

`project_bp` を登録するのは Step 4 です。まだ画面は開けません。テンプレートの書き間違いだけを先に確かめます。`poetry run flask shell` を開いて 1 行打ちます。

```text
>>> app.jinja_env.get_template("project/list.html")
<Template 'project/list.html'>
>>> exit()
```

`get_template` はテンプレートのファイルを読んで Jinja の文法で読めるかを確かめます。`{% endfor %}` の閉じ忘れのような書き間違いはここでエラーになります。`<Template 'project/list.html'>` が出れば読めています。

```mermaid
flowchart LR
    A["list_projects<br>（Step 1）"] -->|projects を渡す| B["list.html<br>（Step 2）"]
    B --> C{"projects が空か"}
    C -->|空でない| D["1 件ごとに<br>表の行を出す"]
    C -->|空| E["まだありません<br>の 1 行を出す"]
```

#### 確認ポイント

- `get_template("project/list.html")` が `<Template 'project/list.html'>` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateNotFound: project/list.html` | `templates` の下に `project` フォルダを作っていないか、ファイルの名前が違う | `app/templates/project/list.html` の場所と名前を見直す |
| `jinja2.exceptions.TemplateSyntaxError: Unexpected end of template.` | `{% endfor %}` か `{% endblock %}` を書き忘れた | 2 つ目のブロックと見比べて足す |

### Step 3: 詳細画面を書く（20分）

`app/templates/project/detail.html` を作って 1 つのプロジェクトの名前・説明・タスクの数を出す画面を書きます。Step 1 の `detail` が `statistics=stats` で渡した辞書をここで使います。

```text
redmine-clone/
└── app/
    └── templates/
        └── project/
            ├── detail.html   ← 今作る
            └── list.html
```

#### 1 つ目のブロック: 名前と説明

```jinja
{# filepath: app/templates/project/detail.html #}
{% extends "base.html" %} {% block title %}{{ project.name }}{% endblock %}
{% block content %}
<div class="page">
  <nav class="breadcrumb">
    <a class="breadcrumb-item" href="{{ url_for('main.index') }}">ホーム</a>
    <a class="breadcrumb-item" href="{{ url_for('project.list_projects') }}">プロジェクト一覧</a>
    <span class="breadcrumb-item active">{{ project.name }}</span>
  </nav>

  <div class="page-header">
    <h1 class="page-title">
      {{ project.name }} <span class="status-badge status-{{ 'success' if project.status == 'completed' else 'primary' }}">{{ "完了" if project.status == "completed" else "進行中" }}</span>
    </h1>
    <div class="page-actions">
    </div>
  </div>

  <div class="panel">
    {{ project.description|default('説明なし', true)|nl2br }}
  </div>
</div>
{% endblock %}
```

`<nav class="breadcrumb">` はパンくずリスト（今いる画面までの道筋を「ホーム / プロジェクト一覧 / 社内報の作成」のように並べたリンク）です。一覧へ戻るリンクをここに置きます。

中が空の `<div class="page-actions">` は、Day 22 でメンバー・編集・削除のボタンを置く場所です。`page-actions` は中のボタンを横に並べて間を空ける `tokens.css` の class です。

見出しの横の状態の札は、一覧と同じ `status-badge` です。説明を囲む `<div class="panel">` の `panel` は、文章を白い面で囲む `tokens.css` の class です。明日の Day 18 で作る編集と削除のボタンは、プロジェクトの一覧の各行に並べます。

説明の行は 2 つのフィルターを左から順に通します。

| 順 | フィルター | していること |
|----|-----------|-------------|
| 1 | `default('説明なし', true)` | 説明が空なら「説明なし」に置き換える。`true` を付けると `None` だけでなく空の文字 `""` も置き換える |
| 2 | `nl2br` | 改行を `<br>` に変える。Step 4 で自分で作るフィルター |

HTML では文字の中の改行は画面で空白 1 つになります。改行の位置に `<br>` のタグを置くと画面でも改行として見えます。

#### 2 つ目のブロック: タスクの数と進み具合

```jinja
{# filepath: app/templates/project/detail.html #}
{# ◆ block content を置き換え #}
{# ... #}
    {{ project.description|default('説明なし', true)|nl2br }}
  </div>

  <p class="text-muted">
    総タスク {{ statistics.total_tasks }} 件 ／ 完了 {{ statistics.done_tasks }} 件 ／
    進行中 {{ statistics.in_progress_tasks }} 件 ／ 総作業時間 {{ statistics.total_minutes|format_time }}
  </p>
  <div class="progress progress-labeled mb-4">
    <div class="progress-bar bg-success" style="width: {{ statistics.completion_rate }}%">
      {{ "%.1f"|format(statistics.completion_rate) }}%
    </div>
  </div>
</div>
{# ... #}
```

説明の `</div>` といちばん外側の `</div>` の間に空行を 1 行あけて `<p>` から 9 行を入れます。

| 書き方 | 出るもの |
|--------|---------|
| `statistics.total_minutes\|format_time` | 分の数を `2:15` のような「時間:分」の形にする。Step 4 で作るフィルター |
| `"%.1f"\|format(statistics.completion_rate)` | 割合を小数点以下 1 けたの文字にする。`50` なら `50.0` |
| `style="width: {{ … }}%"` | 緑の帯の幅を完了の割合にする |

`progress` と `progress-bar` は帯グラフを描く Bootstrap の class です。幅を割合にした `<div>` で進み具合を見せられます。グラフの部品を足す必要はありません。

外側の `<div>` に足した `progress-labeled` は配布の `tokens.css` の class で、帯を白いカードに入れ、中の数字（`42.9%` など）を帯の上に大きく出します。カードの左上の「完了率」の小さな見出しも、この class が CSS で付ける文字です。テンプレートには書きません。

#### 確認方法

Step 2 と同じく `poetry run flask shell` でテンプレートを読みます。

```text
>>> app.jinja_env.get_template("project/detail.html")
Traceback (most recent call last):
  …（途中の行は省いています）
jinja2.exceptions.TemplateAssertionError: No filter named 'nl2br'.
>>> exit()
```

`No filter named 'nl2br'.` は `nl2br` の名前で登録されたフィルターが見当たらないときのエラーです。Jinja はテンプレートを読む段階で使われているフィルターがそろっているか調べます。`nl2br` と `format_time` は Jinja に無い名前です。Step 4 で作るまではここで止まります。

このエラーが出たことはファイルの文法が正しく読めた印でもあります。`{% endblock %}` の閉じ忘れがあれば `nl2br` を調べる前の段階で `TemplateSyntaxError` が出ます。

#### 確認ポイント

- `get_template("project/detail.html")` のエラーが `No filter named 'nl2br'.` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateSyntaxError: Unexpected end of template.` | `{% endblock %}` を書き忘れた | 1 つ目のブロックの最後の行と見比べて足す |
| `jinja2.exceptions.TemplateNotFound: project/detail.html` | ファイルを `templates/project/` の外に作った | `app/templates/project/detail.html` に置き直す |
| `No filter named 'nl2bf'.` のように名前が少し違う | フィルターの名前を打ち間違えた | `nl2br`（エヌ・エル・ツー・ビー・アール）に直す |

### Step 4: フィルターを足し、project_bp を登録する（17分）

Step 3 で使った 2 つのフィルターを `app/__init__.py` の `create_app` の中に作ります。同じ `create_app` で `project_bp` も登録します。4 つのブロックに分けて書きます。

#### 1 つ目のブロック: markupsafe を読む

```python
# filepath: app/__init__.py
# ◆ import に追加
from flask_wtf.csrf import CSRFProtect
from markupsafe import Markup, escape
from sqlalchemy.orm import DeclarativeBase
```

前後の 2 行は今ある行です。足す場所の目印にします。間の `from markupsafe import Markup, escape` の 1 行を足します。

markupsafe は Jinja が自動エスケープに使っている部品です。Flask と一緒に入っています。`poetry add` は要りません。

| 名前 | していること |
|------|-------------|
| `escape(文字)` | `<` を `&lt;`、`>` を `&gt;` のように HTML のタグとして働く文字を無害な文字に直す |
| `Markup(文字)` | 「この文字は安全な HTML です」と印を付ける。Jinja は印の付いた文字をエスケープせずにそのまま出す |

#### 2 つ目のブロック: nl2br フィルター

```python
# filepath: app/__init__.py
# ◆ create_app を置き換え
    # ...
        setup_logging(app)

    # nl2brフィルターの追加
    @app.template_filter("nl2br")
    def nl2br_filter(text):
        if not text:
            return ""
        # 先に escape してから <br> を足す。escape しないまま Markup にすると、
        # 入力に含まれる <script> がそのまま HTML として出てしまう
        lines = str(text).split("\n")
        return Markup("<br>").join(escape(line) for line in lines)
    from app.routes.main import main_bp
    # ...
```

`setup_logging(app)` の行と `from app.routes.main import main_bp` の行の間に入れます。`setup_logging(app)` の下に空行を 1 行あけて `# nl2brフィルターの追加` から 9 行を書きます。最後の行の後ろには空行をあけません。すぐ下に `from app.routes.main …` の行が続きます。

`@app.template_filter("nl2br")` はすぐ下の関数を `nl2br` という名前のフィルターとして Jinja に登録するデコレーターです。テンプレートの `{{ 値|nl2br }}` はこの関数を `nl2br_filter(値)` の形で呼びます。

関数の中でしていることを Step 1 で入れた説明で追います。

```mermaid
flowchart TD
    A["11月号の記事を集める\n&lt;b&gt;締め切り&lt;/b&gt;は20日"] -->|"split で改行ごとに分ける"| B["11月号の記事を集める<br>（1 行目）"]
    A --> C["&lt;b&gt;締め切り&lt;/b&gt;は20日<br>（2 行目）"]
    B -->|escape| D["そのまま"]
    C -->|escape| E["&amp;lt;b&amp;gt;締め切り&amp;lt;/b&amp;gt;は20日"]
    D --> F["Markup の br で<br>つないで返す"]
    E --> F
```

順番が大事です。先に 1 行ずつ `escape` で無害にしてから `Markup("<br>")` でつなぎます。`<br>` は自分で書いた安全なタグです。だから `Markup` の印を付けて HTML として働かせます。

逆の順で書くと利用者が打った `<script>` のタグがそのまま動きます。`Markup(text.replace("\n", "<br>"))` と書けば短く済みます。でもこの形は利用者が打った `<script>` にまで「安全」の印を付けます。Jinja は印の付いた文字をエスケープしません。その結果 `<script>` が命令としてブラウザで動きます。これが XSS（クロスサイトスクリプティング）です。

テンプレートで `{{ project.description|safe }}` と書いても同じことが起きます。`safe` は「エスケープしない」という Jinja のフィルターです。利用者が打った文字に `|safe` を使わないでください。

#### 3 つ目のブロック: format_time フィルター

```python
# filepath: app/__init__.py
# ◆ create_app を置き換え
    # ...
        return Markup("<br>").join(escape(line) for line in lines)

    # 時間フォーマット用フィルター
    @app.template_filter("format_time")
    def format_time_filter(minutes):
        if not minutes:
            return "0:00"
        minutes = int(
            minutes
        )  # time_spent は Float 列なので、表示の前に整数の分にそろえる
        hours = minutes // 60
        mins = minutes % 60
        return f"{hours}:{mins:02d}"
    from app.routes.main import main_bp
    # ...
```

2 つ目のブロックの `return Markup(…)` の行の下に空行を 1 行あけて `# 時間フォーマット用フィルター` から 11 行を書きます。ここも最後の行の後ろに空行はあけません。

分の数を「時間:分」の文字にします。135 分を例に追います。

| 行 | 135 のとき | していること |
|----|-----------|-------------|
| `int(minutes)` | `135` | 作業時間の列は小数も入る型。だから整数の分にそろえる |
| `minutes // 60` | `2` | 60 で割った商。時間 |
| `minutes % 60` | `15` | 60 で割った余り。分 |
| `f"{hours}:{mins:02d}"` | `2:15` | `:02d` は 2 けたにそろえて左を 0 で埋める指定。5 分なら `05` |

`if not minutes:` は `None` と `0` のどちらでも `"0:00"` を返すための条件です。作業時間の無いタスクだけのプロジェクトでも画面が開けます。

`int(` の後ろで改行している 3 行は `minutes = int(minutes)` と同じ 1 つの文です。行の最後のコメントが長いので括弧の中で折り返して 1 行を短くしてあります。Python は括弧が閉じるまでを 1 つの文として読みます。

#### 4 つ目のブロック: project_bp の登録

```python
# filepath: app/__init__.py
# ◆ create_app を置き換え
    # ...
    from app.routes.main import main_bp
    from app.routes.project import project_bp
    from app.routes.user import user_bp
    # ...
    app.register_blueprint(user_bp)
    app.register_blueprint(project_bp)

    return app
```

2 か所に 1 行ずつ足します。1 行目の `from app.routes.project import project_bp` は `main_bp` と `user_bp` の import の間です。2 行目の `app.register_blueprint(project_bp)` は `app.register_blueprint(user_bp)` の下です。Day 12 で `user_bp` を登録したときと同じ 2 行の組です。

#### 確認方法

登録した URL を `flask routes` で見ます。

```text
poetry run flask routes
```

```text
Endpoint               Methods    Rule
---------------------  ---------  ---------------------------
main.index             GET        /
project.detail         GET        /projects/<int:project_id>/
project.detail         GET        /projects/<int:project_id>
project.list_projects  GET        /projects/
static                 GET        /static/<path:filename>
```

この後に `user.` で始まる行が続きます。`project.` で始まる 3 行が今日の URL です。`project.detail` が 2 行あるのは Step 1 で `route` を 2 つ重ねたからです。

続けて `poetry run flask shell` でフィルターを直接呼びます。`app.jinja_env.filters` はフィルターの名前と関数を並べた辞書です。

```text
>>> nl2br = app.jinja_env.filters["nl2br"]
>>> nl2br("11月号の記事を集める\n<b>締め切り</b>は20日")
Markup('11月号の記事を集める<br>&lt;b&gt;締め切り&lt;/b&gt;は20日')
>>> format_time = app.jinja_env.filters["format_time"]
>>> format_time(135)
'2:15'
>>> format_time(None)
'0:00'
>>> app.jinja_env.get_template("project/detail.html")
<Template 'project/detail.html'>
>>> exit()
```

![flask routes とフィルターを呼んだ結果](./screenshots/day17/s4-filters.png)

`nl2br` の結果では改行の位置が `<br>` になっています。打った `<b>` は `&lt;b&gt;` に直っています。ブラウザは `&lt;` を `<` の文字として画面に見せます。タグとしては扱いません。Step 3 でエラーになった `detail.html` もフィルターができたので読めるようになりました。

#### 確認ポイント

- `flask routes` に `project.list_projects` と `project.detail` が出る
- `nl2br(…)` の結果に `<br>` と `&lt;b&gt;` が入る
- `format_time(135)` が `'2:15'`、`format_time(None)` が `'0:00'` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `NameError: name 'Markup' is not defined` | 1 つ目のブロックの import を足していない | `from markupsafe import Markup, escape` を足す |
| `flask routes` に `project.` の行が出ない | 4 つ目のブロックの `register_blueprint(project_bp)` を足していない | `app.register_blueprint(user_bp)` の下に足す |
| `KeyError: 'format_time'` | `@app.template_filter("format_time")` の名前を打ち間違えた | デコレーターの中の名前を `format_time` に直す |
| `IndentationError: unindent does not match any outer indentation level` | フィルターの `def` の行頭が `create_app` の中の行とそろっていない | `@app.template_filter` と `def` の行頭を空白 4 つにする |

### Step 5: flask run で画面を開いて確かめる（10分）

メンバーかどうかで見え方が変わることを hanako と taro の 2 人で開いて確かめます。`poetry run flask run --debug` で起動します。

ナビにはまだプロジェクトへのリンクがありません。URL はアドレスバーに打ちます。

#### hanako で開く

Day 16 の最後に taro でログインしました。ブラウザを開いたままなら、ナビの右端に `taro` と「ログアウト」が出ています。この状態で `/login` を開いても、Day 12 の `login` がトップページへ送り返すので、はなこに切り替わりません。先にログアウトします。

1. `http://127.0.0.1:5000/` を開く。ナビの右端に `taro` と「ログアウト」が出ていたら「ログアウト」を押す（ログイン画面に移り「ログアウトしました。」が出る）。「ログイン」と「登録」が出ていたら「ログイン」を押す
2. ログイン画面で、はなこのメールアドレス `hanako@example.com` とパスワード `aikotoba456` を入れて送る
3. `http://127.0.0.1:5000/projects/` を開く
4. 一覧の「社内報の作成」のリンクを押す

2 の後、ナビの右端が `はなこ` になっていれば切り替わっています。3 は見出し「プロジェクト一覧」の画面で、Step 1 で入れた「社内報の作成」の行が出ます。

![hanako の一覧に社内報の作成の行が出た画面](./screenshots/day17/list.png)

説明の欄に `<b>締め切り</b>` が文字のまま出ています。打った `<b>` は太字のタグとして働いていません。Jinja の自動エスケープが `<` を `&lt;` に直したからです。説明の改行は一覧では空白 1 つになっています。一覧の説明には `nl2br` を通していないからです。

4 は今日のゴールの画像の画面です。見出しの「社内報の作成」の横には、先頭に青い点の付いた丸い札で「進行中」が出ます。その下の白いカードに説明が 2 行で出ます。1 行目と 2 行目の間で折り返したのは `nl2br` が改行を `<br>` にしたからで、2 行目の `<b>` はここでも文字のままです。

その下のカードの上の段には「総タスク 2 件 ／ 完了 1 件 ／ 進行中 0 件 ／ 総作業時間 2:15」が出ます。90 分と 45 分を足した 135 分を `format_time` が `2:15` にしました。下の段には「完了率」の大きな数字で `50.0%` が出て、その下の緑の帯が半分まで伸びています。2 件のうち 1 件が完了だからです。

表の `status` の列に入っているのは `active` です。札では一覧と同じ条件で「進行中」の日本語に直して出しています。

#### taro で開く

右上の「ログアウト」を押してから次の順に開きます。

1. `http://127.0.0.1:5000/login` を開いて `taro@example.com` とパスワード `himitsu123` で送る
2. `http://127.0.0.1:5000/projects/` を開く
3. アドレスバーに `http://127.0.0.1:5000/projects/1/` と打って開く（`1` は Step 1 で `p.id` に出た番号）

2 では表の見出しの下に「プロジェクトはまだありません。」の 1 行だけが出ます。taro は「社内報の作成」のメンバーではないので `list_projects` の探す条件に当たりません。

3 では詳細の画面にならず、「403 アクセスできません」の画面が出ます。

![taro が詳細の URL を開いて 403 アクセスできませんの画面が出た様子](./screenshots/day17/denied.png)

見てよい人でなければ URL を知っていても中身は出ません。これが Step 1 の `check_project_access` の役目です。

```mermaid
sequenceDiagram
    participant B as taro のブラウザ
    participant F as detail 関数
    participant D as データベース
    B->>F: GET /projects/1/
    F->>D: get_or_404 で社内報の作成を読む
    F->>F: check_project_access が False
    F-->>B: 403 アクセスできませんの画面
```

ターミナルには次の記録が出ます。

```text
127.0.0.1 - - [31/Oct/2026 07:21:00] "GET /projects/ HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 07:21:00] "GET /projects/1/ HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 07:21:01] "GET /projects/ HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 07:21:01] "GET /projects/1/ HTTP/1.1" 403 -
```

![hanako と taro で開いたときのターミナルの記録](./screenshots/day17/flask-run.png)

上の 2 行が hanako、下の 2 行が taro です。同じ `/projects/1/` に対して hanako には `200`、taro には `403` が返りました。ログインの行は省いています。時刻はあなたの画面と違います。確かめたら Ctrl+C で止めます。

#### 入れたプロジェクトを消す

確かめに使ったプロジェクトとタスクを消して、表を空に戻します。Day 18 では画面からプロジェクトを作るので、ここで残すと一覧に混ざります。`poetry run flask shell` を開いて 1 行ずつ打ちます。

```text
>>> p = db.session.get(Project, 1)
>>> db.session.delete(p)
>>> db.session.commit()
>>> db.session.execute(db.select(Project)).scalars().all()
[]
>>> db.session.execute(db.select(Task)).scalars().all()
[]
>>> exit()
```

消したのはプロジェクトだけですが、2 件のタスクも消えました。Day 16 で `Project` の `tasks` に `cascade="all, delete-orphan"` を書いたので、プロジェクトを消すとそのタスクも一緒に消えます。最後の 2 つの `[]` は、プロジェクトとタスクの表が空に戻った印です。

#### 確認ポイント

- hanako の `/projects/` に「社内報の作成」の行が出る。説明の `<b>` は文字のまま見える
- hanako の詳細に「総作業時間 2:15」と `50.0%` が出る
- taro の `/projects/` は「プロジェクトはまだありません。」になる
- taro が `/projects/1/` を開くと「403 アクセスできません」の画面が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `/projects/` を開くと「404 ページが見つかりません」の画面になる | Step 4 の `register_blueprint(project_bp)` が無い | Step 4 の 4 つ目のブロックを見直す |
| hanako の一覧に何も出ない | Step 1 の確認方法で `p.add_member(hanako)` を打っていない | `flask shell` で `p = db.session.get(Project, 1)`・`p.add_member(hanako)`・`db.session.commit()` を打つ |
| 詳細で `ZeroDivisionError: division by zero` が出る | `completion_rate` の `if total_tasks > 0 else 0` が無い | Step 1 の 5 つ目のブロックと見比べて足す |
| 説明の `<b>締め切り</b>` が太字になる | `nl2br_filter` で `escape` を通していないか、テンプレートに `\|safe` を書いた | Step 4 の 2 つ目のブロックと見比べ、`escape(line)` の形に直す |
| 消すときに `IntegrityError: NOT NULL constraint failed: task.project_id` が出る | Day 16 の `Project` の `tasks` に `cascade="all, delete-orphan"` が無い | `db.session.rollback()` を打って `exit()` で閉じる。Day 16 の Step 3 の 1 つ目のブロックのとおりに `tasks` へ `cascade="all, delete-orphan"` を足して保存し、`flask shell` を開き直して `p = …` の行から打つ |
| 1 行目の後の `p` が `None` で、`delete` で `UnmappedInstanceError` が出る | 番号 1 のプロジェクトが無い（前に消した） | 最後の 2 行を打ち、どちらも `[]` なら片付けは済んでいる |

### Step 6: git add と git commit でこの Day の終わりを残す（3分）

今日の変更を記録します。先に `git status` で変わったファイルを見ます。

```text
git status
```

```text
On branch main
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   app/__init__.py

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/routes/project.py
	app/templates/project/

no changes added to commit (use "git add" and/or "git commit -a")
```

`app/templates/project/` はフォルダごと新しいので中の 2 つのファイルは 1 行にまとめて出ます。今日は表の形を変えていません。だから `migrations/versions/` の記録ファイルは増えません。

```mermaid
flowchart LR
    A["__init__.py（書き換え）<br>project.py・list.html・detail.html（新しい）"] -->|git add .| B["次の記録に入れるもの"]
    B -->|git commit| C["今日の記録"]
```

```text
git add .
git commit -m "プロジェクトの一覧と詳細の画面とフィルターを足す"
git log --oneline -1
```

```text
[main 38c79d4] プロジェクトの一覧と詳細の画面とフィルターを足す
 4 files changed, 163 insertions(+)
 create mode 100644 app/routes/project.py
 create mode 100644 app/templates/project/detail.html
 create mode 100644 app/templates/project/list.html
38c79d4 プロジェクトの一覧と詳細の画面とフィルターを足す
```

先頭の 7 文字はあなたの画面では違う文字になります。

![git status から git log までの結果](./screenshots/day17/git-commit.png)

#### 確認ポイント

- `git log --oneline -1` に `プロジェクトの一覧と詳細の画面とフィルターを足す` が出る
- `git status` を打ち直すと `nothing to commit, working tree clean` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `4 files changed` ではなく `3 files changed` になる | どれかのファイルを保存していない | 保存してから `git add .` と `git commit` をもう一度打つ |
| `git status` の一覧に `instance/` が出る | 配布の `.gitignore` を書き換えたか消した | 配布の ZIP から `.gitignore` を `redmine-clone` の直下へ戻す |

## 今日手に入れたもの

ログインした人は自分の入っているプロジェクトを一覧と詳細の画面で見られるようになりました。詳細ではタスクの数と作業時間の合計を出します。完了の割合は帯で見せます。

見てよいかの判定は `check_project_access` の 1 か所にまとめました。メンバーでない人には URL を直接打っても中身が出ません。利用者が打った説明は改行だけを `<br>` にします。タグは文字のまま出します。`nl2br` は先に `escape` してから `Markup` でつなぐ順で書きました。だから Jinja が `<` を `&lt;` に直す働きは自作のフィルターを通しても止まりません。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| 認証 | 来た人が誰かを確かめること。`@login_required` とログイン画面が受け持つ |
| 認可 | 確かめた人がその操作をしてよいかを判定すること。今日の `check_project_access` |
| `url_prefix` | Blueprint の URL の頭にそろえて付ける文字。今日は `/projects` |
| `<int:project_id>` | URL の一部を数として受け取ってビュー関数の引数に渡す書き方 |
| `any()` | 関係の相手の中に条件に合う行が 1 つでもあるかを見る探す条件 |
| テンプレートフィルター | `{{ 値\|名前 }}` の形で画面に出す前の値を作り変える関数 |
| `@app.template_filter` | 自分で書いた関数をフィルターとして Jinja に登録するデコレーター |
| `{% for %}` の `{% else %}` | 並べるものが空のときだけ出す行を書く場所 |
| パンくずリスト | 今いる画面までの道筋を並べたリンク |
| XSS | 打たれた文字に HTML の命令を混ぜてほかの人の画面で動かす攻撃 |
| エスケープ | `<` を `&lt;` のようにタグとして働く文字を無害な文字に直すこと |
| `escape` | markupsafe の関数。文字をエスケープした `Markup` を返す |
| `Markup` | 「安全な HTML」の印を付けた文字。Jinja はエスケープせずに出す |
| `\|safe` | エスケープしないで出す Jinja のフィルター。利用者が打った文字には使わない |

## 理解チェック

今日書いたコードと出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. taro が `/projects/1/` を開くと 404 の画面ではなく 403 の画面が出ました。`detail` 関数の中で何が起きましたか。**

A. 番号 1 のプロジェクトは表にあります。だから `db.get_or_404` はプロジェクトを返します。その後の `check_project_access` が `False` を返しました。そこで `abort(403)` が 403 の画面を出しました。

**Q2. `nl2br_filter` の最後の行を `return Markup(str(text).replace("\n", "<br>"))` に変えると Step 5 の詳細の画面はどう変わりますか。**

A. 説明の `<b>締め切り</b>` が太字になります。`escape` を通さずに全体へ `Markup` の印を付けたからです。打たれたタグもそのまま HTML として働きます。`<b>` の代わりに `<script>` が打たれていればその命令が見た人のブラウザで動きます。

**Q3. タスクが 1 つも無いプロジェクトの詳細を開くと総作業時間と帯には何が出ますか。**

A. 総作業時間は `0:00`、帯は幅 0 で `0.0%` が出ます。`total_minutes` は 0 になります。`format_time` の `if not minutes:` が `"0:00"` を返します。`completion_rate` は `if total_tasks > 0 else 0` で 0 になります。

## 次回予告

今日はプロジェクトを `flask shell` から入れました。明日は画面からプロジェクトを作り、名前を直し、消せるようにします。今日空けておいた一覧の右上と各行の場所にボタンが入ります。

明日はこれまでの Git の記録も GitHub（Git の記録を預かるインターネット上のサービス）へ送ります。公開の Day に向けた最初の準備です。

---

## 次に読むもの

- 前の日: [Day 16](./day16_Taskモデル・作成者と担当者・タスクのフォーム.md)
- 次の日: [Day 18](./day18_プロジェクトの作成・編集・削除とGitHubへのpush.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 17: プロジェクトの一覧と詳細、テンプレートフィルター |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
