# Day 20: タスクの編集・削除・完了の切り替えと、モデルでの入力チェック

Day 19 でタスクを作る画面と、1 件ずつ見る詳細画面ができました。ただ、作ったタスクは直せません。終わったタスクに「完了」の印を付けることも、要らなくなったタスクを消すこともできません。

今日は詳細画面の見出しの横に「編集」「完了にする」「削除」の 3 つのボタンを置き、それぞれの URL を作ります。最後に、タスクのモデルそのものに入力の決まりを書きます。画面のフォームを通らない書き込みも、同じ決まりで止めるためです。

## 今日のゴール

Day 20 を終えると、タスクの詳細画面からタイトルや状態を直せるようになります。ボタン 1 つで完了と進行中を切り替え、確認の小窓を通してタスクを消せるようにもなります。

![見出しの横に編集・再開する・削除のボタンが並び、状態のバッジが完了になった詳細画面](./screenshots/day20/task-done.png)

- [ ] `app/routes/task.py` に編集・削除・完了の切り替えの 3 つのビュー関数を書く
- [ ] 編集画面のテンプレート `edit.html` を書く
- [ ] 詳細画面に 3 つのボタンを足す
- [ ] 入力の決まりから外れた値を止める例外 `ValidationError` を作る
- [ ] Task のモデルに `@validates` でタイトル・説明・見積もり時間の決まりを書く
- [ ] ブラウザで直す・完了にする・消すを 1 回ずつ試し、今日の変更を commit する

## なぜこれをやるのか

タスクは作った後に何度も変わります。担当者が替わり、期限が延び、最後は完了になります。作るだけで直せないと、変わるたびに消して作り直すことになり、作成日時もコメントも失います。

タスクの状態を変える操作のうち、いちばん回数が多いのは「完了にする」です。編集画面を開いてステータスを選び直すと 3 回の操作が要ります。詳細画面のボタン 1 つで済むようにしておくと、毎日の手間が減ります。

入力の決まりは、フォームのクラス `TaskForm`（Day 16）にも書いてあります。フォームの決まりが守るのは、ブラウザの画面から送られた値だけです。`flask shell` から入れた値や、後の Day で書く別の画面の値はフォームを通りません。モデルに決まりを書けば、どこから入れた値もデータベースへ入る前に同じ検査を通ります。

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| モデルでの入力チェック（`@validates`） | バリデーツ | モデルの列に値を入れた瞬間に関数を呼び、決まりに外れた値を止める SQLAlchemy の印 | 図書館の返却ポスト。窓口（フォーム）を通らずに返された本も、ポストの口で大きさを確かめる |
| 独自の例外（`ValidationError`） | どくじのれいがい | 自分で作った例外のクラス。「入力の決まりに外れた」という種類のエラーに名前を付ける | 保健室の「早退届」。ただの「欠席」と分けて書けば、誰が見ても理由が分かる |

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | 編集・削除・完了の切り替えのビューを書く | 44分 |
| Step 2 | 編集画面を書く | 12分 |
| Step 3 | タスク詳細にボタンを足す | 16分 |
| Step 4 | ValidationError を作る | 12分 |
| Step 5 | @validates を足す | 17分 |
| Step 6 | flask run で画面を開いて確かめる | 10分 |
| Step 7 | git add と git commit でこの Day の終わりを残す | 3分 |

**合計時間**: 約 114 分です。

表の分は手を動かす時間です。Step 1 は `task.py` に 90 行近く足すので、説明を読む時間とエラーを直す時間に 20 分ほどを足してください。全部で約 134 分です。Step 3 の後で一度休むと、Step 4 からの入力チェックに切り替えやすくなります。

### Step 1: 編集・削除・完了の切り替えのビューを書く（44分）

`app/routes/task.py` に 3 つのビュー関数を足します。どれも Day 18 のプロジェクトの `edit` と `delete` に近い形です。違いは、権限の判定に Day 19 で書いた `_can_edit_task` と `_can_delete_task` を使うところです。

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant F as edit
    participant D as データベース
    B->>F: GET /tasks/1/edit/
    F->>F: _can_edit_task で権限を確かめる
    F->>D: タスクを読む
    F-->>B: 今の値が入ったフォームの画面
    B->>F: POST /tasks/1/edit/（直した値）
    F->>D: 属性を書き換えて commit
    F-->>B: 302 で詳細の画面へ送る
```

足す場所は次の 3 か所です。関数の並び順はファイルの中で前後しても動きます。それでも下の図と同じ順に置くと、後の Day の教材が「〜の下に足す」と書く場所が、あなたのファイルでもそのまま見つかります。

```text
app/routes/task.py
├── _can_access_task
├── edit                  ← 今日足す
├── delete                ← 今日足す
├── _can_edit_task
├── _can_delete_task
└── toggle_task_complete  ← 今日足す（ファイルの最後）
```

#### edit の骨組みを書く

```python
# filepath: app/routes/task.py
# ◆ _can_access_task の後に追加
@task_bp.route("/<int:task_id>/edit/", methods=["GET", "POST"])
@login_required
def edit(task_id):
    # タスクを取得
    task = db.get_or_404(Task, task_id)

    # アクセス権チェック
    if not _can_edit_task(task):
        abort(403)

    form = _task_form(_accessible_projects())

    return render_template(
        "task/edit.html",
        task=task,
        form=form,
        title="タスクの編集",
        button_text="更新",
    )
