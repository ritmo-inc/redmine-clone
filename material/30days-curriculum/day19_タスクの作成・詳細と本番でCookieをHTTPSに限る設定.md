# Day 19: タスクの作成・詳細と、本番で Cookie を HTTPS に限る設定

Day 18 でプロジェクトを画面から作れるようになりました。プロジェクトの中に入れるタスクのほうは、Day 16 で表とフォームのクラスを用意したまま画面がありません。今日はタスクを作る画面と、作ったタスクを 1 件ずつ見る画面を足します。

もう 1 つ、本番のサーバーで使う設定を 2 行足します。ブラウザがログインの Cookie を、暗号で守られた通信（HTTPS）でしか送らなくなる設定です。

## 今日のゴール

Day 19 を終えると `http://127.0.0.1:5000/tasks/create/` でタスクを作れます。保存するとそのタスクの詳細画面に移り、タイトル・優先度・担当者・期限が表に並びます。

- [ ] `create_app` に `task_bp` の登録と `SESSION_COOKIE_SECURE` の設定を足す
- [ ] `app/routes/task.py` に作成と詳細のビュー関数と、権限を判定する関数を書く
- [ ] 作成画面と編集画面で使い回すフォームの部品 `_form.html` を書く
- [ ] 作成画面 `new.html` と詳細画面 `detail.html` を書く
- [ ] ブラウザでタスクを 1 件作り、`flask shell` で Cookie の設定が起動のしかたで変わることを確かめる
- [ ] 今日の変更を commit する

## なぜこれをやるのか

このアプリで毎日いちばん多く触るのはタスクです。プロジェクトは「社内報」のような入れ物で、中で進める仕事の 1 つ 1 つがタスクになります。タスクのモデルは Day 16 で表の形を決めただけです。画面が無いので、まだ 1 件も作れません。今日の作成画面と詳細画面で、タスクを作って中身を見るところまでがつながります。

タスクの画面には「誰が見てよいか」の判定が付きます。他の人のプロジェクトのタスクを URL の番号を変えて開けたら困ります。そこで判定を関数にまとめ、作成と詳細の両方から呼びます。

Cookie の設定は今日の画面とつながっていません。Day 10 でログインの状態は Cookie に入れると学びました。この Cookie が通信の途中で盗み見られると、盗んだ人があなたとしてログインできます。暗号の無い `http://` の通信は、同じ Wi-Fi にいる人などに中身を読まれるおそれがあります。本番では Cookie を `https://` の通信にしか乗せないようにします。

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| 開発と本番の違い | かいはつとほんばんのちがい | 手元で作る間（開発）と、公開したサーバー（本番）で設定を分ける。本番ではデバッグを切り、`SECRET_KEY` を環境変数で渡し、Cookie を HTTPS だけで送る | 学校の文化祭の準備と当日。準備中は教室の扉を開けたまま作業し、当日は受付を通った人だけを入れる |

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | task_bp を登録し、本番の Cookie 設定を足す | 10分 |
| Step 2 | 作成と詳細のビューを書く | 50分 |
| Step 3 | 共通フォームを書く | 12分 |
| Step 4 | 作成画面を書く | 12分 |
| Step 5 | 詳細画面を書く | 20分 |
| Step 6 | flask run で画面を開いて確かめる | 10分 |
| Step 7 | git add と git commit でこの Day の終わりを残す | 3分 |

**合計時間**: 約 117 分です。

表の分は手を動かす時間です。今日は `task.py` に書く行が多く、権限の判定の説明を読む時間も要ります。エラーを直す時間と合わせて 20 分ほどを足してください。全部で約 137 分です。

### Step 1: task_bp を登録し、本番の Cookie 設定を足す（10分）

`create_app` に 2 か所を足します。1 つはタスクの URL のまとまり `task_bp` の登録です。もう 1 つは、ログインの Cookie を HTTPS のときだけ送らせる設定です。

```python
# filepath: app/__init__.py
# ◆ create_app を置き換え
# ...
        "SECRET_KEY", "dev-key-change-in-production-warning"
    )
    # HTTPS のときだけ Cookie を送る（flask run --debug の http://127.0.0.1 では送れるよう外す）
    app.config["SESSION_COOKIE_SECURE"] = not app.debug

    # config_object（テストの設定など）が指定されていれば上書きする
# ...
    from app.routes.project import project_bp
    from app.routes.task import task_bp
    from app.routes.user import user_bp
# ...
    app.register_blueprint(project_bp)
    app.register_blueprint(task_bp)

    return app
```

`# ...` の行は「ここにある行はそのまま残す」という印です。足すのは 4 行です。`SECRET_KEY` を読む行のすぐ下に 2 行、`from app.routes.project` の下に 1 行、`app.register_blueprint(project_bp)` の下に 1 行を足します。

#### SESSION_COOKIE_SECURE は何を決めるか

`SESSION_COOKIE_SECURE` を `True` にすると、Flask はログインの Cookie に「Secure」という印を付けてブラウザに渡します。Secure の付いた Cookie を、ブラウザは `https://` の通信にしか乗せません。

| 起動のしかた | `app.debug` | `not app.debug` | Cookie の Secure |
|-------------|-------------|-----------------|------------------|
| 手元の `flask run --debug` | `True` | `False` | 付けない |
| 本番のサーバー（`gunicorn`） | `False` | `True` | 付ける |

`app.debug` は `--debug` を付けて起動したかどうかを `True` か `False` で持っています。`not` は `True` と `False` をひっくり返します。手元の `http://127.0.0.1:5000` は HTTPS ではありません。そこで `--debug` を付けた手元の起動では Secure を外します。本番用の Web サーバー `gunicorn`（Day 14 で設定したもの）は `--debug` を付けずに起動するので Secure が付きます。

本番で守ることは今日で 3 つそろいます。

| 本番で守ること | どこで決めたか |
|---------------|---------------|
| デバッグを切る（エラーの中身を画面に出さない） | 本番では `--debug` を付けずに `gunicorn` で起動する |
| `SECRET_KEY` を環境変数で渡す | Day 5 の `os.environ.get("SECRET_KEY", …)` |
| Cookie を HTTPS だけで送る | 今日の `SESSION_COOKIE_SECURE` |

#### task_bp の 2 行

`from app.routes.task import task_bp` は、Step 2 で作る `app/routes/task.py` から `task_bp` を読み込む行です。`app.register_blueprint(task_bp)` で、タスクの URL をアプリに登録します。Blueprint は URL を、扱う物（ユーザー・プロジェクト・タスク）ごとにまとめる入れ物です。プロジェクトの `project_bp` と同じ形で並べます。

