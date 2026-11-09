# Day 21: タスク一覧・絞り込み・一括完了

タスクを 1 件ずつ作る・見る・直す・消すところまでは Day 20 でできるようになりました。けれども作ったタスクを並べて見る画面はまだありません。今は番号を覚えて URL に打ち込まないとタスクを開けません。

今日はタスクを表に並べる一覧画面を作ります。キーワードや担当者で表を絞り込む入力欄と、チェックを付けたタスクをまとめて「完了」にするボタンも付けます。

## 今日のゴール

今日の作業を終えればナビの「タスク」から `http://127.0.0.1:5000/tasks/` の一覧画面を開けます。キーワードやステータスを選んで「絞り込む」を押すと条件に合うタスクだけが表に残ります。

- [ ] `app/routes/task.py` に一覧・マイタスク・一括完了のビュー関数を書く
- [ ] 一覧画面 `list.html` に絞り込みの入力欄と一括完了のボタンを置く
- [ ] タスクの表を部品 `_table.html` に分ける
- [ ] Task のモデルに「作業中かどうか」を返す `is_doing` を足す
- [ ] ナビに「プロジェクト」と「タスク」のリンクを足す
- [ ] ブラウザで絞り込みと一括完了を試してから今日の変更を commit する

## なぜこれをやるのか

タスクが 10 件、20 件と増えたら番号で 1 件ずつ開くやり方では追いきれません。一覧の表があれば期限や担当者を横に並べて見比べられます。

一覧が長くなれば今度は「自分の担当で、まだ終わっていないもの」のように条件で探したくなります。その条件をデータベースへの問い合わせ（クエリ）に組み立てるのが今日の中心です。画面の入力欄で選ばれた条件だけを 1 つずつ問い合わせに足していきます。

一括完了のボタンがあれば終わったタスクを 1 件ずつ開いて完了にする手間が省けます。他の人のタスクを混ぜないための判定も一緒に書きます。まとめて書き換える処理だからです。

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| 条件を組み立てる検索 | じょうけんをくみたてるけんさく | 入力された条件だけを `filter` で問い合わせに足していく。`ilike` は部分一致、`or_` は「どれか 1 つに合う」、`in_` は「この中のどれか」、`filter` を重ねると「全部に合う」（AND） | ネットのお店で「靴」と打ってから色を「黒」、値段を「5000 円以下」と選ぶ。条件を足すたびに候補が減る |

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | 一覧・マイタスク・一括完了のビューを書く | 44分 |
| Step 2 | 一覧画面を書く | 34分 |
| Step 3 | タスクの表を部品にする | 23分 |
| Step 4 | 作業中かどうかを返すプロパティを足す | 9分 |
| Step 5 | ナビにプロジェクトとタスクを足す | 10分 |
| Step 6 | flask run で画面を開いて確かめる | 10分 |
| Step 7 | git add と git commit でこの Day の終わりを残す | 3分 |

**合計時間**: 約 133 分です。

上の表の時間は手を動かす分だけです。今日は `task.py` と `list.html` に書く行が多めです。検索の条件の説明を読む時間も要ります。エラーを直す時間と合わせて 20 分ほどを足してください。全部で約 153 分です。2 回に分けるなら Step 3 の確認が終わったところで区切ると続きを始めやすくなります。

### Step 1: 一覧・マイタスク・一括完了のビューを書く（44分）

`app/routes/task.py` に 4 つの関数を足します。今日書く行の半分近くがここに入ります。そこで 8 つのコードに分けて順に書き足します。

| 関数 | URL | 役割 |
|------|-----|------|
| `_render_task_list` | なし | 絞り込みの条件に合うタスクを集めて一覧画面を返す |
| `list_tasks` | `/tasks/` | 見られるタスクを全部並べる |
| `my_tasks` | `/tasks/my_tasks/` | 自分が担当のタスクだけを並べる |
| `bulk_complete` | `/tasks/bulk-complete` | チェックを付けたタスクをまとめて完了にする |

一覧とマイタスクで違うのは並べるタスクの条件 1 つだけです。画面は同じです。そこで中身を 1 つの関数 `_render_task_list` にまとめて 2 つの URL から呼び分けます。

#### 条件を読み取って見られるタスクを集める

`_accessible_projects` の下に足します。

```python
# filepath: app/routes/task.py
# ◆ _accessible_projects の後に追加
def _render_task_list(is_my_tasks):
    projects = _accessible_projects()
    filters = {
        "keyword": request.args.get("keyword", "").strip(),
        "project_id": request.args.get("project_id", type=int),
        "assignee_id": request.args.get("assignee_id", type=int),
        "status": request.args.get("status", ""),
        "priority": request.args.get("priority", type=int),
    }
    if is_my_tasks:
        filters["assignee_id"] = current_user.id

    query = db.select(Task).filter(Task.project_id.in_([p.id for p in projects]))

    tasks = db.session.execute(query.order_by(Task.created_at.desc())).scalars().all()
    return render_template(
        "task/list.html",
        tasks=tasks,
        projects=projects,
        filters=filters,
        is_my_tasks=is_my_tasks,
    )
```

絞り込みの条件は URL の `?` より後ろに入って届きます。この部分をクエリ文字列と呼びます。たとえば `/tasks/?keyword=原稿&status=todo` では `keyword` が `原稿`、`status` が `todo` です。`request.args.get("名前")` でその値を取り出せます（Day 11）。

| 書き方 | 取り出した値 |
|--------|-------------|
| `request.args.get("keyword", "")` | 文字。無ければ 2 つ目の `""`（空の文字） |
| `request.args.get("project_id", type=int)` | 数。無いときや数に直せないときは `None` |
| `.strip()` | 文字の前後の空白を取り除く。空白だけを打った人も「キーワードなし」と同じになる |

取り出した値は辞書 `filters` にまとめます。この辞書は画面にも渡します。絞り込んだ後の画面の入力欄に選んだ条件を残しておくためです。

マイタスクのときは `filters["assignee_id"]` を自分の番号で上書きします。人が選んだ担当者の代わりに「担当者が自分」という条件を入れるわけです。

`Task.project_id.in_([…])` は「プロジェクトの番号がこのリストのどれかに入っている」という条件です。リストの中身は `_accessible_projects()`（Day 19）が返すプロジェクトの番号です。返るのは自分がメンバーになっているプロジェクトです（管理者なら全部）。この Day ではこれを「見てよいプロジェクト」と呼びます。この条件を最初に入れておけば他の人のプロジェクトのタスクは表に出ません。後でどんな条件を足しても同じです。

`order_by(Task.created_at.desc())` は作った日時の新しい順に並べます。`desc` は「大きい順（降順）」の意味です。

#### 選ばれた条件だけを足す

`_render_task_list` を置き換えて条件を足す行を入れます。`query = …` の行と `tasks = …` の行の間に 13 行が入ります。この Day で「N 行が入ります」と書くときは空行を数えません。