```

`_can_access_task` の関数の下に 2 行空けて書きます。形は Day 18 のプロジェクトの `edit` と同じです。URL の番号のタスクを `db.get_or_404` で読み、無ければ 404 の画面を返します。

権限は `_can_edit_task` で確かめます。直してよいのは管理者・作成者・担当者の 3 種類の人です。それ以外の人には `abort(403)` で 403 の画面を出します。編集の画面そのものを見せないので、Day 18 のプロジェクトの `edit` と同じ断り方です。

`_task_form(_accessible_projects())` は Day 19 の `create` と同じ呼び方です。プロジェクトの選択肢を自分が入っているものだけにしたフォームを作ります。

`title` と `button_text` は Step 2 の `edit.html` が見出しとボタンの文字に使います。

#### 送られた値で保存する

`edit` を置き換えて、保存の処理を足します。担当者の確かめが入ったのでブロックがほかより長めですが、`if form.validate_on_submit():` から最後の `return render_template(…)` までは 1 つのまとまりです。だから途中で切らずに載せています。

<!-- code-block-length-exception: complete-copy-unit -->
```python
# filepath: app/routes/task.py
# ◆ edit を置き換え
# ...
    form = _task_form(_accessible_projects())

    if form.validate_on_submit():
        # 担当者は、入れ先プロジェクトのメンバーか管理者だけ（create と同じ決まり）
        project = db.session.get(Project, form.project_id.data or 0)
        assignee = db.session.get(User, form.assignee_id.data or 0)
        if assignee and not (
            assignee.is_admin or (project and project.is_member(assignee))
        ):
            flash("担当者は、そのプロジェクトのメンバーから選んでください。", "error")
            return render_template(
                "task/edit.html",
                task=task,
                form=form,
                title="タスクの編集",
                button_text="更新",
            )
        try:
            # フォームからデータを取得して更新
            task.title = form.title.data
            task.description = form.description.data

            # データベースに保存
            db.session.commit()

            flash("タスクが更新されました。", "success")
            return redirect(url_for("task.detail", task_id=task_id))

        except Exception:
            db.session.rollback()
            flash("タスクの更新に失敗しました。", "error")

    return render_template(
# ...
```

先頭と最後の `# ...` は「ここは今の行のまま」の印で、打ちません。`form = …` の行と `return render_template(` の行の間に、`if` から最後（3 つ目）の `flash` までを差し込みます。

保存ボタンを押すと POST で届き、`validate_on_submit()` がフォームの決まりを確かめます。次に Day 19 の `create` と同じ担当者の確かめをします。入れ替え先のプロジェクトのメンバーでない人は、担当者にできません。通れば `try` に進み、タスクの属性を書き換えて `commit` します。Day 18 のプロジェクトの `edit` と同じく、`get_or_404` で読んだタスクはもうセッション（データベースに書く変更をためておく `db.session`）に入っています。だから `db.session.add` は要りません。

`commit` の途中で失敗すると `except` に進みます。`rollback` で書きかけの変更を取り消し、赤い枠で失敗を知らせます。そのまま関数の最後の `return` に進むので、入れた値の入ったフォームがもう一度出ます。この `except` は Step 5 の入力チェックとつながります。

#### 残りの項目を書き換える

```python
# filepath: app/routes/task.py
# ◆ edit を置き換え
# ...
            task.description = form.description.data
            project_id = form.project_id.data if form.project_id.data != 0 else None
            task.project_id = project_id
            assignee_id = form.assignee_id.data if form.assignee_id.data != 0 else None
            task.assignee_id = assignee_id
            task.status = form.status_id.data
            task.priority = form.priority.data
            task.due_date = form.due_date.data
            task.updated_at = datetime.utcnow()

            # データベースに保存
# ...
```

`task.description = …` の行と、空行の下の `# データベースに保存` の行の間に 8 行を差し込みます。

選択肢の「プロジェクトを選択」「担当者を選択」は値が `0` でした（Day 19 の `_task_form`）。`A if 条件 else B` で、`0` のときは `None`（値なし）に置き換えます。担当者が `None` なら詳細画面に「未割当」と出ます。

`task.status` にはフォームの `"in_progress"` のような文字をそのまま入れます。`TaskStatus` は `str` を継いだ Enum（Day 15）なので、文字の `"in_progress"` と `TaskStatus.IN_PROGRESS` は同じものとして扱われます。

最後の行で、更新日時を書き換えた時刻にします。`datetime.utcnow()` は世界標準時（UTC）の今の時刻です。日本の時刻（日本時間）は UTC より 9 時間進んでいます。

手元の時計の時刻を返す `datetime.now()` を使わないのは、作成日時とそろえるためです。Day 19 で見たとおり、Task のモデルは作成日時を `datetime.utcnow` で入れます。日本のパソコンで `now()` を使うと、2 つの日時が次のように食い違います。

| 操作 | 日本時間 | `utcnow()` で入る値 | `now()` で入る値 |
|------|---------|--------------------|-----------------|
| 作る（モデルが入れる） | 11 月 1 日 14:00 | 11 月 1 日 05:00 | なし |
| 10 分後に直す | 11 月 1 日 14:10 | 11 月 1 日 05:10 | 11 月 1 日 14:10 |

`now()` だと、10 分後に直しただけなのに更新日時が作成日時の 9 時間 10 分後になります。どちらも UTC で入れておけば、作成から 10 分後に直したことが日時の差でそのまま分かります。

#### 開いたときに今の値を入れる

```python
# filepath: app/routes/task.py
# ◆ edit を置き換え
# ...
            flash("タスクの更新に失敗しました。", "error")

    elif request.method == "GET":
        # GETリクエストの場合、現在の値をフォームに設定
        form.title.data = task.title
        form.description.data = task.description
        form.project_id.data = task.project_id or 0
        form.assignee_id.data = task.assignee_id or 0
        form.status_id.data = task.status
        form.priority.data = task.priority
        form.due_date.data = task.due_date

    return render_template(
# ...
```

`flash("タスクの更新に失敗しました。", "error")` の行と `return render_template(` の行の間に、`elif` からの 9 行を差し込みます。`elif` の行頭は `if form.validate_on_submit():` とそろえて空白 4 個です。

編集画面をリンクから開いたときは GET です。GET では `validate_on_submit()` が `False` を返すので、この `elif` に進みます。フォームの各欄にタスクの今の値を入れてから画面を出します。

最後の行で、期限の欄にも今の期限が入ります。Day 19 で入れた期限の日がもう過ぎていると、何も直さずに「更新」を押しても、期限の欄の下に「期限は今日以降の日付に設定してください」が出て保存されません。Day 16 で書いたフォームの `validate_due_date` が、送られた期限を今日の日付と比べて、今日より前なら断るからです。そのときは期限を今日か、今日より後の日付に直してから送ります。

Day 18 のプロジェクトでは `ProjectForm(obj=project)` で同じことをしました。タスクでそれを使わないのは、フォームの欄の名前とモデルの列の名前が違うからです。フォームの `status_id` に対してモデルは `status` です。`obj=` は同じ名前の属性しか拾わないので、1 欄ずつ入れています。

`elif` の条件を `else` にしないのは、POST で決まりから外れたときにここを通さないためです。POST の失敗で今の値を入れ直すと、利用者が打った値が消えてしまいます。

#### delete の権限の確かめまでを書く

```python
# filepath: app/routes/task.py
# ◆ edit の後に追加
@task_bp.route("/<int:task_id>/delete/", methods=["POST"])
@login_required
def delete(task_id):
    # タスクを取得
    task = db.get_or_404(Task, task_id)

    # 削除権限チェック（作成者か管理者のみ）
    if not _can_delete_task(task):
        flash("このタスクを削除する権限がありません。", "error")
        return redirect(url_for("task.detail", task_id=task_id))
```

`edit` の関数の下に 2 行空けて書きます。`methods=["POST"]` だけにしたのは Day 18 のプロジェクトの `delete` と同じ理由です。GET でも消せると、送られてきたリンクを開いただけでタスクが消えます。

消してよいのは管理者と作成者だけです（`_can_delete_task`）。担当者は直せても消せません。削除はボタンで頼む処理なので、断るときは `edit` と違って `flash` で知らせ、詳細の画面へ戻します。

#### 消して、プロジェクトの画面へ送る

```python
# filepath: app/routes/task.py
# ◆ delete を置き換え
# ...
        return redirect(url_for("task.detail", task_id=task_id))

    project_id = task.project_id
    try:
        # タスクを削除
        db.session.delete(task)
        db.session.commit()

        flash("タスクが削除されました。", "success")
        return redirect(url_for("project.detail", project_id=project_id))

    except Exception:
        db.session.rollback()
        flash("タスクの削除に失敗しました。", "error")
        return redirect(url_for("task.detail", task_id=task_id))
```

`delete` の最後の行（`if` の中の `return redirect(…)`）の下に、1 行空けて `project_id = …` から最後までを足します。

消した後はタスクが入っていたプロジェクトの詳細画面へ送ります。消したタスクの詳細の URL は、もう 404 になるからです。

`project_id = task.project_id` は、送り先に使う番号を `try` の前で写しておく行です。`commit` の後の `task` は、データベースにもう行が無いタスクを指しています。消した後の `task` を読まずに済むよう、消す前に番号を `project_id` に写しておきます。

#### 完了の切り替えの骨組みを書く

```python
# filepath: app/routes/task.py
# ◆ _can_delete_task の後に追加
@task_bp.route("/<int:task_id>/toggle-complete", methods=["POST"])
@login_required
def toggle_task_complete(task_id):
    try:
        task = db.get_or_404(Task, task_id)

        # アクセス権チェック
        if not _can_edit_task(task):
            flash("このタスクを編集する権限がありません", "error")
            return redirect(url_for("task.detail", task_id=task_id))

        task.updated_at = datetime.utcnow()
        db.session.commit()

        return redirect(url_for("task.detail", task_id=task_id))

    except Exception as e:
        db.session.rollback()
        flash("タスクの状態を変更できませんでした。", "error")
        current_app.logger.error(f"完了の切り替えに失敗しました: {e}")
        return redirect(url_for("task.detail", task_id=task_id))
```

ファイルの最後の関数 `_can_delete_task` の下に 2 行空けて書きます。

完了の切り替えは状態を変える操作なので、`edit` と同じ `_can_edit_task` で権限を確かめます。こちらは画面を持たず、どの道を通っても最後は詳細の画面へ送り返します。

`except Exception as e` の `as e` は、起きたエラーを `e` という名前で受け取る書き方です。受け取ったエラーは、画面と記録（ログ）に分けて出します。

| 行 | 誰に見せるか | 中身 |
|----|-------------|------|
| `flash("タスクの状態を変更できませんでした。", "error")` | 画面の前の利用者 | いつも同じ文 |
| `current_app.logger.error(f"…: {e}")` | アプリを動かしている人（`flask run` のターミナル） | `e` に入ったエラーの文 |

エラーの文には、データベースの表の名前や SQL の文が入ることがあります。利用者が読んでも直せない内容です。他の人に知られたくないアプリの中身でもあります。そこで画面には決まった文だけを出し、エラーの文はターミナルに残します。`current_app` は、今動いているアプリを指す名前です（Day 19 で import だけしておいたもの）。`logger.error(…)` はターミナルに `ERROR` の印つきで 1 行を書きます。

この関数でも更新日時は `datetime.utcnow()` で入れます。`edit` と同じく、作成日時と同じ UTC にそろえるためです。

#### 状態を切り替える

```python
# filepath: app/routes/task.py
# ◆ toggle_task_complete を置き換え
# ...
            return redirect(url_for("task.detail", task_id=task_id))

        # フォームからのステータスを取得
        new_status = request.form.get("status", "done")

        if new_status == "done":
            task.status = TaskStatus.DONE
            flash("タスクを完了にしました", "success")
        else:
            task.status = TaskStatus.IN_PROGRESS
            flash("タスクを進行中に変更しました", "success")

        task.updated_at = datetime.utcnow()
# ...
```

権限の `if` の中の `return redirect(…)`（字下げが空白 12 個の行）と、`task.updated_at = …` の行の間に差し込みます。

`request.form.get("status", "done")` は、送られてきたフォームの `status` という欄の値を読みます。欄が無ければ 2 つ目の `"done"` を使います。Step 3 のボタンのフォームが、完了にするときは `done`、再開するときは `in_progress` を送ります。

1 つの URL で「完了にする」と「再開する」の両方を受け持つので、関数の名前が toggle（切り替え）です。

#### 確認方法

`redmine-clone` の中で次を打ちます。

```text
poetry run flask routes
```

```text
Endpoint                   Methods    Rule
-------------------------  ---------  ------------------------------------
task.create                GET, POST  /tasks/create/
task.delete                POST       /tasks/<int:task_id>/delete/
task.detail                GET        /tasks/<int:task_id>/
task.edit                  GET, POST  /tasks/<int:task_id>/edit/
task.toggle_task_complete  POST       /tasks/<int:task_id>/toggle-complete
```

`task.` で始まる行だけを抜き出しました。実際には `main.index` や `project.` の行も上下に並びます。`task.toggle_task_complete` の名前が長くなったので、列の幅も広がっています。

#### 確認ポイント

- `task.edit`・`task.delete`・`task.toggle_task_complete` の 3 行が増えている
- `task.delete` と `task.toggle_task_complete` の `Methods` が `POST` だけになっている

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `SyntaxError: invalid syntax` で、指している行が `elif` | `elif` の字下げが `if form.validate_on_submit():` とそろっていない | `elif` の行頭の空白を 4 個にする |
| `SyntaxError: expected 'except' or 'finally' block` | `try:` の下に `except` が無いか、字下げがずれた | `try:` と `except` の行頭をそろえる |
| `AssertionError: View function mapping is overwriting an existing endpoint function: task.edit` | `edit` を 2 回書いた | ファイルの中で `def edit` を探し、1 つだけ残す |
| `NameError: name '_can_edit_task' is not defined`（ボタンを押したときに出る） | Day 19 の `_can_edit_task` の綴りと違う | `_can_edit_task` と打ち直す |

### Step 2: 編集画面を書く（12分）

編集画面のテンプレートを作ります。入力欄は Day 19 で作った部品 `_form.html` をそのまま使うので、このファイルは 11 行です。

```text
app/templates/task/
├── _form.html
├── detail.html
├── edit.html    ← 今作る
└── new.html
```

`app/templates/task` を右クリックして `New File...` で `edit.html` を作ります。

```html
{# filepath: app/templates/task/edit.html #}
{% extends "base.html" %} {% block title %}{{ title }}{% endblock %}
{% block content %}
<div class="page">
  <h1 class="page-title mb-4">{{ title }}</h1>
  <form method="POST" action="{{ url_for('task.edit', task_id=task.id) }}" class="form-card">
    {% include "task/_form.html" %}
    <button type="submit" class="btn btn-primary">{{ button_text }}</button>
    <a href="{{ url_for('task.detail', task_id=task.id) }}" class="btn btn-secondary">キャンセル</a>
  </form>
</div>
{% endblock %}
```

Day 19 の作成画面 `new.html` との違いは 3 か所です。

| 場所 | `new.html` | `edit.html` |
|------|-----------|-------------|
| 見出しとタブの文字 | 「新しいタスク」と書いてある | `{{ title }}`（Step 1 の `title="タスクの編集"`） |
| 送り先 | `url_for('task.create')` | `url_for('task.edit', task_id=task.id)` |
| ボタン | 「保存」だけ | `{{ button_text }}`（「更新」）と「キャンセル」 |

送り先の URL には直しているタスクの番号が要ります。`url_for` に `task_id=task.id` を渡すと `/tasks/1/edit/` の形の URL ができます。だから `edit` は `render_template` に `task=task` を渡しています。

「キャンセル」はフォームを送らないただのリンク（`<a>`）です。押すと何も保存せずに詳細画面へ戻ります。

#### 確認方法

詳細画面にはまだ「編集」のボタンがありません。URL を直接打って開きます。

```text
poetry run flask run --debug
```

Day 19 でタスクを作ったはなこ（`hanako@example.com`）でログインして `http://127.0.0.1:5000/tasks/1/edit/` を開きます。`1` は Day 19 で作ったタスクの番号です。違う番号で作ったときは、その番号に読み替えてください。

![見出しがタスクの編集で、タイトルと説明に今の値が入った編集画面](./screenshots/day20/task-edit.png)

見出しが「タスクの編集」になり、タイトルと説明の欄に Day 19 で入れた値が入っていれば正しく動いています。Step 1 の `elif request.method == "GET":` の下の、`form.` で始まる 7 行が値を入れました。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- ブラウザのタブの文字と見出しが「タスクの編集」になっている
- 一番下に「更新」と「キャンセル」の 2 つのボタンが並ぶ

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateNotFound: task/edit.html` | `edit.html` を `task` フォルダの外に作った | `app/templates/task/edit.html` に移す |
| `jinja2.exceptions.UndefinedError: 'task' is undefined` | Step 1 の `render_template` に `task=task` が無い | Step 1 の最初のコードと見比べて足す |
| 欄が全部空で開く | Step 1 の `elif request.method == "GET":` の 9 行を足していない | Step 1 の「開いたときに今の値を入れる」のコードを足す |

### Step 3: タスク詳細にボタンを足す（16分）

Day 19 で空けておいた詳細画面の `<div class="page-actions">` の中に、3 つのボタンを置きます。どのボタンも、押してよい人にだけ出します。

```mermaid
flowchart TD
    A["詳細画面を出す"] --> B{"can_edit"}
    B -->|True| C["編集・完了にする（再開する）を出す"]
    B -->|False| D["出さない"]
    A --> E{"can_delete"}
    E -->|True| F["削除を出す"]
    E -->|False| G["出さない"]
```

`can_edit` と `can_delete` は、Day 19 の `detail` がテンプレートに渡している値です。中身は `_can_edit_task(task)` と `_can_delete_task(task)` の結果です。

#### 編集と完了の切り替えのボタン

```html
{# filepath: app/templates/task/detail.html #}
{# ◆ block content を置き換え #}
{# ... #}
    <div class="page-actions">
      {% if can_edit %}
      <a href="{{ url_for('task.edit', task_id=task.id) }}" class="btn btn-outline-secondary btn-sm">編集</a>
      <form action="{{ url_for('task.toggle_task_complete', task_id=task.id) }}" method="post">
        <input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />
        {% if task.status.value == "done" %}
        <input type="hidden" name="status" value="in_progress" />
        <button type="submit" class="btn btn-outline-warning btn-sm">再開する</button>
        {% else %}
        <input type="hidden" name="status" value="done" />
        <button type="submit" class="btn btn-outline-success btn-sm">完了にする</button>
        {% endif %}
      </form>
      {% endif %}
    </div>
{# ... #}
```

`{# ... #}` は Jinja の書き方の「今の行のまま」の印で、打ちません。`<div class="page-actions">` の行と、その下の `</div>` の行の間に 13 行を差し込みます。

「編集」は画面を開くだけなのでリンク（`<a>`）です。「完了にする」はデータベースを変えるので、Step 1 で POST だけにした URL へフォームで送ります。

`<input type="hidden">` は画面に出ない入力欄です。ボタンを押すと、見えない欄の値もフォームと一緒に送られます。1 つ目の `csrf_token` は Day 18 の削除のボタンと同じ合言葉です。無いと Flask が `400 Bad Request` で断ります。

2 つ目の `status` の欄が、Step 1 の `request.form.get("status", "done")` が読む値です。今の状態が完了なら「再開する」のボタンと `in_progress` を、それ以外なら「完了にする」のボタンと `done` を出します。`task.status` は Enum なので、`.value` で `"done"` のような文字を取り出して比べます。

#### 削除のボタン

```html
{# filepath: app/templates/task/detail.html #}
{# ◆ block content を置き換え #}
{# ... #}
      {% endif %}
      {% if can_delete %}
      <form action="{{ url_for('task.delete', task_id=task.id) }}" method="post"
        onsubmit="return confirm('このタスクを削除してもよろしいですか？')">
        <input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />
        <button type="submit" class="btn btn-outline-danger btn-sm">削除</button>
      </form>
      {% endif %}
    </div>
{# ... #}
```

さっき書いた外側の `{% endif %}`（行頭の空白 6 個）と `</div>` の行の間に 7 行を差し込みます。字下げが空白 8 個の `{% endif %}` は内側の `if` の閉じなので、その下ではありません。

`onsubmit="return confirm(…)"` は Day 18 のプロジェクトの削除と同じ書き方です。ブラウザが確認の小窓を出し、「キャンセル」を押すとフォームを送りません。

#### 確認方法

```text
poetry run flask run --debug
```

ログインして `http://127.0.0.1:5000/tasks/1/` を開きます。

![見出しの右で編集・完了にする・削除の 3 つのボタンが並んだ詳細画面](./screenshots/day20/task-buttons.png)

見出しの右に「編集」「完了にする」「削除」の 3 つが並べば正しく動いています。ボタンはまだ押さずに Ctrl+C で止めます。押して試すのは Step 6 です。

#### 確認ポイント

- 自分で作ったタスクの詳細画面に、3 つのボタンが並ぶ
- 「完了にする」のボタンが緑の枠、「削除」が赤の枠で出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `werkzeug.routing.exceptions.BuildError: Could not build url for endpoint 'task.toggle_complete'` で始まる文 | `url_for` の名前が関数の名前と違う | 末尾の `Did you mean` の後の名前を見て、`task.toggle_task_complete` に直す |
| `jinja2.exceptions.TemplateSyntaxError: Encountered unknown tag 'endblock'.` で始まる文 | `{% if %}` と `{% endif %}` の数が合わない | `if` が 3 つ、`endif` が 3 つあるかを数える |
| ボタンが 1 つも出ない | 別のユーザーで作ったタスクを開いている | ナビの右上の名前を見て、タスクを作ったユーザーでログインし直す |

### Step 4: ValidationError を作る（12分）

ここから入力チェックに移ります。まず「入力の決まりに外れた」ことを表す例外のクラスを作ります。

例外（`raise` で投げ、`try` と `except` で受け取るエラー）は、Python がはじめからいくつも用意しています。`ValueError` や `TypeError` です。それでも自分で作るのは、名前で中身が分かるようにするためです。`except ValidationError:` と書けば、入力の決まりから外れたときだけを拾えます。打ち間違いで起きた `TypeError` は拾わず、別のエラーとして画面に出ます。

Day 11 のフォームクラスにも同じ名前の `ValidationError` が出ました。あれは WTForms（フォームの部品）の中にある別のクラスで、欄の検査でだけ使います。今日作るのはこのアプリ独自のクラスです。読み込み元（`wtforms.validators` と `app.core.exceptions`）が違うので、2 つは別々に動きます。

```text
app/core/
├── error_handler.py
└── exceptions.py    ← 今作る
```

`app/core` は Day 7 でエラーページの関数を置いたフォルダです。右クリックして `New File...` で `exceptions.py` を作ります。

```python
# filepath: app/core/exceptions.py
from typing import Any, Dict, Optional


class BaseAppException(Exception):

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class ValidationError(BaseAppException):

    def __init__(self, message: str, errors: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.errors = errors or {}
```

2 つのクラスを親子で作っています。`class BaseAppException(Exception):` の括弧の中は継ぐ元のクラスです（クラスの継承）。`Exception` を継ぐと、`raise` で投げられる例外になります。

```mermaid
flowchart TD
    A["Exception（Python が用意した例外の親）"] --> B["BaseAppException<br>このアプリの例外の親"]
    B --> C["ValidationError<br>入力の決まりに外れた"]
```

`__init__` の `super().__init__(message)` は、継ぐ元の `__init__` を呼ぶ書き方です。`Exception` に文を渡しておくと、エラーの最後の行にその文が出ます。`self.message = message` は、同じ文を `e.message` でも読めるように残す行です。

`ValidationError` は `BaseAppException` を継ぎます。後の Day でこのアプリの例外を増やしても、`except BaseAppException:` と書けば全部をまとめて拾えます。

`errors` は欄ごとのエラーを入れておく辞書（`{}` の形の、名前と値の組の並び）です。今日は使いません。`errors or {}` で、渡されなければ空の辞書にします。

1 行目の `Optional` や `Dict` は型ヒント（値の種類を書いておく注記）の部品です。`Optional[Dict[str, Any]]` は「文字を名前にした辞書か、`None`」という意味です。型ヒントは動きを変えず、エディタと検査の道具が読みます。

#### 確認方法

`flask shell` を開いて、作った例外を試します。

```text
poetry run flask shell
```

```text
>>> from app.core.exceptions import ValidationError
>>> e = ValidationError("タイトルは必須です")
>>> e.message
'タイトルは必須です'
>>> e.errors
{}
>>> isinstance(e, Exception)
True
>>> raise e
Traceback (most recent call last):
  File "<console>", line 1, in <module>
app.core.exceptions.ValidationError: タイトルは必須です
>>> exit()
```

`isinstance(e, Exception)` は「`e` が `Exception` の仲間か」を返す関数です。`True` なので、`raise` で投げられます。最後の行の `app.core.exceptions.ValidationError` は「`app/core/exceptions.py` の `ValidationError`」という意味です。

#### 確認ポイント

- `e.message` が `'タイトルは必須です'` を返す
- `raise e` の最後の行が `app.core.exceptions.ValidationError: タイトルは必須です` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ModuleNotFoundError: No module named 'app.core.exceptions'` | ファイルを `app/core` の外に作ったか、名前が `exception.py` になっている | `app/core/exceptions.py` の場所と名前を見直す |
| `TypeError: ValidationError.__init__() missing 1 required positional argument: 'message'` | `ValidationError()` を文を渡さずに呼んだ | `ValidationError("…")` のように文を渡す |
| `AttributeError: 'ValidationError' object has no attribute 'message'` | `self.message = message` の行が無い | `BaseAppException` の `__init__` に足す |

### Step 5: @validates を足す（17分）

Task のモデルに入力の決まりを書きます。タイトル・説明・見積もり時間に値を入れた瞬間に検査が走り、外れていれば Step 4 の `ValidationError` を投げます。

```mermaid
sequenceDiagram
    participant C as task.title = 値
    participant V as validate_title
    participant T as Task のタイトル
    C->>V: 入れようとした値を渡す
    alt 決まりに合う
        V-->>T: 値を返し、そのまま入る
    else 外れる
        V-->>C: ValidationError を投げる（値は入らない）
    end
```

#### 例外を読み込む

```python
# filepath: app/models/task.py
# ◆ import に追加
from app import Base, db
from app.core.exceptions import ValidationError
```

1 行目は今ある行で、足す場所の目印です。その下に 1 行足します。`validates` は同じファイルの `from sqlalchemy.orm import …` の行に、もう入っています。

#### タイトルの決まり

```python
# filepath: app/models/task.py
# ◆ Task.__repr__ の後に追加
    @validates("title")
    def validate_title(self, key: str, value: str) -> str:
        if len(value.strip()) == 0:
            raise ValidationError("タイトルは必須です")
        if len(value) > 100:
            raise ValidationError("タイトルは100文字以内で入力してください")
        return value
```

`class Task` の中の `__repr__` の下に、1 行空けて足します。クラスの中なので、行頭は空白 4 個からです。

`@validates("title")` は SQLAlchemy の印で、「`title` の列に値を入れるたびに、この関数を呼ぶ」という意味です。`task.title = "…"` と書いた時点で関数が呼ばれます。`commit` を待ちません。

関数は 3 つの値を受け取ります。`self` はタスクそのもの、`key` は列の名前（ここでは `"title"`）、`value` は入れようとした値です。関数が `return` した値が、実際に列に入ります。途中で `raise` すると値は入らず、例外がそのまま呼んだ側へ伝わります。

検査は 2 つです。`value.strip()` で前後の空白を取って長さが 0 なら、空白だけのタイトルとして止めます。100 文字を超えたら止めます。100 は列の型 `db.String(100)` に合わせた数です。

#### 説明と見積もり時間の決まり

```python
# filepath: app/models/task.py
# ◆ Task.validate_title の後に追加
    @validates("description")
    def validate_description(self, key: str, value: Optional[str]) -> Optional[str]:
        if value and len(value) > 1000:
            raise ValidationError("説明は1000文字以内で入力してください")
        return value

    @validates("estimated_hours")
    def validate_estimated_hours(
        self, key: str, value: Optional[float]
    ) -> Optional[float]:
        if value is not None and value < 0:
            raise ValidationError("見積もり時間は0以上の値を入力してください")
        if value is not None and value > 1000:
            raise ValidationError("見積もり時間は1000時間以内で入力してください")
        return value
```

`validate_title` の下に 1 行空けて足します。

説明は空でもよい列です。`if value and …` の `value and` で、`None` や空の文字のときは長さを数えずに通します。`None` に `len()` を使うとエラーになるからです。

見積もり時間は 0 から 1000 までの数に限ります。`value is not None` を先に書いているのは、0 を通すためです。`if value and …` と書くと、0 は「値なし」と同じに扱われて検査を素通りします。今は見積もり時間を入れる画面がありません。決まりを先にモデルへ書いておくと、画面を足した日からこの検査が働きます。

フォームの `TaskForm` にもタイトルの決まり（必須・100 文字まで）があります。同じ決まりを 2 か所に書く理由は、守る範囲が違うからです。

| 検査する場所 | 止められる書き込み | 外れたとき |
|-------------|------------------|-----------|
| フォーム（`TaskForm`） | ブラウザの画面から送られた値 | 欄の下に赤い字で出る |
| モデル（`@validates`） | `flask shell` や別の画面の値も含め、`Task` に入る値すべて | `ValidationError` を投げる |

Step 1 で、`edit` の `except` は Step 5 の入力チェックとつながると書きました。その道筋がここです。`TaskForm` の説明の欄には長さの決まりがありません。編集画面で説明に 1001 文字を入れて「更新」を押すと、フォームの検査は通ります。

```mermaid
flowchart TD
    A["edit の try の中<br>task.description = form.description.data"] --> B["validate_description が<br>ValidationError を投げる"]
    B --> C["except Exception で受ける"]
    C --> D["rollback で書きかけの<br>タイトルなども元に戻す"]
    D --> E["赤い枠で「タスクの更新に失敗しました。」<br>入れた値のままの編集画面"]
```

`ValidationError` は `Exception` を継いだクラスなので、`except Exception:` が受けます。`commit` まで進まないので、データベースのタスクは送る前のままです。

#### 確認方法

`flask shell` で Day 19 のタスクを読み、決まりに外れた値を入れてみます。

```text
poetry run flask shell
```

```text
>>> from app import db
>>> from app.models.task import Task
>>> task = db.session.get(Task, 1)
>>> task.title
'11月号の原稿を書く'
>>> task.title = "   "
Traceback (most recent call last):
  File "<console>", line 1, in <module>
```

`Traceback` の下には SQLAlchemy の中の行が 20 行ほど続きます。読むのは最後の 2 行です。

```text
    raise ValidationError("タイトルは必須です")
app.core.exceptions.ValidationError: タイトルは必須です
```

最後の行が今日の例外の名前と文です。その上の行が、例外を投げた `validate_title` の中の行です。続けて説明に 1001 文字を入れ、最後にタイトルを読み直します。

```text
>>> task.description = "あ" * 1001
```

```text
app.core.exceptions.ValidationError: 説明は1000文字以内で入力してください
```

```text
>>> task.title
'11月号の原稿を書く'
>>> exit()
```

`"あ" * 1001` は「あ」を 1001 個つなげた文字です。どちらの例外の後でも、タイトルはもとの値のままです。`raise` で止まった値は列に入らないからです。

#### 確認ポイント

- `task.title = "   "` の最後の行が `ValidationError: タイトルは必須です` になる
- 例外の後に `task.title` を読むと、もとのタイトルのまま

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `NameError: name 'ValidationError' is not defined` | 最初のコードの import の行が無い | `from app.core.exceptions import ValidationError` を足す |
| `NameError: name 'validates' is not defined` | `from sqlalchemy.orm import …` の行から `validates` が消えている | 行の最後に `validates` があるかを見る |
| 空白だけのタイトルを入れてもエラーにならない | `@validates("title")` の行が無いか、綴りが `"titel"` などになっている | `def validate_title` の真上の行を見直す |
| `AttributeError: 'NoneType' object has no attribute 'title'` | 番号 1 のタスクが無い | `db.session.get(Task, 1)` の `1` を Day 19 で作ったタスクの番号にする |

### Step 6: flask run で画面を開いて確かめる（10分）

直す・完了にする・消すを、ブラウザから 1 回ずつ通して試します。

```text
poetry run flask run --debug
```

はなこでログインして `http://127.0.0.1:5000/tasks/1/` を開きます。

#### 直す

1. 「編集」を押す。期限の欄の日付が今日より前なら、今日より後の日付に直しておく（Step 1 の説明のとおり、過ぎた期限のままでは保存できない）
2. タイトルを消して空白だけにし、「更新」を押す
3. タイトルを `11月号の原稿を書く（初稿）` に、ステータスを「進行中」にして「更新」を押す

2 ではタイトルの欄の下に赤い字で「タイトルは必須です。」が出ます。空白だけの値はブラウザの `required` の印を通ります。そのため値は送られ、フォームの `DataRequired` が止めました。文の最後に「。」があるのが、フォームの決まりの文です。

3 では詳細の画面に移り、上に緑の枠で「タスクが更新されました。」が出ます。見出しの横のバッジが「進行中」になります。

![上に更新のお知らせ、見出しが新しいタイトル、バッジが進行中になった詳細画面](./screenshots/day20/task-updated.png)

ターミナルには次の行が増えます。

```text
127.0.0.1 - - [31/Oct/2026 06:14:46] "GET /tasks/1/edit/ HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:14:46] "POST /tasks/1/edit/ HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:14:46] "POST /tasks/1/edit/ HTTP/1.1" 302 -
127.0.0.1 - - [31/Oct/2026 06:14:46] "GET /tasks/1/ HTTP/1.1" 200 -
```

1 回目の POST は `200` です。決まりに外れたので、同じ編集画面を返しました。2 回目の POST は `302` で、保存できたので詳細の画面へ送っています。日時はあなたの画面と違います。

#### 完了にする

「完了にする」を押します。上に「タスクを完了にしました」が出て、バッジが緑の「完了」に変わります。ボタンは黄色の枠の「再開する」に入れ替わります。画面は「今日のゴール」の画像と同じ形です。

「再開する」を押すと「タスクを進行中に変更しました」が出て、バッジが「進行中」に戻ります。

詳細の表の更新日時は、直したときも完了を切り替えたときも世界標準時（UTC）で出ます。日本で試しているなら、時計より 9 時間前の時刻です。Step 1 で `edit` と `toggle_task_complete` の両方を `datetime.utcnow()` にしたので、作成日時（Day 19）と同じ基準で並びます。作成日時より更新日時が後になっていれば正しい形です。

#### 元に戻す

このタスクは、明日の Day 21 の一覧と Day 23 のコメントでも使います。そこでは Day 19 で作ったときのタイトルと「未対応」のまま出てくるので、ここで戻しておきます。

「編集」を押し、タイトルを `11月号の原稿を書く` に、ステータスを「未対応」にして「更新」を押します。「タスクが更新されました。」が出て、見出しが元のタイトルに、バッジが灰色の「未対応」に戻ります。

#### 消す

消すのは、試すために新しく作る別のタスクです。Day 19 のタスクは明日からも使うので消しません。

1. アドレスバーに `http://127.0.0.1:5000/tasks/create/` を打って開く。タイトルに `消してみるタスク` と入れ、プロジェクトに自分のプロジェクトを選んで「保存」を押す
2. 詳細の画面に移ったら、アドレスバーの番号を見る。Day 19 のタスクが `1` なので、`/tasks/2/` になる
3. 「削除」を押し、「このタスクを削除してもよろしいですか？」の小窓で「キャンセル」を押す
4. もう一度「削除」を押し、今度は「OK」を押す

3 では何も起きず、ターミナルにも行が増えません。4 ではプロジェクトの詳細画面に移り、上に「タスクが削除されました。」が出ます。総タスクは 1 件です。残っている 1 件が、元に戻した Day 19 のタスクです。

![上に削除のお知らせが出たプロジェクトの詳細画面。総タスクが 1 件になっている](./screenshots/day20/task-deleted.png)

最後に、アドレスバーに `http://127.0.0.1:5000/tasks/2/` を打って開きます。消したタスクなので「404 ページが見つかりません」の画面が出ます。`/tasks/1/` は今までどおり開けます。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- `/tasks/1/` の見出しの横に「編集」「完了にする」「削除」のボタンが出る
- `/tasks/1/edit/` にタイトルの入力欄があり、今のタイトルが入っている
- 「完了にする」を押すとバッジが「完了」に、ボタンが「再開する」に変わる
- 元に戻した後の `/tasks/1/` の見出しが `11月号の原稿を書く` で、バッジが「未対応」になる
- `消してみるタスク` を削除の小窓の「OK」で消すと、プロジェクトの詳細画面に「タスクが削除されました。」が出て、総タスクが 1 件になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `400 Bad Request` と `The CSRF token is missing.` の画面（完了にする・削除を押したとき） | ボタンのフォームに `csrf_token` の見えない欄が無い | Step 3 のコードの `<input type="hidden" name="csrf_token" …>` の行を足す |
| `405 Method Not Allowed` の画面 | ボタンの `<form>` に `method="post"` が無い | Step 3 のコードと見比べて足す |
| 「タスクの更新に失敗しました。」が赤い枠で出る | `commit` か、Step 5 の入力チェックで止まった | 説明を 1000 文字以内にして、もう一度「更新」を押す |
| 「更新」を押すと、期限の欄の下に「期限は今日以降の日付に設定してください」が出る | Day 19 で入れた期限の日が過ぎた。フォームの `validate_due_date` は今日より前の期限を断る | 期限の欄を今日か、今日より後の日付に直して「更新」を押し直す |
| 「タスクの状態を変更できませんでした。」が赤い枠で出る | `toggle_task_complete` の `try` の中で例外が起きた | ターミナルの `ERROR` で始まる行の「完了の切り替えに失敗しました:」の後ろを読み、そこに出た名前や綴りを Step 1 のコードと見比べる |
| 「再開する」を押しても完了のまま | Step 3 の `value="in_progress"` の綴りが違い、`done` 扱いになった | `in_progress`（下線 1 本）と打ち直す |
| `消してみるタスク` の保存で、プロジェクトの欄の下に `This field is required.` が出る | プロジェクトが「プロジェクトを選択」のまま | 自分のプロジェクトを選んで「保存」を押し直す |
| 間違えて Day 19 のタスクを消した | `/tasks/1/` で「削除」の「OK」を押した | `/tasks/create/` で、Day 19 の Step 6 の表と同じ値のタスクを作り直す。番号は `1` ではなくなるので、明日からの `db.session.get(Task, 1)` の `1` は、一覧の行のリンクの番号に読み替える |
| 削除の後に `werkzeug.routing.exceptions.BuildError` で始まる文 | Step 1 の `url_for("project.detail", …)` の名前の綴りが違う。タスクは消えている | 末尾の `Did you mean` の後の名前に直す |

### Step 7: git add と git commit でこの Day の終わりを残す（3分）

今日の変更を記録し、GitHub にも送ります。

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
	modified:   app/templates/task/detail.html

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/core/exceptions.py
	app/templates/task/edit.html

no changes added to commit (use "git add" and/or "git commit -a")
```

Day 19 の終わりに `git push` をしていないと、2 行目は `Your branch is ahead of 'origin/main' by 1 commit.` になります。そのままで構いません。下の `git push` で Day 19 の記録も一緒に送ります。

```mermaid
flowchart LR
    A["変えた 3 つと<br>新しい 2 つのファイル"] -->|git add .| B["次の記録に入れるもの"]
    B -->|git commit| C["今日の記録"]
    C -->|git push| D["GitHub の記録"]
```

```text
git add .
git commit -m "タスクの編集・削除・完了の切り替えと、モデルでの入力チェック"
```

```text
[main 763a306] タスクの編集・削除・完了の切り替えと、モデルでの入力チェック
 5 files changed, 199 insertions(+)
 create mode 100644 app/core/exceptions.py
 create mode 100644 app/templates/task/edit.html
```

`[main` の後ろの 7 文字はあなたの画面では違う文字になります。`create mode` の 2 行が今日新しく作ったファイルです。

```text
git push
```

Day 18 と同じく、送り先を書かずに `git push` だけで GitHub に送れます。

#### 確認ポイント

- `git commit` の出力に `5 files changed` が出る
- `git push` の後に `git status` を打つと、2 行目が `Your branch is up to date with 'origin/main'.` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `no changes added to commit` で始まる文 | `git add .` を打たずに `git commit` を打った | `git add .` を打ってから `git commit` を打ち直す |
| `fatal: The current branch main has no upstream branch.` | Day 18 の `git push` で `-u` を付けなかった | `git push -u origin main` を打つ |

## 今日手に入れたもの

タスクの詳細画面から、直す・完了にする・再開する・消すの 4 つの操作ができるようになりました。ボタンは押してよい人にだけ出ます。直すのは管理者・作成者・担当者、消すのは管理者と作成者です。

Task のモデルには入力の決まりが入りました。画面のフォームを通るかどうかに関係なく、空白だけのタイトルや 1000 文字を超える説明はデータベースに入りません。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| `@validates` | モデルの列に値を入れるたびに関数を呼ぶ SQLAlchemy の印。関数が返した値が列に入る |
| 独自の例外 | `Exception` を継いで自分で作った例外のクラス。名前で種類を見分けられる |
| `super().__init__(…)` | 継ぐ元のクラスの `__init__` を呼ぶ書き方 |
| `<input type="hidden">` | 画面に出ない入力欄。ボタンを押すとフォームと一緒に値が送られる |
| `request.form.get(名前, 既定値)` | 送られたフォームの欄の値を読む。欄が無ければ既定値を返す |
| 型ヒント | `Optional[str]` のように、値の種類を書いておく注記。動きは変えない |

## 理解チェック

今日書いたコードと、画面に出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. `delete` で `project_id = task.project_id` を `try` の前に書いたのはなぜですか。**

A. 消した後の送り先に、タスクが入っていたプロジェクトの番号が要るからです。`commit` の後の `task` は、データベースに行が無いタスクを指します。それを読まずに済むよう、消す前に番号を写しておきました。

**Q2. 編集画面で、タイトルを空白だけにして「更新」を押したとき、止めたのはフォームとモデルのどちらですか。**

A. フォームです。欄の下に「タイトルは必須です。」と「。」付きの文が出ました。フォームの `DataRequired` が先に止めたので、`validate_on_submit()` が `False` を返し、モデルまで値が届きませんでした。

**Q3. 説明の決まりを `if value and len(value) > 1000:` と書いたのに、見積もり時間は `if value is not None and value < 0:` と書いたのはなぜですか。**

A. 見積もり時間の `0` を通したいからです。`if value and …` と書くと `0` は「値なし」と同じに扱われ、検査を通りません。説明は空の文字を検査しなくてよいので、`value and` で済みます。

## 次回予告

明日の Day 21 ではタスクの一覧画面を作ります。状態や担当者での絞り込みと、何件かのタスクをまとめて完了にする操作も足します。

今日は `/tasks/1/` の番号を打って詳細を開きました。明日からは一覧の行からたどれます。

---

## 次に読むもの

- 前の日: [Day 19](./day19_タスクの作成・詳細と本番でCookieをHTTPSに限る設定.md)
- 次の日: [Day 21](./day21_タスク一覧・絞り込み・一括完了.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 20: タスクの編集・削除・完了の切り替えと、モデルでの入力チェック |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