#### 確認方法

`task.py` はまだありません。この時点で `poetry run flask routes` を打つと、最後の行に次のエラーが出ます。

```text
ModuleNotFoundError: No module named 'app.routes.task'
```

`app.routes.task` モジュールがまだ存在しないため出るエラーです。いま足した `import` の行まで実行が届いた印でもあります。次の Step 2 でファイルを作れば消えます。

#### 確認ポイント

- 足した 4 行が上のコードと 1 字ずつ同じになっている
- `poetry run flask routes` が `No module named 'app.routes.task'` で止まる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ModuleNotFoundError: No module named 'app.routes.task'` | Step 2 の `task.py` をまだ作っていない | このまま Step 2 に進む |
| `NameError: name 'task_bp' is not defined` | `from app.routes.task import task_bp` の行を書き忘れた | `from app.routes.project import project_bp` の下に足す |
| `IndentationError: unexpected indent` | 足した行の字下げが周りの行とずれた | `create_app` の中の行と同じ空白 4 つにそろえる |

### Step 2: 作成と詳細のビューを書く（50分）

タスクの URL を受け持つ `app/routes/task.py` を作ります。今日書くファイルの中で行数が最も多いファイルです。9 つのコードに分けて、上から順に書き足していきます。

```text
redmine-clone/
└── app/
    └── routes/
        ├── main.py
        ├── project.py
        ├── task.py      ← 今作る
        └── user.py
```

作るのは 2 つの URL と、それを支える関数です。

| 関数 | URL | 役割 |
|------|-----|------|
| `create` | `/tasks/create/` | 作成画面を出し、送られた内容でタスクを作る |
| `detail` | `/tasks/<番号>/` | タスクを 1 件表示する |
| `_accessible_projects` | なし | ログイン中の人が使えるプロジェクトの一覧を返す |
| `_task_form` | なし | 選択肢を詰めたフォームを返す |
| `_can_access_project` など 4 つ | なし | 見てよいか・直してよいか・消してよいかを返す |

名前が `_` で始まる関数は URL を持ちません。このファイルの中から呼ぶための部品です。

#### import と task_bp

VS Code の左の一覧で `app/routes` を右クリックし、`New File...` で `task.py` を作ります。最初のコードを書きます。

```python
# filepath: app/routes/task.py
from datetime import datetime

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required

from app import db
from app.forms.task import TaskForm
from app.models.project import Project
from app.models.task import Task, TaskPriority, TaskStatus
from app.models.user import User

# Blueprintの作成
task_bp = Blueprint("task", __name__, url_prefix="/tasks")
```

`url_prefix="/tasks"` は「この Blueprint の URL の頭に `/tasks` を付ける」という指定です。`@task_bp.route("/create/")` と書けば URL は `/tasks/create/` になります。`"task"` は URL の名前の頭に付く名前です。`url_for("task.create")` のように使います。

`datetime`・`current_app`・`request`・`TaskPriority` は今日のコードでは使いません。明日からの Day でタスクの編集や作業時間を足すときに使うので、ここで並べておきます。

#### 使えるプロジェクトを集める

`task_bp` の行の下に関数を足します。印は `task_bp を置き換え` です。`task_bp` のコメントと代入の 2 行はそのまま書き、続けて関数を書きます。

```python
# filepath: app/routes/task.py
# ◆ task_bp を置き換え
# Blueprintの作成
task_bp = Blueprint("task", __name__, url_prefix="/tasks")


def _accessible_projects():
    if current_user.is_admin:
        return db.session.execute(db.select(Project)).scalars().all()
    return current_user.member_projects.all()
```

`current_user` はログイン中のユーザーです。管理者（`is_admin` が `True` の人）なら全部のプロジェクトを返します。それ以外の人には、自分がメンバーのプロジェクトだけを返します。`member_projects` は User に足した「自分が入っているプロジェクト」の関係です（Day 15）。`.all()` でリストにします。

#### タスクを 1 件表示する detail

`_accessible_projects` の下に足します。

```python
# filepath: app/routes/task.py
# ◆ _accessible_projects の後に追加
@task_bp.route("/<int:task_id>/")
@login_required
def detail(task_id):
    # タスクを取得
    task = db.get_or_404(Task, task_id)

    # ユーザーがこのタスクにアクセス可能かチェック
    if not _can_access_task(task):
        abort(403)

    # タスクのコメントを取得（古い順） - 簡単なリスト処理
    comments = []
    if hasattr(task, "comments"):
        comments = sorted(task.comments, key=lambda x: x.created_at)

    return render_template(
        "task/detail.html",
        task=task,
        comments=comments,
        can_edit=_can_edit_task(task),
        can_delete=_can_delete_task(task),
    )
```

`/<int:task_id>/` の `<int:task_id>` は URL のその位置にある数字を整数に変えて引数 `task_id` で受け取る書き方です。`/tasks/1/` を開くと `task_id` に `1` が渡ってきます。

処理は上から 3 段です。

```mermaid
flowchart TD
    A["/tasks/1/ を開く"] --> B{"番号 1 の<br>タスクがある？"}
    B -- 無い --> C["404 の画面"]
    B -- ある --> D{"見てよい人？"}
    D -- いいえ --> E["403 の画面"]
    D -- はい --> F["詳細画面を表示"]
```

`db.get_or_404(Task, task_id)` は番号でタスクを 1 件取り出します。無ければその場で 404 のエラーページを出して終わります。見てよい人でなければ、Day 17 のプロジェクトの詳細と同じく `abort(403)` で 403 の画面にします。

`_can_access_task(task)` はこのファイルの下のほうに書く関数です。まだ書いていない関数を呼んでいます。Python が関数の名前を探すのは、その行が実際に動いたときです。ブラウザから URL が開かれる頃にはファイルの最後まで読み込み済みなので、名前は見つかります。

`hasattr(task, "comments")` は「`task` に `comments` という名前の属性があるか」を `True` か `False` で返します。コメントの機能はまだ作っていないので `False` です。`comments` は空のリストのまま画面に渡ります。Day 23 でコメントの表を足すと、この行は書き換えないまま、そのタスクのコメントを取り出して `comments` へ入れるようになります。画面に並べるのは、テンプレートにコメント欄を書く Day 24 です。`sorted(…, key=lambda x: x.created_at)` は書いた日時の古い順に並べ替える書き方です。`lambda x: x.created_at` は「`x` を受け取って `x.created_at` を返す」小さな関数を 1 行で書いたものです。

`can_edit` と `can_delete` は、編集と削除のボタンを出してよいかの印です。ボタンは明日の Day 20 で詳細画面に足します。今日の画面ではまだ使いません。

#### フォームに選択肢を詰める _task_form

`detail` の下に足します。

```python
# filepath: app/routes/task.py
# ◆ detail の後に追加
def _task_form(projects):
    users = (
        db.session.execute(db.select(User).filter_by(is_active=True)).scalars().all()
    )
    form = TaskForm()
    form.project_id.choices = [(0, "プロジェクトを選択")] + [
        (p.id, p.name) for p in projects
    ]
    form.assignee_id.choices = [(0, "担当者を選択")] + [
        (u.id, u.display_name or u.name or u.email) for u in users
    ]
    return form