```python
# filepath: app/routes/task.py
# ◆ _render_task_list を置き換え
# ...
    query = db.select(Task).filter(Task.project_id.in_([p.id for p in projects]))
    if filters["keyword"]:
        pattern = f"%{filters['keyword']}%"
        query = query.filter(
            db.or_(Task.title.ilike(pattern), Task.description.ilike(pattern))
        )
    if filters["project_id"]:
        query = query.filter(Task.project_id == filters["project_id"])
    if filters["assignee_id"]:
        query = query.filter(Task.assignee_id == filters["assignee_id"])
    if filters["status"] in [status.value for status in TaskStatus]:
        query = query.filter(Task.status == TaskStatus(filters["status"]))
    if filters["priority"]:
        query = query.filter(Task.priority == filters["priority"])

    tasks = db.session.execute(query.order_by(Task.created_at.desc())).scalars().all()
# ...
```

5 つの `if` のうち 4 つは同じ形です。値が入っていれば `query = query.filter(…)` で条件を 1 つ足します。空なら何もしません。「すべてのプロジェクト」のように何も選ばれていない欄は条件に入りません。ステータスの `if` だけは形が違います。理由はこの後の表の下で説明します。

```mermaid
flowchart TD
    A["見てよいプロジェクトのタスク"] --> B{"キーワードがある？"}
    B -- ある --> B2["タイトルか説明に含む"]
    B -- 無い --> C
    B2 --> C{"プロジェクトを選んだ？"}
    C -- 選んだ --> C2["そのプロジェクトだけ"]
    C -- 無い --> D["担当者・ステータス・優先度も<br>選ばれていれば足す"]
    C2 --> D
    D --> E["新しい順に並べて取り出す"]
```

`filter` を重ねると条件は「全部に合う」（AND）でつながります。`db.and_(条件1, 条件2)` と書くのと同じ意味です。だから `and_` を書かずに済みます。

キーワードの条件は 3 つの部品でできています。

| 部品 | 意味 |
|------|------|
| `f"%{filters['keyword']}%"` | 打った言葉の前後に `%` を付ける。`%` は「何文字でもよい」の印。`%原稿%` は「どこかに原稿を含む」 |
| `Task.title.ilike(pattern)` | タイトルがその形に合う。`like` に `i` を付けた `ilike` は英字の大文字と小文字を区別しない |
| `db.or_(A, B)` | A と B のどちらかに合えばよい。タイトルか説明のどちらかに言葉があれば表に残す |

ステータスだけは `if filters["status"]:` ではなく、`in [status.value for status in TaskStatus]` で確かめています。`[…]` は `TaskStatus`（Day 15）の値を集めたリスト `["todo", "in_progress", "done"]` です。リストに無い値をそのまま `TaskStatus(…)` に渡すとエラーで止まるので、先に照らし合わせます。URL を手で書き換えて `?status=zzz` のような値を送られても、リストに無い値は条件に使いません。


#### 選択欄の中身も画面に渡す

もう一度 `_render_task_list` を置き換えます。担当者の選択欄に並べるユーザーと、ステータス・優先度の選択肢を `render_template` に足します。

```python
# filepath: app/routes/task.py
# ◆ _render_task_list を置き換え
# ...
    tasks = db.session.execute(query.order_by(Task.created_at.desc())).scalars().all()
    users = (
        db.session.execute(db.select(User).filter_by(is_active=True)).scalars().all()
    )
    return render_template(
        "task/list.html",
        tasks=tasks,
        projects=projects,
        users=users,
        filters=filters,
        task_statuses={status.value: status.label for status in TaskStatus},
        task_priorities={priority.value: priority.label for priority in TaskPriority},
        is_my_tasks=is_my_tasks,
    )
```

`users` は有効なユーザー全員です。タスクの作成画面の担当者の欄（Day 19）と同じ集め方です。

`{status.value: status.label for status in TaskStatus}` は内包表記（Day 7）の辞書の形です。`for` で取り出した 1 つずつから `値: 表示名` の組を作ります。

| 渡す名前 | 中身 |
|---------|------|
| `task_statuses` | `{"todo": "未対応", "in_progress": "進行中", "done": "完了"}` |
| `task_priorities` | `{1: "低", 2: "中", 3: "高"}` |

選択肢は画面へ直接書かずに Enum から作ります。Enum へ選択肢を足したとき画面を直さなくて済むからです。

#### 一覧とマイタスクの URL

`_render_task_list` の下に足します。

```python
# filepath: app/routes/task.py
# ◆ _render_task_list の後に追加
@task_bp.route("/")
@login_required
def list_tasks():
    return _render_task_list(is_my_tasks=False)


@task_bp.route("/my_tasks/")
@login_required
def my_tasks():
    return _render_task_list(is_my_tasks=True)
```

2 つの関数は `is_my_tasks` に渡す値だけが違います。`task_bp` の `url_prefix` は `/tasks` です。だから `"/"` は `/tasks/`、`"/my_tasks/"` は `/tasks/my_tasks/` になります。どちらにも `@login_required` を付けます。ログインしていない人はログイン画面へ送られます。

#### 一括完了を受ける bulk_complete

ファイルの最後の関数 `toggle_task_complete` の下に足します。まずは「何も選ばれていない」ときの処理までです。

```python
# filepath: app/routes/task.py
# ◆ toggle_task_complete の後に追加
@task_bp.route("/bulk-complete", methods=["POST"])
@login_required
def bulk_complete():
    # フォームから選択されたタスクIDを取得
    # PostgreSQL は integer の列と文字列を比べられないので、int にしてから使う
    task_ids = request.form.getlist("task_ids", type=int)

    if not task_ids:
        flash("タスクが選択されていません", "warning")
        return redirect(url_for("task.list_tasks"))

    return redirect(url_for("task.list_tasks"))
```

一覧の表の各行には Step 3 でチェックボックス（四角に印を付ける入力欄）を置きます。どれも名前は `task_ids` です。同じ名前の欄に印が 3 つ付いていれば値も 3 つ届きます。`request.form.getlist("task_ids")` はその全部をリストで受け取ります（Day 11）。

`type=int` で番号を数に直すのは本番の PostgreSQL のためです（コメントに書いたとおりです）。手元の SQLite は文字の `"1"` と数の `1` を比べても通ります。PostgreSQL は数の列と文字を比べるとエラーにします。手元では通るのに本番では止まる違いです。だから最初から数に直しておきます。

`methods=["POST"]` だけを受けるのはタスクを書き換える URL だからです。ブラウザのアドレス欄に打った URL は GET で送られます。この URL は GET を受けないので `405 Method Not Allowed` で断られます。

#### 自分が直してよいタスクだけを取り出す

`bulk_complete` を置き換えます。`if not task_ids:` の 3 行の下に `try` から始まる 16 行が入ります。

```python
# filepath: app/routes/task.py
# ◆ bulk_complete を置き換え
# ...
        flash("タスクが選択されていません", "warning")
        return redirect(url_for("task.list_tasks"))

    try:
        # 選択されたタスクを取得（権限チェック付き）
        query = db.select(Task).filter(
            Task.id.in_(task_ids),
            # 見られるプロジェクトのタスクで、自分が作成したか担当しているものだけ
            Task.project_id.in_([p.id for p in _accessible_projects()]),
            db.or_(
                Task.created_by == current_user.id,
                Task.assignee_id == current_user.id,
            ),
        )
        tasks = db.session.execute(query).scalars().all()

    except Exception as e:
        db.session.rollback()
        flash("タスクの更新に失敗しました", "danger")
        current_app.logger.error(f"一括完了に失敗しました: {e}")

    return redirect(url_for("task.list_tasks"))
```