```

タスクのフォーム `TaskForm`（Day 16）では、プロジェクトと担当者の選択肢を空にしてありました。どのプロジェクトがあるかはデータベースの中身で決まり、日ごとに増えるからです。そこで画面を開くたびにデータベースから集め、`choices` に詰めます。

`choices` は `(値, 画面に出す文字)` の組を並べたリストです。先頭の `(0, "プロジェクトを選択")` は「まだ選んでいない」を表す組です。`[(p.id, p.name) for p in projects]` は Day 7 で読んだ内包表記で、プロジェクト 1 件ごとに `(番号, 名前)` の組を作ります。2 つのリストを `+` でつなぎます。

担当者の名前は `u.display_name or u.name or u.email` です。`or` は左から順に見て、最初の空でない値を返します。表示名が無い人は名前を、名前も無い人はメールアドレスを出します。

#### 作成画面を出す create

`_task_form` の下に足します。まずは画面を出すところまでです。

```python
# filepath: app/routes/task.py
# ◆ _task_form の後に追加
@task_bp.route("/create/", methods=["GET", "POST"])
@login_required
def create():
    # ユーザーがアクセス可能なプロジェクトを取得
    projects = _accessible_projects()

    if not projects:
        flash("タスクを作成するプロジェクトがありません。", "error")
        return redirect(url_for("project.list_projects"))

    # 選択肢に無いプロジェクト・担当者は validate_on_submit が弾く
    form = _task_form(projects)

    return render_template("task/new.html", form=form)
```

タスクは必ずどれかのプロジェクトに入ります。入れ先のプロジェクトが 1 つも無い人には作成画面を出しても選べません。`if not projects:` で空のリストを見つけたら、理由を `flash` で表示してプロジェクト一覧へ送ります。これは権限が無いのではなく、選べるプロジェクトが無いという断りです。だから Day 17 の表とは違い、403 の画面にはせず、プロジェクトを作れる一覧へ案内します。

#### 送られた内容でタスクを作る

`create` を置き換えて、保存の処理を足します。2 回に分けて書きます。1 回目は保存の骨組みで、`form = _task_form(projects)` の行から `return render_template(…)` の行まで 26 行です。担当者の確かめが入ったのでほかのブロックより長めですが、1 つのまとまりなので途中で切らずに載せています。

<!-- code-block-length-exception: complete-copy-unit -->
```python
# filepath: app/routes/task.py
# ◆ create を置き換え
# ...
    form = _task_form(projects)
    if form.validate_on_submit():
        # 担当者は、入れ先プロジェクトのメンバーか管理者だけ（見られない人には渡せない）
        project = db.session.get(Project, form.project_id.data)
        assignee = db.session.get(User, form.assignee_id.data or 0)
        if assignee and not (
            assignee.is_admin or (project and project.is_member(assignee))
        ):
            flash("担当者は、そのプロジェクトのメンバーから選んでください。", "error")
            return render_template("task/new.html", form=form)
        try:
            new_task = Task()
            new_task.title = form.title.data
            new_task.description = form.description.data

            db.session.add(new_task)
            db.session.commit()

            flash("タスクが作成されました。", "success")
            return redirect(url_for("task.detail", task_id=new_task.id))

        except Exception:
            db.session.rollback()
            flash("タスクの作成に失敗しました。", "error")

    return render_template("task/new.html", form=form)
```

`validate_on_submit()` が通ったら、保存の前に担当者を 1 回だけ確かめます。担当者は選んだプロジェクトのメンバーか管理者に限ります。プロジェクトに入っていない人はタスクの画面を開けないので、担当者にしてもその人には見えません。`db.session.get(User, …)` で担当者を探し、見つかれば `is_member` でメンバーかを調べます。`form.assignee_id.data or 0` は「選んでいなければ `0`」にする決まりで、`0` の人はいないので `assignee` は `None` になり、確かめは通り抜けます。

2 回目は、残りの項目を入れる 6 行です。`new_task.description = …` の行と、空行をはさんだ `db.session.add(new_task)` の行の間に入ります。

```python
# filepath: app/routes/task.py
# ◆ create を置き換え
# ...
            new_task.description = form.description.data
            new_task.project_id = form.project_id.data
            new_task.created_by = current_user.id
            new_task.assignee_id = form.assignee_id.data or None
            new_task.status = TaskStatus(form.status_id.data)
            new_task.priority = form.priority.data
            new_task.due_date = form.due_date.data

            db.session.add(new_task)
# ...
```

1 つの `create` が、画面を出す GET と保存する POST の両方を受けます。どちらも上から順に同じ行を通ります。分かれ道は `validate_on_submit()` の結果の 1 か所です。

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant F as create
    participant D as データベース
    B->>F: GET /tasks/create/
    F-->>B: 作成画面（new.html）
    B->>F: POST /tasks/create/（入力した内容）
    F->>F: validate_on_submit で入力を確かめる
    F->>D: add・commit
    F-->>B: 302 で /tasks/1/ へ
    B->>F: GET /tasks/1/（detail が受ける）
```

`validate_on_submit()` は、POST で送られてきて入力が全部正しいときだけ `True` を返します。GET のときと入力に誤りがあるときは `False` です。どちらも最後の `render_template` に進んで作成画面を出します。誤りがあれば、画面には入力欄の下にエラーの文が付きます。

`SelectField` は、送られてきた値が `choices` の中にあるかも確かめます。他の人のプロジェクトの番号を手で書き換えて送っても `Not a valid choice.` で弾かれます。選択肢を「その人が使えるプロジェクト」だけで作ったので、この確かめがそのまま権限の判定になります。

`try:` の下の行の途中で例外（Python が処理を続けられなくなったときに出すエラー）が起きると、残りの行を飛ばして `except Exception:` の下に進みます。Day 18 のプロジェクトの作成と同じ形です。`rollback` は書きかけの変更を取り消す命令です。画面には赤の枠で失敗を伝え、`if` を抜けて入力の残った作成画面を返します。Day 18 と違い、エラーの中身をターミナルに出す行はありません。

保存の行で気をつける所は 3 つです。

| 行 | なぜこう書くか |
|----|---------------|
| `new_task.created_by = current_user.id` | 作成者はフォームに入れさせない。ログイン中の人を入れる |
| `form.assignee_id.data or None` | 「担当者を選択」は `0`。`0 or None` は `None` になり、担当者なしで保存される |
| `TaskStatus(form.status_id.data)` | フォームから来るのは `"todo"` の文字。`TaskStatus`（Day 15）の値に直してから入れる |

保存の後は `redirect` で詳細画面へ送ります。保存した直後の画面で再読み込みを押しても、送られるのは詳細画面の GET です。同じタスクが 2 件できることはありません。`new_task.id` は `commit` の時点でデータベースが振った番号です。

#### 保存に失敗したら作成画面に戻す

値を入れる行から `redirect` までは、すべて `try:` の中にあります。うまくいったときは `try:` の中の `return redirect(…)` で関数を抜けるので、`except` の行は通りません。

```mermaid
flowchart TD
    A["validate_on_submit が True"] --> B["try の中で値を入れ、<br>add・commit"]
    B -- 最後まで進んだ --> C["詳細画面へ redirect"]
    B -- 途中で例外 --> D["except で rollback し、<br>失敗を flash"]
    D --> E["作成画面を出し直す<br>（入力した値は残る）"]
```

例外が起きうる場所は 2 つあります。

| どこで | 何が起きるか |
|--------|-------------|
| `db.session.commit()` | データベースのファイルに書き込めないなどの理由で、保存が止まる |
| `new_task.description = …` のような値を入れる行 | 明日の Day 20 で、モデルに入力の決まり（説明は 1000 文字まで、など）を足します。決まりに外れた値を入れた行で例外になります |

2 つ目は具体的に考えてみましょう。`TaskForm` の説明の欄には文字数の決まりがありません。そのため説明に 1001 文字を貼って送ると、`validate_on_submit()` は `True` を返します。Day 20 の後は、`new_task.description = …` の行でモデルの検査が例外を投げます。`try` と `except` が無いと、ブラウザには「Internal Server Error」（500 のエラー）の画面が出ます。入力した内容も消えます。

`except` の下の 2 行で、その事態を防ぎます。

| 行 | 何をするか |
|----|-----------|
| `db.session.rollback()` | `add` までした書きかけの変更を取り消す。取り消さないと、失敗した変更が次の保存に混ざる |
| `flash("タスクの作成に失敗しました。", "error")` | 赤い枠で失敗を知らせる |

`except` の後は関数の最後の `render_template` に進み、入力した値の入った作成画面を返します。説明を短くすれば、そのままもう一度「保存」を押せます。

#### 権限を判定する 4 つの関数

`create` の下に足します。

```python
# filepath: app/routes/task.py
# ◆ create の後に追加
# ヘルパー関数


def _can_access_project(project):
    if current_user.is_admin:
        return True

    return project in current_user.member_projects


def _can_access_task(task):
    return _can_access_project(task.project)
```

`project in current_user.member_projects` は「そのプロジェクトが自分の入っているプロジェクトの中にあるか」を返します。タスクを見てよいかは、タスクが入っているプロジェクトを見てよいかで決めます。`_can_access_task` は `task.project` を `_can_access_project` に渡すだけの関数です。

Day 17 の `check_project_access` とは別に書いたのは、タスクの側の決まりが少し違うからです。プロジェクトは作った人ならメンバーでなくても開けます。タスクは管理者とメンバーだけです。Day 18 から作成の画面は作った人を必ずメンバーに入れるので、普段の使い方では結果は変わりません。

最後のコードを `_can_access_task` の下に足します。

```python
# filepath: app/routes/task.py
# ◆ _can_access_task の後に追加
def _can_edit_task(task):
    # アクセス権がない場合は編集不可
    if not _can_access_task(task):
        return False

    # 管理者は全て編集可能
    if current_user.is_admin:
        return True

    # 作成者または担当者は編集可能
    return task.created_by == current_user.id or task.assignee_id == current_user.id


def _can_delete_task(task):
    # 管理者は全て削除可能
    if current_user.is_admin:
        return True

    # 作成者のみ削除可能
    return task.created_by == current_user.id
```

3 つの判定を表にまとめます。

| 判定 | 管理者 | 作成者 | 担当者 | 同じプロジェクトの他のメンバー |
|------|--------|--------|--------|-----------------------------|
| 見てよい（`_can_access_task`） | はい | はい | はい | はい |
| 直してよい（`_can_edit_task`） | はい | はい | はい | いいえ |
| 消してよい（`_can_delete_task`） | はい | はい | いいえ | いいえ |

判定を関数にまとめたのは、同じ判定を何か所からも使うからです。今日は `detail` が呼びます。明日の編集と削除の URL も同じ関数を呼びます。決まりを変えたくなったら、この関数を 1 か所直せば全部の URL の判定がそろって変わります。

#### 確認方法

`redmine-clone` の中で次を打ちます。

```text
poetry run flask routes
```

```text
Endpoint               Methods    Rule
---------------------  ---------  ----------------------------------
main.index             GET        /
project.create         GET, POST  /projects/create/
project.delete         POST       /projects/<int:project_id>/delete/
project.detail         GET        /projects/<int:project_id>/
project.detail         GET        /projects/<int:project_id>
project.edit           GET, POST  /projects/<int:project_id>/edit/
project.list_projects  GET        /projects/
static                 GET        /static/<path:filename>
task.create            GET, POST  /tasks/create/
task.detail            GET        /tasks/<int:task_id>/
user.change_password   GET, POST  /user/change_password
user.change_password   GET, POST  /change_password
user.edit_profile      GET, POST  /profile/edit
user.login             GET, POST  /login
user.logout            GET, POST  /logout
user.profile           GET        /profile
user.register          GET, POST  /register
```

Step 1 のエラーが消え、`task.create` と `task.detail` の 2 行が増えました。Endpoint の列の `task.` は `Blueprint("task", …)` の名前です。Rule の列の `/tasks` は `url_prefix` から来ています。

#### 確認ポイント

- `poetry run flask routes` がエラーを出さずに一覧を出す
- 一覧に `/tasks/create/` と `/tasks/<int:task_id>/` が並ぶ

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ModuleNotFoundError: No module named 'app.routes.task'` | `task.py` を `app/routes` の外に作った。または名前が `tasks.py` になっている | VS Code の一覧で `app/routes/task.py` の場所と名前を見直す |
| `ImportError: cannot import name 'task_bp' from 'app.routes.task'` | `task_bp = Blueprint(…)` の行が無いか、名前の綴りが違う | 最初のコードの最後の行を見直す |
| `ImportError: cannot import name 'TaskForm' from 'app.forms.task'` | `app/forms/task.py`（Day 16）のクラス名が違う | `class TaskForm(AppForm):` になっているかを見る |
| `AssertionError: View function mapping is overwriting an existing endpoint function: task.detail` | `detail` を 2 回書いた | 同じ名前の `def detail` が 2 つ無いかを探し、片方を消す |
| `SyntaxError: expected 'except' or 'finally' block` | `create` の `try:` の下に `except Exception:` が無い。または `except` の字下げが `try:` とずれた | `try:` と `except Exception:` の行頭を空白 8 つでそろえる |
| `IndentationError: expected an indented block after 'try' statement` | `try:` の下の行を、`try:` より深く字下げしていない | `new_task = Task()` から `return redirect(…)` までを空白 12 個にそろえる |

### Step 3: 共通フォームを書く（12分）

タスクの入力欄を並べる部品 `_form.html` を作ります。作成画面と、明日の編集画面の両方がこの部品を読み込みます。入力欄を 2 つの画面に書き写すと、欄を 1 つ足すたびに 2 か所を直すことになります。部品にしておけば直すのは 1 か所です。

```text
app/templates/
└── task/            ← 今作るフォルダ
    └── _form.html   ← 今作る
```

`app/templates` を右クリックして `New Folder...` で `task` を作ります。`task` を右クリックして `New File...` で `_form.html` を作ります。名前の先頭の `_` は「単独では表示しない部品」の印です。プロジェクトの `_form.html`（Day 18）と同じ付け方です。

```html
{# filepath: app/templates/task/_form.html #}
{{ form.hidden_tag() }}
{% for field in [form.title, form.description, form.status_id, form.priority,
form.project_id, form.assignee_id, form.due_date] %}
<div class="mb-3">
  {{ field.label(class="form-label") }}
  {{ field(class="form-select" if field.type == "SelectField" else "form-control") }}
  {% for error in field.errors %}
  <div class="text-danger small">{{ error }}</div>
  {% endfor %}
</div>
{% endfor %}
```

1 行目の `form.hidden_tag()` は、画面に見えない入力欄を出します。中身は CSRF（別のサイトの画面から勝手に送信させる攻撃）を防ぐ合言葉 `csrf_token` です。Day 12 で学びました。これが無いと保存のときに Flask-WTF（フォームを扱う部品）が送信を断ります。

`{% for field in [ … ] %}` は 7 つの入力欄を順に 1 つずつ取り出して、同じ HTML を繰り返します。`[` から `]` までが長いので 2 行に折っています。Jinja は `{% %}` の中の改行を気にしません。

`"form-select" if field.type == "SelectField" else "form-control"` は「選択欄なら `form-select`、それ以外なら `form-control`」を選ぶ書き方です。`A if 条件 else B` は条件が正しければ A、違えば B になります。Bootstrap は選ぶ欄と打つ欄で見た目の class を分けています。

| 入力欄 | 種類 | 付く class |
|--------|------|-----------|
| タイトル・説明・期限 | 打つ欄 | `form-control` |
| ステータス・優先度・プロジェクト・担当者 | 選ぶ欄 | `form-select` |

#### 確認方法

この部品は単独では画面に出ません。Step 4 の作成画面が読み込んだ時点で表示を確かめます。ここでは保存して、VS Code の一覧で置き場を見ます。

#### 確認ポイント

- VS Code の一覧で `app/templates/task/_form.html` の位置にファイルがある
- 中身が上のコードと 1 字ずつ同じになっている

#### よくあるエラー

ここで出るエラーは Step 4 で作成画面を開いたときに見えます。

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateNotFound: task/_form.html` | `task` フォルダの外に作った。または名前の `_` が抜けた | `app/templates/task/_form.html` の場所と名前に直す |
| `jinja2.exceptions.TemplateSyntaxError: Unexpected end of template. Jinja was looking for the following tags: 'endfor' or 'else'.` で始まる文 | `{% endfor %}` の行が足りない | `{% for` で始まる行と `{% endfor %}` の行が 2 つずつあるかを数える |

### Step 4: 作成画面を書く（12分）

タスクを作る画面 `new.html` を作ります。`base.html` の見た目の中に、見出しと Step 3 の部品と保存のボタンを置きます。

`app/templates/task` を右クリックして `New File...` で `new.html` を作ります。

```html
{# filepath: app/templates/task/new.html #}
{% extends "base.html" %} {% block title %}新しいタスク{% endblock %}
{% block content %}
<div class="page">
  <h1 class="page-title mb-4">新しいタスク</h1>
  <form method="POST" action="{{ url_for('task.create') }}" class="form-card">
    {% include "task/_form.html" %}
    <button type="submit" class="btn btn-primary">保存</button>
  </form>
</div>
{% endblock %}
```

`{% include "task/_form.html" %}` は、その位置に Step 3 の部品の中身を差し込みます。`{% extends %}` が「外枠を借りる」のに対して、`{% include %}` は「部品を中に入れる」書き方です。部品の中の `form` は、この画面に渡された `form` をそのまま使えます。

```mermaid
flowchart TD
    A["base.html<br>ナビ・メッセージ・フッター"] -->|extends| B["task/new.html<br>見出し・保存のボタン"]
    C["task/_form.html<br>7 つの入力欄"] -->|include| B
```

`action="{{ url_for('task.create') }}"` は、保存を押したときの送り先です。`task.create` から `/tasks/create/` が作られます。画面を出した URL と同じ所へ POST で送り、Step 2 の `create` が受けます。

キャンセルのボタンは、タスクの一覧画面を作った後の Day で足します。今は戻る先の一覧がありません。

#### 確認方法

`poetry run flask run --debug` で起動し、はなこ（`hanako@example.com`・パスワード `aikotoba456`）でログインします。Day 18 でプロジェクトを作ったユーザーです。Day 18 の最後のままなら、もうはなこでログインしていて、ナビの右端に `はなこ` が出ています。右端が `taro` なら「ログアウト」を押してから、はなこでログインし直します。ログインしたらアドレス欄に `http://127.0.0.1:5000/tasks/create/` と打って開きます。今はナビにタスクのリンクがないので、URL を直接打ちます。

![新しいタスクの作成画面。タイトル・説明・ステータス・優先度・プロジェクト・担当者・期限の欄と保存のボタンが並ぶ](./screenshots/day19/task-new.png)

見出しに「新しいタスク」が出て、7 つの欄が上から並びます。ステータスは「未対応」、優先度は「中」が最初から選ばれています。フォームのクラスに書いた `default` の値です。プロジェクトの欄を開くと、自分の入っているプロジェクトが並びます。

保存はまだ押しません。詳細画面を作る前に保存すると、送り先の `detail.html` が無いのでエラーになります。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- `http://127.0.0.1:5000/tasks/create/` の見出しが「新しいタスク」になる
- 「タイトル」の入力欄と、「プロジェクト」の選択欄がある

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateNotFound: task/new.html` | `new.html` を `task` フォルダの外に作った | `app/templates/task/new.html` に移す |
| プロジェクト一覧に戻され「タスクを作成するプロジェクトがありません。」と出る | 自分の入っているプロジェクトが 1 つも無い | プロジェクト一覧の「新規プロジェクト」で 1 つ作ってから開き直す |
| ログイン画面に移る | ログインしていない。`@login_required` がログイン画面へ送った | ログインしてから開き直す |
| `/login` を開いても、ログイン画面にならずトップページに移る | 誰かでログインしたまま。Day 12 の `login` は、ログイン中の人をトップページへ送る | ナビの右端の名前を見る。`はなこ` ならそのまま進む。`taro` なら「ログアウト」を押し、はなこでログインし直す |

![プロジェクトが無いときはプロジェクト一覧に戻され、上に赤い枠で「タスクを作成するプロジェクトがありません。」と出る](./screenshots/day19/no-project.png)

### Step 5: 詳細画面を書く（20分）

タスクを 1 件表示する画面 `detail.html` を作ります。33 行あるので 2 回に分けます。まずパンくずリスト（今いる場所を「ホーム › プロジェクト › タスク」の形で示すリンクの並び）と、見出しと説明を書きます。

`app/templates/task` を右クリックして `New File...` で `detail.html` を作ります。

```html
{# filepath: app/templates/task/detail.html #}
{% extends "base.html" %} {% block title %}{{ task.title }}{% endblock %}
{% block content %}
<div class="page">
  <nav class="breadcrumb">
    <a class="breadcrumb-item" href="{{ url_for('main.index') }}">ホーム</a>
    <a class="breadcrumb-item" href="{{ url_for('project.detail', project_id=task.project.id) }}">{{ task.project.name }}</a>
    <span class="breadcrumb-item active">{{ task.title }}</span>
  </nav>

  <div class="page-header">
    <h1 class="page-title">
      {{ task.title }}
      <span class="status-badge status-{{ task.status_badge_color }}">{{ task.status_label }}</span>
    </h1>
    <div class="page-actions">
    </div>
  </div>

  <div class="panel">
    {{ task.description|default('内容なし', true)|nl2br }}
  </div>
</div>
{% endblock %}
```

`task.project.name` は、タスクが入っているプロジェクトの名前です。Task には `project` の関係があります（Day 16）。だから `.` でたどれます。パンくずのリンクから、そのプロジェクトの詳細画面に戻れます。

見出しの横の、先頭に点の付いた丸い札（バッジ）には、Task のモデルに書いた `status_badge_color` と `status_label`（Day 16）を使います。未対応なら灰色の「未対応」、完了なら緑の「完了」です。

`<div class="page-actions">` の中は空です。明日の Day 20 で、ここに編集・完了・削除のボタンが入ります。

`task.description|default('内容なし', true)|nl2br` は 2 つのフィルターを左から順に通します。

| 順番 | フィルター | すること |
|------|-----------|---------|
| 1 | `default('内容なし', true)` | 説明が空なら「内容なし」に置き換える。2 つ目の `true` は「`None` や空の文字のときも置き換える」の指定 |
| 2 | `nl2br` | Day 17 で作ったフィルター。`<` などを無害な文字に直してから、改行を `<br>` にする |

#### 詳細を表にする

`block content` を置き換えて、説明の下に表を足します。説明の `</div>` の後に 1 行空けて、`<table>` から `</table>` までの 9 行が入ります。

```html
{# filepath: app/templates/task/detail.html #}
{# ◆ block content を置き換え #}
{# ... #}
    {{ task.description|default('内容なし', true)|nl2br }}
  </div>

  <table class="table detail-table detail-aside mb-4">
    <tr><th>優先度</th><td><span class="status-badge status-{{ task.priority_badge_color }}">{{ task.priority_label }}</span></td></tr>
    <tr><th>担当者</th><td>{{ task.assignee.name if task.assignee else '未割当' }}</td></tr>
    <tr><th>期限</th><td>{{ task.due_date.strftime('%Y-%m-%d') if task.due_date else '未設定' }}</td></tr>
    <tr><th>作業時間</th><td>{{ task.time_spent|format_time }}</td></tr>
    <tr><th>作成者</th><td>{{ task.creator.name if task.creator else '不明' }}</td></tr>
    <tr><th>作成日時</th><td>{{ task.created_at.strftime('%Y-%m-%d %H:%M') }}</td></tr>
    <tr><th>更新日時</th><td>{{ task.updated_at.strftime('%Y-%m-%d %H:%M') }}</td></tr>
  </table>
</div>
{% endblock %}
```

`{# ◆ block content を置き換え #}` は「`{% block content %}` から `{% endblock %}` までをこの中身に入れ替える」という印です。最初の `{# ... #}` は、説明の行より上をそのまま残すという意味です。

表の `detail-table` は Day 13 のプロフィールと同じ、項目名と値の 2 列の表の見た目です。後ろの `detail-aside` は配布の `tokens.css` の class で、画面の幅が広いとき（992 ピクセル以上）にこの表を右の欄へ移し、下へスクロールしても画面に留めます。幅の狭い画面では、表は説明の下へ縦に並びます。

`A if 条件 else B` は Step 3 と同じ書き方です。担当者がいなければ「未割当」、期限が無ければ「未設定」を出します。`task.assignee` が `None` のまま `.name` を読むとエラーになるので、先に有るかどうかを見ています。

`strftime('%Y-%m-%d')` は日時を `2026-11-13` の形の文字に直します。`%Y` が 4 けたの年、`%m` が月、`%d` が日、`%H:%M` が時と分です。`format_time` は分の数を `0:00` の形にするフィルターです（Day 17）。

#### 確認方法

詳細画面は保存した後に開く画面です。Step 6 で作成から続けて確かめます。ここでは保存して、Step 4 と同じ `task` フォルダにあるかを VS Code の一覧で見ます。

```text
app/templates/task/
├── _form.html
├── detail.html   ← 今作った
└── new.html
```

#### 確認ポイント

- `app/templates/task` に 3 つのファイルが並ぶ
- `detail.html` の中身が、2 つのコードを当てた後の 33 行になっている

#### よくあるエラー

ここで出るエラーは Step 6 で詳細画面を開いたときに見えます。

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateNotFound: task/detail.html` | `detail.html` を `task` フォルダの外に作った | `app/templates/task/detail.html` に移す |
| `jinja2.exceptions.TemplateSyntaxError: Unexpected end of template.` で始まる文 | 最後の `{% endblock %}` が無い | ファイルの最後の行に `{% endblock %}` を足す |
| `jinja2.exceptions.UndefinedError: 'app.models.task.Task object' has no attribute 'projct'` | `task.project` の綴りが違う。最後の `'projct'` が打った名前 | 出てきた名前を探して `project` に直す |

### Step 6: flask run で画面を開いて確かめる（10分）

タスクを 1 件作り、詳細画面まで通して確かめます。続けて、Cookie の Secure が起動のしかたで変わることも見ます。

#### タスクを作る

```text
poetry run flask run --debug
```

ログインして `http://127.0.0.1:5000/tasks/create/` を開き、次のように入れて「保存」を押します。

| 欄 | 入れる値 |
|----|---------|
| タイトル | 11月号の原稿を書く |
| 説明 | 1 行目に `見出しを3つ決める`、Enter で改行して 2 行目に `<b>下書き</b>を共有する` |
| 優先度 | 高 |
| プロジェクト | 自分のプロジェクト（画像では「社内報」） |
| 担当者 | 自分（はなこ） |
| 期限 | 今日より後の日付（画像では 2026-11-13） |

![保存した後の詳細画面。上に緑の枠のメッセージ、その下にパンくずと、見出しと灰色の「未対応」の札が並ぶ。左の白いカードに説明、右に詳細の表が出る](./screenshots/day19/task-detail.png)

上に緑の枠で「タスクが作成されました。」が出て、見出しが入れたタイトルになります。見出しの横には灰色の「未対応」の札、右の表の優先度には赤い縁取りの「高」の札が出ます。URL は `/tasks/1/` のように番号付きです。

説明の 2 行目は `<b>下書き</b>` の文字がそのまま出ます。太字にはなりません。`nl2br` が `<` を無害な文字に直したからです。1 行目と 2 行目の間で折り返しているのは、`nl2br` が改行を `<br>` にしたからです。

作成日時と更新日時は世界標準時（UTC）で出ます。日本の時刻より 9 時間前の時刻です。Task のモデルが `datetime.utcnow`（世界標準時の今の時刻）で時刻を入れているためです。

ターミナルには次の 3 行が増えます。

```text
127.0.0.1 - - [31/Oct/2026 05:57:35] "GET /tasks/create/ HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 05:57:36] "POST /tasks/create/ HTTP/1.1" 302 -
127.0.0.1 - - [31/Oct/2026 05:57:36] "GET /tasks/1/ HTTP/1.1" 200 -
```

POST の返事は `302` です。Step 2 の `redirect` が「`/tasks/1/` を開き直して」と返し、ブラウザが続けて GET しました。

#### Cookie の Secure を見る

`--debug` で起動したまま、ブラウザで F12 を押して開発者ツールを開きます。上の「Application」（日本語の画面では「アプリケーション」）を選び、左の「Cookies」の下の `http://127.0.0.1:5000` を選びます。上のタブの並びに「Application」が見当たらないときは、並びの右端の `>>` を押すと、隠れているタブの一覧が出ます。右に Cookie の表が出て、`session` の行があります。表の列の名前と値は次のとおりです。

| 列 | `session` の行の値 | 意味 |
|----|-------------------|------|
| HttpOnly | ✓ | Day 5 の `SESSION_COOKIE_HTTPONLY`。JavaScript から読めない |
| Secure | 空 | `--debug` なので `SESSION_COOKIE_SECURE` が `False` |
| SameSite | Lax | Day 5 の `SESSION_COOKIE_SAMESITE` |

Ctrl+C でサーバーを止めます。次に `flask shell` を `--debug` 無しと有りで 1 回ずつ開き、設定の値を比べます。どちらも打つと Python の版と `App: app` などの 3 行が出て、その後に `>>>` が出ます。

```text
poetry run flask shell
```

```text
>>> app.debug
False
>>> app.config["SESSION_COOKIE_SECURE"]
True
>>> exit()
```

```text
poetry run flask --debug shell
```

```text
>>> app.debug
True
>>> app.config["SESSION_COOKIE_SECURE"]
False
>>> exit()
```

`flask shell` は起動したアプリを `app` という名前で用意します。`--debug` を付けないと `app.debug` は `False` で、Cookie の Secure は `True` になります。本番の `gunicorn` もこの形です。`--debug` は `flask` と `shell` の間に書きます。

`--debug` 無しで手元の `flask run` をしても、Chrome ではログインできます。Chrome は `http://127.0.0.1` だけを特別扱いし、Secure の Cookie も送ります。違いが出るのは本番のような別のアドレスに `http://` でつないだときです。

#### 確認ポイント

- `http://127.0.0.1:5000/tasks/create/` に見出し「新しいタスク」とタイトルの入力欄が出る
- 保存すると `/tasks/1/` のような詳細画面に移り、見出しに入れたタイトルが出る
- `flask shell` で `app.config["SESSION_COOKIE_SECURE"]` が `True`、`flask --debug shell` で `False` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| プロジェクトの欄の下に `This field is required.` | プロジェクトを選ばずに保存した。「プロジェクトを選択」は `0` で、空と同じに扱われる | プロジェクトを選んで保存し直す |
| 期限の欄の下に `期限は今日以降の日付に設定してください` | 期限に今日より前の日を入れた | 今日か、今日より後の日付にする |
| タイトルの欄から入力を促す吹き出しが出て、送信されない（英語の画面では `Please fill out this field.`） | タイトルが空。ブラウザが送る前に止めた | タイトルを入れる |
| 保存を押すと作成画面に戻り、赤い枠で「タスクの作成に失敗しました。」と出る。ターミナルの `POST /tasks/create/` の行が `302` ではなく `200` になる | `try:` の中の行で例外が起きた。多いのは `url_for("task.detial", …)` のような名前の綴り違いで、このときタスクは保存済み | Step 2 の `try:` から `except` の上までの行を 1 字ずつ見比べる。保存済みのタスクは `/tasks/1/` のように番号で開ける |
| 「403 アクセスできません」の画面が出る | 自分がメンバーではないプロジェクトのタスクを開いた | 自分のプロジェクトのタスクの番号で開く |
| 「404 ページが見つかりません」の画面 | その番号のタスクが無い。`/tasks/create/` も含めてタスクの画面が全部 404 になるときは、Step 1 の `app.register_blueprint(task_bp)` の行が無い | ターミナルの `GET /tasks/…/` の番号を見直す。全部が 404 なら Step 1 のコードと見比べて行を足し、`flask run` を起動し直す |
| 開発者ツールの「Cookies」の下に `http://127.0.0.1:5000` が無い。または表に `session` の行が無い | 開発者ツールを、アプリを開いていない別のタブで開いた。または `http://localhost:5000` で開いた。`localhost` は自分のパソコンを指す名前で、`127.0.0.1` と同じアプリが開くが、ブラウザは別のアドレスとして Cookie を分けて持つ | 同じタブで `http://127.0.0.1:5000/tasks/create/` を開いてから F12 を押し直す |
| `session` の行の Secure に ✓ が付いている | 前に `--debug` を付けずに `flask run` を起動し、そのときの Cookie が残っている | `poetry run flask run --debug` で起動していることを確かめ、右上の「ログアウト」を押してからログインし直す。Cookie が送り直され、Secure が空になる |
| `--debug` を付けない `flask shell` でも `app.config["SESSION_COOKIE_SECURE"]` が `False` | Step 1 の `SESSION_COOKIE_SECURE` の行が無いか、`not` が抜けている | Step 1 のコードと見比べて直し、`flask shell` を開き直す |

### Step 7: git add と git commit でこの Day の終わりを残す（3分）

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
	modified:   app/__init__.py

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/routes/task.py
	app/templates/task/

no changes added to commit (use "git add" and/or "git commit -a")
```

`app/templates/task/` はフォルダごと新しいので、中の 3 つのファイルをまとめて 1 行で示しています。

```mermaid
flowchart LR
    A["app/__init__.py<br>app/routes/task.py<br>app/templates/task/ の 3 つ"] -->|git add .| B["次の記録に入れるもの"]
    B -->|git commit| C["今日の記録"]
```

```text
git add .
git commit -m "タスクの作成・詳細と、本番で Cookie を HTTPS に限る設定"
```

```text
[main 3340b34] タスクの作成・詳細と、本番で Cookie を HTTPS に限る設定
 5 files changed, 205 insertions(+)
 create mode 100644 app/routes/task.py
 create mode 100644 app/templates/task/_form.html
 create mode 100644 app/templates/task/detail.html
 create mode 100644 app/templates/task/new.html
```

`[main` の後ろの 7 文字はあなたの画面では違う文字になります。`5 files changed` は 5 つのファイルを記録に入れたという意味です。`create mode` の 4 行が今日作ったファイルです。`app/__init__.py` は書き足しただけなので `create mode` の行には出ません。

もう一度 `git status` を打ちます。`Your branch is ahead of 'origin/main' by 1 commit.` と `nothing to commit, working tree clean` の 2 行が出ます。1 行目は手元の記録が GitHub（記録をインターネット上に置いておくサービス）より 1 つ進んだという意味です。GitHub にも送るときは `git push` を打ちます（Day 18 と同じ命令です）。

#### 確認ポイント

- `git commit` の出力に `5 files changed` が出る
- もう一度 `git status` を打つと `nothing to commit, working tree clean` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `no changes added to commit` で始まる文 | `git add .` を打たずに `git commit` を打った | `git add .` を打ってから `git commit` を打ち直す |

## 今日手に入れたもの

`/tasks/create/` でタスクを作り、`/tasks/<番号>/` で 1 件ずつ見られるようになりました。作成画面に並ぶプロジェクトは自分が入っているものだけです。他の人のタスクの番号を打っても、「403 アクセスできません」の画面で止まります。

ログインの Cookie は、`--debug` を付けない本番の起動では HTTPS の通信にしか乗りません。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| `SESSION_COOKIE_SECURE` | `True` にするとログインの Cookie に Secure の印が付き、ブラウザが HTTPS の通信でしか送らなくなる設定 |
| `app.debug` | `--debug` を付けて起動したときに `True` になる値 |
| `{% include %}` | 別のテンプレートの中身を、その位置に差し込む書き方 |
| `hasattr` | 値にその名前の属性があるかを `True` か `False` で返す関数 |
| `A if 条件 else B` | 条件が正しければ A、違えば B になる書き方。Python でも Jinja でも使える |
| パンくずリスト | 今いる画面の場所を「ホーム / プロジェクト / タスク」のようにリンクで並べたもの |

## 理解チェック

今日書いたコードと、画面に出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. `app.config["SESSION_COOKIE_SECURE"] = not app.debug` を `True` と決め打ちにしなかったのはなぜですか。**

A. 手元の `http://127.0.0.1:5000` は HTTPS ではないからです。手元では `--debug` で起動して Secure を外し、本番では `--debug` を付けずに起動して Secure を付けます。1 行で両方に合わせています。

**Q2. 他の人のプロジェクトの番号を、作成画面の「プロジェクト」の値に書き換えて送ると何が起きますか。**

A. 保存されず、プロジェクトの欄の下に `Not a valid choice.` が出ます。`_task_form` が選択肢を自分の使えるプロジェクトだけで作りました。`SelectField` は選択肢に無い値を受け付けません。

**Q3. 保存した直後の詳細画面でブラウザの再読み込みを押すと、タスクは 2 件になりますか。**

A. なりません。保存の後に `redirect` で `/tasks/1/` へ送ったので、再読み込みで送り直されるのは詳細画面の GET です。保存の POST は送り直されません。

## 次回予告

明日の Day 20 では、詳細画面の空いていた場所に編集・完了の切り替え・削除のボタンを足します。

今日の `_can_edit_task` と `_can_delete_task` が、ボタンを出す人を決めます。

---

## 次に読むもの

- 前の日: [Day 18](./day18_プロジェクトの作成・編集・削除とGitHubへのpush.md)
- 次の日: [Day 20](./day20_タスクの編集・削除・完了の切り替えとモデルでの入力チェック.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 19: タスクの作成・詳細と、本番で Cookie を HTTPS に限る設定 |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