送られてきた番号をそのまま信じて書き換えることはしません。ブラウザの開発者ツールを使えばチェックボックスの値は他の人のタスクの番号に書き換えられます。そこで 3 つの条件を全部満たすタスクだけを取り出します。

| 条件 | 意味 |
|------|------|
| `Task.id.in_(task_ids)` | 印を付けた番号のどれか |
| `Task.project_id.in_([…])` | 見てよいプロジェクト（自分がメンバーのプロジェクト）のタスク |
| `db.or_(作成者が自分, 担当者が自分)` | 自分が作ったか自分が担当している |

`filter` に `,` で並べた条件は `filter` を重ねたときと同じく AND でつながります。3 つ目の条件はタスクを直してよい人を決めた `_can_edit_task`（Day 19）の「作成者か担当者」と同じ決まりです。1 件ずつ関数で確かめる代わりに問い合わせの条件に入れてまとめて絞っています。

ただし `_can_edit_task` には「管理者なら誰のタスクでも直せる」という決まりもあります。一括完了の条件にはそれを入れていません。管理者は Day 25 で出てきます。管理者でも一括完了できるのは自分が作ったか担当しているタスクだけです。

`try` と `except` は途中でエラーが起きたときの受け皿です（Day 8）。`db.session.rollback()` で書きかけの変更を取り消します。画面には「タスクの更新に失敗しました」を出します。`current_app.logger.error(…)` はエラーの中身をターミナルに書き出す行です。ログ（動いた記録）を残しておけば画面に出さなかった原因を後から調べられます。

#### 取り出したタスクを完了にする

`bulk_complete` を置き換えます。`tasks = …` の行と `except` の行の間に 10 行が入ります。

```python
# filepath: app/routes/task.py
# ◆ bulk_complete を置き換え
# ...
        tasks = db.session.execute(query).scalars().all()

        if not tasks:
            flash("更新可能なタスクがありません", "warning")
            return redirect(url_for("task.list_tasks"))

        # 一括でステータスを「完了」に更新
        done_count = 0
        for task in tasks:
            if task.status != TaskStatus.DONE:  # 既に完了していないもののみ
                task.status = TaskStatus.DONE
                task.updated_at = datetime.utcnow()
                done_count += 1

    except Exception as e:
# ...
```

`if not tasks:` は印を付けた番号が全部「自分が直せないタスク」だったときです。条件で全部はじかれたら `tasks` は空のリストになります。

`for` で 1 件ずつ見ます。まだ完了でないものだけを `TaskStatus.DONE` にします。`done_count += 1` は `done_count = done_count + 1` を短く書いたものです。完了にした件数を数えています。もとから完了だったタスクは数えません。

#### 保存して結果を知らせる

最後にもう一度 `bulk_complete` を置き換えます。`done_count += 1` の行と `except` の行の間に 6 行が入ります。

```python
# filepath: app/routes/task.py
# ◆ bulk_complete を置き換え
# ...
                done_count += 1

        # データベースに保存
        db.session.commit()

        if done_count > 0:
            flash(f"{done_count}個のタスクを完了にしました！", "success")
        else:
            flash("選択されたタスクは既に完了しています", "info")

    except Exception as e:
# ...
```

`db.session.commit()` は `for` の外にあります。何件書き換えても保存は 1 回です。途中でエラーが起きれば `except` の `rollback` に進みます。1 件も保存されません。半分だけ完了になった状態は残りません。

`bulk_complete` が受けてから一覧に戻るまでのやり取りをまとめます。

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant F as bulk_complete
    participant D as データベース
    B->>F: POST /tasks/bulk-complete（task_ids=1, task_ids=3）
    F->>D: 番号・見てよいプロジェクト・作成者か担当者で絞って取り出す
    F->>F: 完了でないものを DONE にして数える
    F->>D: commit（1 回だけ）
    F-->>B: 302 で /tasks/ へ（メッセージ付き）
```

#### 確認方法

`list.html` はまだ無いので画面は開けません。URL が登録されたかを `flask routes` で確かめます。

```text
poetry run flask routes
```

```text
Endpoint                   Methods    Rule
-------------------------  ---------  ------------------------------------
main.index                 GET        /
project.create             GET, POST  /projects/create/
project.delete             POST       /projects/<int:project_id>/delete/
project.detail             GET        /projects/<int:project_id>/
project.detail             GET        /projects/<int:project_id>
project.edit               GET, POST  /projects/<int:project_id>/edit/
project.list_projects      GET        /projects/
static                     GET        /static/<path:filename>
task.bulk_complete         POST       /tasks/bulk-complete
task.create                GET, POST  /tasks/create/
task.delete                POST       /tasks/<int:task_id>/delete/
task.detail                GET        /tasks/<int:task_id>/
task.edit                  GET, POST  /tasks/<int:task_id>/edit/
task.list_tasks            GET        /tasks/
task.my_tasks              GET        /tasks/my_tasks/
task.toggle_task_complete  POST       /tasks/<int:task_id>/toggle-complete
user.change_password       GET, POST  /user/change_password
user.change_password       GET, POST  /change_password
user.edit_profile          GET, POST  /profile/edit
user.login                 GET, POST  /login
user.logout                GET, POST  /logout
user.profile               GET        /profile
user.register              GET, POST  /register
```

`task.bulk_complete`・`task.list_tasks`・`task.my_tasks` の 3 行が増えました。`task.bulk_complete` の Methods の列は `POST` だけです。

続けて条件を足すと問い合わせがどう変わるかを `flask shell` で見てみます。`poetry run flask shell` を打って `>>>` が出たら 1 行ずつ打ちます。`query = query.filter(…)` の行は長いので折り返さずに 1 行で打ちます。

```text
>>> from app import db
>>> from app.models.task import Task
>>> query = db.select(Task).filter(Task.project_id.in_([1, 2]))
>>> print(query.whereclause)
task.project_id IN (__[POSTCOMPILE_project_id_1])
>>> pattern = "%原稿%"
>>> query = query.filter(db.or_(Task.title.ilike(pattern), Task.description.ilike(pattern)))
>>> print(query.whereclause)
task.project_id IN (__[POSTCOMPILE_project_id_1]) AND (lower(task.title) LIKE lower(:title_1) OR lower(task.description) LIKE lower(:description_1))
>>> exit()
```

`query.whereclause` は問い合わせの条件の部分（SQL の `WHERE` の後ろ）です。`filter` を足した後は前の条件の後ろに `AND` で新しい条件がつながりました。`ilike` は `lower(…) LIKE lower(…)` になっています。両方を小文字にそろえてから比べるので大文字と小文字の違いが消えます。

`:title_1` や `__[POSTCOMPILE_…]` は値を入れる場所の印です。`%原稿%` や `[1, 2]` は SQL の文の中へ埋め込まれません。実行するときに文とは別に渡されます。画面で打たれた言葉に SQL の記号が混ざっていても命令として読まれることはありません。

#### 確認ポイント

- `poetry run flask routes` に `task.list_tasks`・`task.my_tasks`・`task.bulk_complete` の 3 行がある
- `flask shell` の 2 回目の `print` で条件が `AND` でつながって出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `AssertionError: View function mapping is overwriting an existing endpoint function: task.list_tasks` | `list_tasks` を 2 回書いた | 同じ名前の `def list_tasks` が 2 つ無いかを探して片方を消す |
| `IndentationError: unexpected indent` | 置き換えのコードの字下げが周りとずれた | `if` の行は空白 4 つ、その中の行は空白 8 つにそろえる |
| 一覧に `task.list_tasks` が出ない | `@task_bp.route("/")` の行が抜けた | `def list_tasks` の上の 2 行を見直す |
| `flask shell` で `NameError: name 'Task' is not defined` | `from app.models.task import Task` を打たずに進んだ | `import` の 2 行から打ち直す |

### Step 2: 一覧画面を書く（34分）

一覧画面 `list.html` を作ります。67 行あるので 4 回に分けて書き足します。

```text
app/templates/task/
├── _form.html
├── detail.html
├── edit.html
├── list.html    ← 今作る
└── new.html
```

画面は上から 3 つの部分に分かれます。

```mermaid
flowchart TD
    A["見出しとボタン<br>（マイタスク・新しいタスク）"] --> B["絞り込みのフォーム<br>method=get"]
    B --> C["一括完了のフォーム<br>method=post"]
    C --> D["タスクの表<br>（Step 3 の _table.html）"]
```

#### 見出しと一括完了のフォーム

`app/templates/task` を右クリックして `New File...` で `list.html` を作ります。まず見出しと一括完了のフォームを書きます。

```html
{# filepath: app/templates/task/list.html #}
{% extends "base.html" %}
{% block title %}{% if is_my_tasks %}マイタスク{% else %}タスク一覧{% endif %}{% endblock %}
{% block content %}
<div class="page">
  <div class="page-header">
    <h1 class="page-title">
      {% if is_my_tasks %}マイタスク{% else %}タスク一覧{% endif %}
    </h1>
    <div class="page-actions">
      <a href="{{ url_for('task.list_tasks') if is_my_tasks else url_for('task.my_tasks') }}" class="btn btn-outline-secondary">{{ "すべてのタスク" if is_my_tasks else "マイタスク" }}</a>
      <a href="{{ url_for('task.create') }}" class="btn btn-primary">新しいタスク</a>
    </div>
  </div>

  <form method="post" action="{{ url_for('task.bulk_complete') }}">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />
    <div class="d-flex justify-content-between align-items-center mb-2">
      <span class="text-muted small">{{ tasks|length }} 件</span>
      <button type="submit" class="btn btn-sm btn-outline-success">選んだタスクを完了にする</button>
    </div>
    {% with selectable = true %}{% include "task/_table.html" %}{% endwith %}
  </form>
</div>
{% endblock %}
```

1 つのテンプレートで一覧とマイタスクの 2 つの画面を出します。`is_my_tasks` は Step 1 のビューから渡した値です。見出しとブラウザのタブに出る題が「マイタスク」か「タスク一覧」に切り替わります。

右上のボタンも `A if 条件 else B`（Day 19）で切り替えます。一覧にいるときは「マイタスク」へ、マイタスクにいるときは「すべてのタスク」へのリンクになります。

一括完了のフォームは `method="post"` です。データを書き換える送信には CSRF（別のサイトから勝手に送信させる攻撃）を防ぐ合言葉 `csrf_token` が要ります。それを見えない欄に入れます（Day 12）。このフォームは `AppForm` のクラスを使いません。だから `form.hidden_tag()` の代わりに `csrf_token()` を直接書いています。

`{{ tasks|length }}` はタスクの件数です。`length` は数を返すフィルターです（Day 17）。

`{% with selectable = true %}…{% endwith %}` はその間でだけ使える変数 `selectable` を作る書き方です。間にある `{% include %}` は `_table.html` を読み込みます。`_table.html` は `selectable` が `true` なら各行にチェックボックスを出します。表の部品を他の画面で使うときに `selectable` を渡さずに読み込めばチェックボックスの無い表になります。

#### キーワードの入力欄と「絞り込む」ボタン

`block content` を置き換えて見出しと一括完了のフォームの間に絞り込みのフォームを入れます。

```html
{# filepath: app/templates/task/list.html #}
{# ◆ block content を置き換え #}
{# ... #}
      <a href="{{ url_for('task.create') }}" class="btn btn-primary">新しいタスク</a>
    </div>
  </div>

  <form method="get" action="{{ url_for('task.my_tasks') if is_my_tasks else url_for('task.list_tasks') }}" class="row g-2 mb-4 filter-bar">
    <div class="col-md-3">
      <input type="text" class="form-control" name="keyword" value="{{ filters.keyword }}" placeholder="タイトルまたは説明">
    </div>
    <div class="col d-grid">
      <button type="submit" class="btn btn-outline-secondary text-nowrap">絞り込む</button>
    </div>
  </form>

  <form method="post" action="{{ url_for('task.bulk_complete') }}">
{# ... #}
```

絞り込みのフォームは `method="get"` です。GET で送ると入力欄の名前と値が `?keyword=原稿` の形で URL の後ろに付きます。それを Step 1 の `request.args` が読みます。検索はデータを書き換えないので POST にする理由がありません。URL に条件が残るのも GET の良いところです。絞り込んだ画面をブックマークすれば同じ条件の表をまた開けます。

| フォーム | method | 送り先 | `csrf_token` |
|---------|--------|-------|-------------|
| 絞り込み | get | 今いる画面（一覧かマイタスク） | 要らない |
| 一括完了 | post | `/tasks/bulk-complete` | 要る |

`value="{{ filters.keyword }}"` で絞り込んだ後も打った言葉が入力欄に残ります。`placeholder` は欄が空のときに薄く出る説明の文字です。

`class="row g-2 mb-4 filter-bar"` の `row g-2` と `col-md-3` は Bootstrap（見た目を整える CSS の部品集）の並べ方です。横幅を 12 に分けて数えます。`col-md-3` は 3 つ分の幅を使います。`filter-bar` は絞り込みの欄の並びを白い帯で囲む `tokens.css` の class です。「絞り込む」ボタンの `text-nowrap` は、ボタンの文字を途中で折り返さない Bootstrap の class です。

#### プロジェクトと担当者の選択欄

`block content` を置き換えてキーワードの欄と「絞り込む」ボタンの間に 2 つの選択欄を入れます。

```html
{# filepath: app/templates/task/list.html #}
{# ◆ block content を置き換え #}
{# ... #}
      <input type="text" class="form-control" name="keyword" value="{{ filters.keyword }}" placeholder="タイトルまたは説明">
    </div>
    <div class="col-md-2">
      <select class="form-select" name="project_id">
        <option value="">すべてのプロジェクト</option>
        {% for project in projects %}
        <option value="{{ project.id }}" {% if filters.project_id == project.id %}selected{% endif %}>{{ project.name }}</option>
        {% endfor %}
      </select>
    </div>
    {% if not is_my_tasks %}
    <div class="col-md-2">
      <select class="form-select" name="assignee_id">
        <option value="">すべての担当者</option>
        {% for user in users %}
        <option value="{{ user.id }}" {% if filters.assignee_id == user.id %}selected{% endif %}>{{ user.name }}</option>
        {% endfor %}
      </select>
    </div>
    {% endif %}
    <div class="col d-grid">
{# ... #}
```

選択欄の 1 行目 `<option value="">` は値が空です。これを選んで送れば Step 1 の `request.args.get("project_id", type=int)` は `None` を返します。だからプロジェクトの条件は足されません。

`{% if filters.project_id == project.id %}selected{% endif %}` は前回選んだ項目に `selected` を付けます。`selected` の付いた項目は画面を開いた時点で選ばれています。`filters.project_id` は Step 1 で `type=int` にした数です。だから `project.id` の数とそのまま比べられます。

担当者の欄は `{% if not is_my_tasks %}` の中です。マイタスクの担当者は自分に決まっているので欄を出しません。

#### ステータスと優先度の選択欄

`block content` を置き換えて担当者の欄の `{% endif %}` と「絞り込む」ボタンの間に入れます。

```html
{# filepath: app/templates/task/list.html #}
{# ◆ block content を置き換え #}
{# ... #}
    {% endif %}
    <div class="col-md-2">
      <select class="form-select" name="status">
        <option value="">すべてのステータス</option>
        {% for value, label in task_statuses.items() %}
        <option value="{{ value }}" {% if filters.status == value %}selected{% endif %}>{{ label }}</option>
        {% endfor %}
      </select>
    </div>
    <div class="col-md-2">
      <select class="form-select" name="priority">
        <option value="">すべての優先度</option>
        {% for value, label in task_priorities.items() %}
        <option value="{{ value }}" {% if filters.priority == value %}selected{% endif %}>{{ label }}</option>
        {% endfor %}
      </select>
    </div>
    <div class="col d-grid">
{# ... #}
```

`task_statuses.items()` は辞書の `値: 表示名` の組を 1 つずつ取り出します。`{% for value, label in … %}` で組の左を `value`、右を `label` に受けます。

| 辞書の組 | `<option>` になった形 |
|---------|---------------------|
| `"todo": "未対応"` | `<option value="todo">未対応</option>` |
| `3: "高"` | `<option value="3">高</option>` |

送られるのは `value` の側（`todo` や `3`）です。画面に出るのは `label` の側（`未対応` や `高`）です。

#### 確認方法

`poetry run flask run --debug` で起動してログインします。アドレス欄に `http://127.0.0.1:5000/tasks/` と打って開きます。まだナビにリンクが無いので URL を直接打ちます。

今はエラーの画面になります。上のほうに次の 1 行が出ます。

```text
jinja2.exceptions.TemplateNotFound: task/_table.html
```

`list.html` の `{% include "task/_table.html" %}` がまだ無い部品を読もうとして止まりました。このエラーは `list.html` が読まれた印です。このまま Step 3 に進みます。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- `app/templates/task/list.html` が 67 行になっている
- `/tasks/` を開くと `TemplateNotFound: task/_table.html` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateNotFound: task/list.html` | `list.html` を `task` フォルダの外に作った | `app/templates/task/list.html` に移す |
| `jinja2.exceptions.TemplateSyntaxError: Encountered unknown tag 'endblock'.` で始まる文 | `{% endwith %}` が抜けた。文の後半に `looking for 'endwith'` と出る | `{% include "task/_table.html" %}` の後ろに `{% endwith %}` を足す |
| `werkzeug.routing.exceptions.BuildError: Could not build url for endpoint 'task.bulk_complet'` で始まる文 | `url_for` の中の名前の綴りが違う | 末尾の `Did you mean 'task.bulk_complete' instead?` を見て綴りを直す |

### Step 3: タスクの表を部品にする（23分）

タスクを並べる表を部品のファイル `_table.html` に分けて作ります。一覧とマイタスクの両方がこの部品を読み込みます。明日の Day 22 ではプロジェクトの詳細画面にも同じ表を置きます。表の列を 1 つ足すときに直すのは部品の 1 か所で済みます。

```text
app/templates/task/
├── _form.html
├── _table.html  ← 今作る
├── detail.html
├── edit.html
├── list.html
└── new.html
```

#### 見出しの行とタイトルの列

`app/templates/task` を右クリックして `New File...` で `_table.html` を作ります。まず見出しの行と各行のタイトルの列を書きます。

```html
{# filepath: app/templates/task/_table.html #}
<table class="table table-hover table-card">
  <thead>
    <tr>
      {% if selectable %}<th>選択</th>{% endif %}
      <th>タイトル</th>
      <th>プロジェクト</th>
      <th>担当者</th>
      <th>ステータス</th>
      <th>優先度</th>
      <th>期限</th>
      <th>作業時間</th>
    </tr>
  </thead>
  <tbody>
    {% for task in tasks %}
    <tr class="{% if task.is_overdue %}row-overdue{% endif %}">
      <td>
        <a href="{{ url_for('task.detail', task_id=task.id) }}">{{ task.title }}</a>
        {% if task.is_doing %}<span class="doing-mark">作業中</span>{% endif %}
      </td>
    </tr>
    {% endfor %}
  </tbody>
</table>
```

このファイルには `{% extends %}` も `{% block %}` もありません。`list.html` の `{% include %}` の位置にそのまま差し込まれる部品だからです。`tasks` と `selectable` は読み込んだ側の `list.html` が持っている値をそのまま使えます。

`<thead>` は見出しの行、`<tbody>` はデータの行を入れる場所です。`{% for task in tasks %}` でタスク 1 件につき `<tr>`（表の 1 行）を 1 つ作ります。

`{% if task.is_overdue %}row-overdue{% endif %}` は期限を過ぎて完了していないタスクの行に `row-overdue` を付けます。配布の `tokens.css` は、この class の行を薄い赤の背景にします。`is_overdue` は Task のモデルにあるプロパティです（Day 16）。

タイトルはリンクにして詳細画面 `/tasks/<番号>/` を開けるようにします。横の `task.is_doing` は Step 4 で Task のモデルに足すプロパティです。今はまだありません。Jinja は無い名前を読んでもエラーにせず空の値として扱います。だから今は `{% if %}` が成り立たず「作業中」の印は出ません。`doing-mark` は「作業中」の文字を小さな茶色の字にする `tokens.css` の class です。

#### 残りの列と、タスクが無いときの行

`ファイル全体を置き換え` でチェックボックスの列と、タイトルの後ろの 6 つの列を足します。最後にタスクが 1 件も無いときの行も足します。

```html
{# filepath: app/templates/task/_table.html #}
{# ◆ ファイル全体を置き換え #}
{# ... #}
    <tr class="{% if task.is_overdue %}row-overdue{% endif %}">
      {% if selectable %}
      <td><input type="checkbox" class="form-check-input" name="task_ids" value="{{ task.id }}"></td>
      {% endif %}
      <td>
{# ... #}
      </td>
      <td>{{ task.project.name }}</td>
      <td>{{ task.assignee.name if task.assignee else '未割り当て' }}</td>
      <td><span class="status-badge status-{{ task.status_badge_color }}">{{ task.status_label }}</span></td>
      <td><span class="status-badge status-{{ task.priority_badge_color }}">{{ task.priority_label }}</span></td>
      <td>{{ task.due_date.strftime('%Y-%m-%d') if task.due_date else '-' }}</td>
      <td>{{ task.time_spent|format_time }}</td>
    </tr>
    {% else %}
    <tr>
      <td colspan="8" class="text-center text-muted py-4">タスクはありません</td>
    </tr>
    {% endfor %}
{# ... #}
```

`{# ◆ ファイル全体を置き換え #}` は「ファイルの 1 行目から最後の行までをこの中身に入れ替える」という印です。`{# ... #}` は、そこにある行をそのまま残すという意味で、打ちません。このブロックには `{# ... #}` が 3 つあり、それぞれ上のコードで書いた次の行を残します。

| `{# ... #}` | 残す行（上のコードのどこか） | 次に書いてある行 |
|------|------|------|
| 1 つ目（印のすぐ下） | 1 行目の `<table …>` から `{% for task in tasks %}` まで。見出しの行はそのまま | `<tr class="…">`（もとからある行） |
| 2 つ目（`<td>` の下） | タイトルのリンクの `<a …>` と、「作業中」の `{% if task.is_doing %}…` の 2 行 | `</td>`（もとからある行） |
| 3 つ目（いちばん下） | `</tbody>` と `</table>` の 2 行 | なし（ファイルの終わり） |

手で直すなら、もとからある行の間に新しい行を差し込みます。差し込むのは次の 3 か所です。

- `<tr class="…">` の下に、チェックボックスの 3 行
- `</td>` の下に、`<td>{{ task.project.name }}</td>` から作業時間の `<td>` までの 6 行
- `{% endfor %}` の上に、`{% else %}` から `</tr>` までの 4 行
もとの `</tr>` と `{% endfor %}` は、そのまま残ります。

チェックボックスの `name="task_ids"` と `value="{{ task.id }}"` が Step 1 の `request.form.getlist("task_ids", type=int)` に届く値です。印を付けた行の番号だけが送られます。

| 列 | 出すもの | 空のとき |
|----|---------|---------|
| 担当者 | `task.assignee.name` | 未割り当て |
| ステータス・優先度 | 色付きの札（Task のモデルの表示用のプロパティ） | なし |
| 期限 | `2026-11-13` の形 | `-` |
| 作業時間 | `format_time` で `0:00` の形（Day 17） | `0:00` |

`{% for %}` の中の `{% else %}` は `tasks` が空のときにだけ使われる行です。1 件でもあれば `{% else %}` から `{% endfor %}` までは出ません。`colspan="8"` は「8 列分をつなげて 1 つのマスにする」指定です。見出しの列が 8 つあるのでメッセージが表の幅いっぱいに広がります。

#### 確認方法

`poetry run flask run --debug` で起動し、ログインして `http://127.0.0.1:5000/tasks/` を開きます。Step 2 のエラーが消え、見出し「タスク一覧」の下に表が出ます。今あるのは Day 19 で作った `11月号の原稿を書く` の 1 件なので、表は 1 行です。Day 20 の `消してみるタスク` は消したので出ません。タスクが無ければ「タスクはありません」の 1 行が出ます。

Day 20 の最後にタスクを消したので今は `0 件` です。表には「タスクはありません」の 1 行だけが出ます。これが `{% else %}` の行です。

チェックボックスの列を見るにはタスクが要ります。`http://127.0.0.1:5000/tasks/create/` を開きます。Day 19 と同じタスクをもう一度作ります。次の値を入れて「保存」を押します。

| 欄 | 入れる値 |
|----|---------|
| タイトル | 11月号の原稿を書く |
| 説明 | 空のまま |
| ステータス | 未対応（最初から選ばれている） |
| 優先度 | 高 |
| プロジェクト | 自分のプロジェクト（画像では「社内報」） |
| 担当者 | 自分（ログイン中のユーザー。画像では hanako） |
| 期限 | 今日より後の日付（画像では 2026-11-13） |

保存すると詳細画面に移ります。URL は `/tasks/1/` です。Day 20 で消したタスクと同じ番号 1 がまた使われました。SQLite は表が空なら番号を 1 から振るからです。別の番号になっていても困りません。その数字を Step 4 で使います。

もう一度 `http://127.0.0.1:5000/tasks/` を開きます。件数が `1 件` になって表に 1 行が出ます。行の左にはチェックボックスがあります。タイトルの横に「作業中」の札はありません。`is_doing` をまだ足していないからです。

見出しの右の「マイタスク」を押します。見出しが「マイタスク」に変わって担当者の選択欄が消えます。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- タスクが 0 件の `/tasks/` に「タスクはありません」の 1 行が出る
- タスクを作った後の `/tasks/` で行の左にチェックボックスがある

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateNotFound: task/_table.html` | `_table.html` を `task` フォルダの外に作った。または名前の `_` が抜けた | `app/templates/task/_table.html` の場所と名前に直す |
| `jinja2.exceptions.TemplateSyntaxError: Unexpected end of template. Jinja was looking for the following tags: 'endfor'.` で始まる文 | `{% endfor %}` が抜けた | `{% else %}` の 3 行下に `{% endfor %}` があるかを見る |
| チェックボックスの列が出ない | `list.html` の `{% with selectable = true %}` が抜けた | Step 2 の最初のコードの `{% with %}` の行を見直す |

### Step 4: 作業中かどうかを返すプロパティを足す（9分）

Step 3 の表で使った `is_doing` を Task のモデルに足します。タスクの作業を始めた時刻 `start_at` が入っていれば「作業中」と答えるプロパティです。

`app/models/task.py` の `priority_badge_color` の下に足します。

```python
# filepath: app/models/task.py
# ◆ Task.priority_badge_color の後に追加
    @property
    def is_doing(self) -> bool:
        return self.start_at is not None
```

`@property` を付けたメソッドは `()` を付けずに `task.is_doing` と書いて読めます。ステータスの表示名を返す `status_label` と同じ書き方です（Day 16）。テンプレートからは値と同じ形で読めます。

`self.start_at is not None` は「`start_at` が空（`None`）ではない」という条件です。時刻が入っていれば `True`、空なら `False` を返します。`-> bool` は「`True` か `False` を返す」という目印です。

`start_at` の列は Task の表を作ったときからあります。そこに時刻を入れるボタンは作業時間を記録する日（Day 26）に足します。今は全部のタスクで空なので表に「作業中」の札は出ません。

```mermaid
flowchart LR
    A["start_at が空"] -->|is_doing| B["False<br>札を出さない"]
    C["start_at に時刻"] -->|is_doing| D["True<br>作業中の札"]
```

#### 確認方法

ボタンがまだ無いので `flask shell` で `start_at` に時刻を入れてみます。`is_doing` の答えが変わるかを確かめます。`poetry run flask shell` を打って `>>>` が出たら 1 行ずつ打ちます。`1` は Step 3 で作ったタスクの番号です（詳細画面の URL `/tasks/1/` の数字）。違う番号だったときはその数字に置き換えます。

```text
>>> from datetime import datetime
>>> from app import db
>>> from app.models.task import Task
>>> task = db.session.get(Task, 1)
>>> task.is_doing
False
>>> task.start_at = datetime.utcnow()
>>> task.is_doing
True
>>> exit()
```

`start_at` へ今の時刻を入れた後は `True` が返りました。`db.session.commit()` を打たずに `exit()` しました。だからデータベースの中身は変わっていません。

#### 確認ポイント

- `task.is_doing` が最初は `False`、時刻を入れた後は `True` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `AttributeError: 'Task' object has no attribute 'is_doing'` | ファイルを保存する前に `flask shell` を開いた。または `is_doing` を `class Task` の外に書いた | 保存して `flask shell` を開き直す。`@property` の行の字下げを `def priority_badge_color` と同じ空白 4 つにする |
| `AttributeError: 'NoneType' object has no attribute 'is_doing'` | その番号のタスクが無い | 一覧でタイトルを押して詳細画面を開く。URL `/tasks/<番号>/` の数字で `db.session.get(Task, 番号)` を打ち直す |

### Step 5: ナビにプロジェクトとタスクを足す（10分）

画面の上の帯（ナビ）に「プロジェクト」と「タスク」のリンクを足します。これで URL を打たずにどの画面からでも一覧へ移れます。

`app/templates/base.html` の左側のリンクの並び `<ul class="navbar-nav me-auto">` の中に 4 行を入れます。今はこの並びが空です。

```html
{# filepath: app/templates/base.html #}
{# ◆ ファイル全体を置き換え #}
{# ... #}
          <ul class="navbar-nav me-auto">
            {% if current_user.is_authenticated %}
            <li class="nav-item"><a class="nav-link" href="{{ url_for('project.list_projects') }}">プロジェクト</a></li>
            <li class="nav-item"><a class="nav-link" href="{{ url_for('task.list_tasks') }}">タスク</a></li>
            {% endif %}
          </ul>
          <ul class="navbar-nav">
{# ... #}
```

ナビの行は `{% block %}` の外にあります。だから `ファイル全体を置き換え` の印を使います。最初と最後の `{# ... #}` は上と下の行を全部そのまま残すという意味です。

2 つのリンクは `{% if current_user.is_authenticated %}` の中です。ログインしていない人が押してもログイン画面に送られるだけです（`@login_required`）。だからリンク自体を出しません。右側の並びの「ログイン」「登録」とは出す条件が逆になります。

| ナビ | ログインしている | ログインしていない |
|------|----------------|------------------|
| 左側 | プロジェクト・タスク | なし |
| 右側 | 名前・ログアウト | ログイン・登録 |

#### 確認方法

`poetry run flask run --debug` で起動して `http://127.0.0.1:5000/` を開きます。ログインすると左上の「Redmine Clone」の右に「プロジェクト」と「タスク」が並びます。「タスク」を押すと一覧が開きます。ログアウトすると 2 つのリンクは消えます。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- ログイン中のナビに「プロジェクト」と「タスク」が出る
- ログアウトすると 2 つとも消える

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `werkzeug.routing.exceptions.BuildError: Could not build url for endpoint 'task.list_task'. Did you mean 'task.list_tasks' instead?` | `url_for` の名前の最後の `s` が抜けた | `task.list_tasks` に直す |
| どの画面も `jinja2.exceptions.TemplateSyntaxError` で始まる文になる | `{% endif %}` の行が抜けた | 足した 4 行の最後が `{% endif %}` かを見る |

### Step 6: flask run で画面を開いて確かめる（10分）

タスクを何件か足して絞り込みと一括完了を通して試します。

```text
poetry run flask run --debug
```

はなこ（`hanako@example.com`）でログインし、ナビの「タスク」から一覧を開きます。ナビの右端に自分の名前（画像では `hanako`）と「ログアウト」が出ていることを確かめてから、右上の「新しいタスク」で、次のタスクを足します。プロジェクトは自分のプロジェクト（画像では「社内報」）、期限は今日より後の日付にします。担当者は 3 件とも自分にします。選択欄には、Day 12 に `flask shell` で入れたもう 1 人のユーザー taro も並びます。並ぶのはユーザー全員で、プロジェクトのメンバーかどうかは見ていないからです。選択欄に taro が無ければ、ログアウトしてナビの「登録」から、ユーザー名 `taro`・メールアドレス `taro@example.com` で登録し、自分のユーザーでログインし直します。

| タイトル | ステータス | 優先度 | 担当者 | 説明 |
|---------|-----------|-------|-------|------|
| 印刷所に入稿する | 未対応 | 高 | 自分（ログイン中のユーザー） | 空のまま |
| 先月号の感想を集める | 完了 | 低 | 自分（ログイン中のユーザー） | 空のまま |
| 表紙の写真を選ぶ | 進行中 | 中 | 自分（ログイン中のユーザー） | 春の原稿と並べて選ぶ |

3 件目を足すとき、ためしに担当者を taro にして「保存」を押してみます。赤い枠で「担当者は、そのプロジェクトのメンバーから選んでください。」が出て、保存されません。Day 19 の `create` が、保存の前に担当者がメンバーかどうかを確かめたからです。taro をメンバーにする画面は Day 22 で作ります。担当者を自分に戻して保存します。

![タスク一覧。キーワードと 4 つの選択欄、絞り込むボタン、4 件のタスクの表が並ぶ](./screenshots/day21/task-list.png)

見出し「タスク一覧」の下に絞り込みの欄が並び、表には作った日時の新しい順に 4 件が並びます。1 行目は最後に作った「表紙の写真を選ぶ」で、いちばん下の行が Day 19 で作った `11月号の原稿を書く` です。Step 1 の `order_by(Task.created_at.desc())` の `desc()` が、新しい順に並べています。

#### キーワードで絞り込む

キーワードの欄に `原稿` と打って「絞り込む」を押します。

![キーワード「原稿」で絞り込んだ一覧。説明に原稿を含むタスクと、タイトルに原稿を含むタスクの 2 件が残る](./screenshots/day21/task-filter.png)

2 件が残りました。「表紙の写真を選ぶ」は説明に、`11月号の原稿を書く` はタイトルに「原稿」を含みます。`db.or_` でタイトルと説明のどちらかに合えば残す条件にしたからです。アドレス欄の URL は `/tasks/?keyword=原稿&project_id=&assignee_id=&status=&priority=` になりました。ターミナルにも同じ URL の GET が出ます。

```text
127.0.0.1 - - [31/Oct/2026 06:17:14] "GET /tasks/?keyword=原稿&project_id=&assignee_id=&status=&priority= HTTP/1.1" 200 -
```

何も選ばなかった欄も `project_id=` のように空の値で送られます。空の値は Step 1 の `if` で条件に入りません。日時はあなたの画面と違います。

続けてキーワードを消します。ステータスを「未対応」、優先度を「高」にして絞り込むと「印刷所に入稿する」と `11月号の原稿を書く` の 2 件になります。

#### まとめて完了にする

ナビの「タスク」で条件の無い一覧に戻ります。何にも印を付けずに「選んだタスクを完了にする」を押すと上に「タスクが選択されていません」が出ます。

次に「印刷所に入稿する」と「先月号の感想を集める」に印を付けて押します。

![一括完了の後の一覧。上に「1個のタスクを完了にしました！」が出ている。印刷所に入稿するが完了になっている](./screenshots/day21/bulk-complete.png)

2 件を選んだのにメッセージは `1個のタスクを完了にしました！` です。「先月号の感想を集める」はもとから完了でした。だから `done_count` に数えていません。もう一度「先月号の感想を集める」だけに印を付けて押すと `選択されたタスクは既に完了しています` が出ます。

#### マイタスクを開く

右上の「マイタスク」を押します。

![マイタスク。担当者の選択欄は無い。自分が担当のタスクが 4 件並ぶ](./screenshots/day21/my-tasks.png)

見出しが「マイタスク」になりました。今は 4 件とも自分が担当なので、一覧と同じ 4 件が並びます。Day 22 で「表紙の写真を選ぶ」の担当者を taro に変えると、マイタスクからはその 1 件が消えます。絞り込みの欄から担当者の選択欄も消えました。URL は `/tasks/my_tasks/` です。

最後にログアウトしてアドレス欄に `http://127.0.0.1:5000/tasks/` を打ちます。ログイン画面に移って URL は `/login?next=%2Ftasks%2F` になります。`next` はログインした後に戻る先です（Day 13）。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- `/tasks/` の見出しが「タスク一覧」になっていて表にタスクのタイトルのリンクが並ぶ
- `/tasks/my_tasks/` の見出しが「マイタスク」になる
- ログイン中のナビに「プロジェクト」と「タスク」がある
- 一括完了の後に「〇個のタスクを完了にしました！」が出る
- 一括完了で選んだタスクのステータスが完了になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `Bad Request` と `The CSRF token is missing.` の画面 | `list.html` の `<input type="hidden" name="csrf_token" …>` の行が抜けた | Step 2 の最初のコードの `csrf_token` の行を見直す |
| `405 Method Not Allowed` | `/tasks/bulk-complete` をアドレス欄に打って開いた | 一覧の「選んだタスクを完了にする」ボタンから送る |
| 「更新可能なタスクがありません」と出る | 印を付けたのが全部、自分が作っても担当してもいないタスクだった | 自分が作ったか担当のタスクに印を付ける |
| 絞り込んでも表が変わらない | `request.args.get` の名前と、入力欄の `name` が食い違っている | `keyword`・`project_id`・`assignee_id`・`status`・`priority` の綴りを両方で見比べる |
| 自分が担当のタスクがマイタスクに出ない | ログインしているユーザーが、そのタスクのプロジェクトのメンバーではない（taro でログインしているなど） | ナビの右端の名前を見る。`taro` なら「ログアウト」を押し、プロジェクトを作ったはなこでログインし直す。taro をメンバーに入れる画面は、明日の Day 22 で作る |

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
	modified:   app/models/task.py
	modified:   app/routes/task.py
	modified:   app/templates/base.html

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/templates/task/_table.html
	app/templates/task/list.html

no changes added to commit (use "git add" and/or "git commit -a")
```

書き足した 3 つのファイルが `modified`、新しく作った 2 つのファイルが `Untracked files` に並びます。

```mermaid
flowchart LR
    A["書き足した 3 つ<br>新しい 2 つ"] -->|git add .| B["次の記録に入れるもの"]
    B -->|git commit| C["今日の記録"]
```

```text
git add .
git commit -m "タスク一覧・絞り込み・一括完了"
```

```text
[main 29f6c9f] タスク一覧・絞り込み・一括完了
 5 files changed, 219 insertions(+)
 create mode 100644 app/templates/task/_table.html
 create mode 100644 app/templates/task/list.html
```

`[main` の後ろの 7 文字はあなたの画面では違う文字になります。`219 insertions(+)` は足した行の数です。GitHub（記録をインターネット上に置いておくサービス）にも送るときは `git push` を打ちます（Day 18 と同じ命令です）。

#### 確認ポイント

- `git commit` の出力に `5 files changed` が出る
- もう一度 `git status` を打つと `nothing to commit, working tree clean` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `no changes added to commit` で始まる文 | `git add .` を打たずに `git commit` を打った | `git add .` を打ってから `git commit` を打ち直す |

## 今日手に入れたもの

ナビの「タスク」から見てよいタスクを表で一覧できるようになりました。キーワード・プロジェクト・担当者・ステータス・優先度のうち選んだ条件だけが問い合わせに足されて表が絞られます。

チェックを付けたタスクはボタン 1 つでまとめて完了にできます。完了にできるのは自分が作ったか担当しているタスクだけです。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| クエリ文字列 | URL の `?` より後ろの `名前=値` の並び。`request.args` で読む |
| `ilike` | 部分一致の条件。英字の大文字と小文字を区別しない。`%` は「何文字でもよい」の印 |
| `db.or_` | 並べた条件のどれか 1 つに合えばよいという条件 |
| `in_` | 列の値がリストのどれかに入っているという条件 |
| `{% with %}` | `{% endwith %}` までの間だけ使える変数を作る Jinja の書き方 |
| `{% for %}` の `{% else %}` | 繰り返す物が 1 つも無いときにだけ出す部分 |
| `@property` | メソッドを `()` 無しで値のように読めるようにする印 |

## 理解チェック

今日書いたコードと画面に出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. キーワードに `原稿`、ステータスに「未対応」を選んで絞り込みました。表に残るのはどんなタスクですか。**

A. ステータスが未対応のタスクのうちタイトルか説明が「原稿」を含むものです。キーワードの中は `db.or_` で「どちらか」、`filter` を重ねた条件どうしは AND で「全部」になります。

**Q2. 絞り込みのフォームは GET、一括完了のフォームは POST です。なぜ分けたのですか。**

A. 絞り込みはデータを書き換えません。だから GET にして条件を URL に残しました。一括完了はタスクを書き換えるので POST にしました。`csrf_token` で勝手な送信も防いでいます。

**Q3. 開発者ツールでチェックボックスの値を他の人のタスクの番号に書き換えて送りました。そのタスクは完了になりますか。**

A. なりません。`bulk_complete` は見てよいプロジェクトのタスクのうち自分が作ったか担当しているものだけを取り出してから書き換えます。条件に合わないタスクは取り出されません。

## 次回予告

明日の Day 22 ではプロジェクトのメンバーを足したり外したりする画面を作ります。

プロジェクトの詳細画面にも今日作った表の部品を読み込みます。そのプロジェクトのタスクがそこに並びます。

---

## 次に読むもの

- 前の日: [Day 20](./day20_タスクの編集・削除・完了の切り替えとモデルでの入力チェック.md)
- 次の日: [Day 22](./day22_プロジェクトのメンバー画面とプロジェクト詳細の仕上げ.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 21: タスク一覧・絞り込み・一括完了 |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑
