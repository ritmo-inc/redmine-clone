# Day 24: コメントの投稿・編集・削除と、Render への公開

Day 23 でコメントの表とフォームができました。ただ、コメントを書けるのはまだ `flask shell` の中だけです。タスクの詳細画面を開いても、コメントはどこにも出ません。

今日は前半でタスクの詳細画面にコメント欄を作り、投稿・編集・削除をブラウザからできるようにします。後半では、ここまで作ったアプリを Render（作ったアプリをインターネットに公開するサービス）に載せます。今日の終わりには、あなたのアプリが `https://` で始まる URL で誰からでも開けるようになります。

## 今日のゴール

Day 24 を終えると、タスクの詳細画面の下にコメントが古い順に並び、その下の欄から新しいコメントを投稿できます。自分のコメントには「編集」と「削除」が出ます。さらに、同じアプリが Render の上で動き、本番の URL で登録・ログイン・コメントの投稿ができます。

![タスクの詳細画面の下に「コメント」の見出しがあり、編集と削除の付いた hanako のコメントと、ボタンの無い taro のコメント、入力欄が並ぶ](./screenshots/day24/goal.png)

- [ ] `app/routes/comment.py` に投稿・編集・削除の 3 つのビュー関数を書く
- [ ] コメント編集画面のテンプレート `edit.html` を書く
- [ ] タスクの詳細画面にコメント欄を足す
- [ ] `comment_bp` を `create_app` に登録する
- [ ] Render への公開の指示書 `render.yaml` を書く
- [ ] ブラウザで投稿・編集・削除を試し、taro からの見え方と比べる
- [ ] commit・push し、Render の Blueprint で公開して本番の URL を開く

## なぜこれをやるのか

コメントの表があっても、画面から書けなければ使われません。今日のビューは「誰がどのコメントに何をしてよいか」を確かめてから、表に 1 行足したり、書き換えたり、消したりします。権限の確かめ方は、Day 23 で Comment に書いた `can_edit` と `can_delete` をそのまま呼ぶだけです。

後半の公開は、手元のパソコンでしか動かなかったアプリを、ほかの人が使える場所に置く作業です。手元では `flask run` と SQLite（`instance/site.db` のファイル）で動かしてきました。本番では、Day 14 の gunicorn と Day 12 の PostgreSQL に入れ替えます。どちらの準備も済んでいるので、今日は Render に「何を入れて、どう起動するか」を 1 枚のファイルで伝えます。

```mermaid
flowchart LR
    A["手元のパソコン<br>git push"] --> B["GitHub<br>main ブランチ"]
    B --> C["Render<br>render.yaml を読む"]
    C --> D["build<br>poetry install"]
    D --> E["start<br>flask db upgrade<br>gunicorn"]
    E --> F["https://….onrender.com"]
    C --> G["PostgreSQL<br>redmine-db"]
    G -->|DATABASE_URL| E
```

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| Render へのデプロイ（`render.yaml`） | れんだーへのでぷろい | GitHub のコードを Render が取ってきて、決めた命令で部品を入れて起動する。何をどう起動するかを `render.yaml` に書いておく | 引っ越し業者に渡す作業の指示書。荷物（コード）はどこから運び、どの部屋（サーバーとデータベース）にどう置くかを紙に書いておけば、毎回同じ手順で運んでもらえる |

デプロイ（新しいコードで本番のアプリを作り直して動かすこと）は、明日からの Day でも push のたびに起きます。今日はその最初の 1 回です。

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | コメントのビューを書く | 34分 |
| Step 2 | コメント編集画面を書く | 15分 |
| Step 3 | タスク詳細にコメント欄を足す | 18分 |
| Step 4 | comment_bp を登録する | 9分 |
| Step 5 | render.yaml を書く（branch は main） | 24分 |
| Step 6 | flask run で画面を開いて確かめる | 10分 |
| Step 7 | commit・push し、Render の Blueprint で初回デプロイして本番の URL を開く | 20分 |

**合計時間**: 約 130 分です。

表の分は手を動かす時間です。説明を読む時間とエラーを直す時間に 20 分ほどを足して、全部で約 150 分を見込んでください。前半（Step 1〜4 のコメント）と後半（Step 5〜7 の公開）で区切れます。2 回に分けるなら、Step 4 の確認が終わったところで休むと続けやすくなります。

### Step 1: コメントのビューを書く（34分）

コメントの投稿・編集・削除の 3 つの URL を受け持つビュー関数を書きます。タスクのビュー（`app/routes/task.py`）に足すこともできます。ただ、タスクのファイルは Day 21 までで 200 行を超えています。コメントは自分の Blueprint（Day 6 で作った、ルートを機能ごとに分けたまとまり）を持たせて、別のファイルに分けます。

`app/routes` の中に `comment.py` を新しく作ります。

```text
app/
└── routes/
    ├── __init__.py
    ├── comment.py   ← 今日作る
    ├── main.py
    ├── project.py
    ├── task.py
    └── user.py
```

89 行あるので、5 つのコードに分けて書きます。

#### import と comment_bp、投稿の入口

```python
# filepath: app/routes/comment.py
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app import db
from app.forms.comment import CommentEditForm, CommentForm
from app.models.comment import Comment
from app.models.task import Task

comment_bp = Blueprint("comment", __name__, url_prefix="/comments")


@comment_bp.route("/add", methods=["POST"])
@login_required
def add_comment():
    form = CommentForm()

    if form.validate_on_submit():
        # タスクの存在確認
        task = db.get_or_404(Task, form.task_id.data)
```

`Blueprint("comment", __name__, url_prefix="/comments")` の 1 つ目の `"comment"` は Blueprint の名前です。`url_for("comment.add_comment")` のように、関数の名前の前に付けて URL を作るときに使います。`url_prefix="/comments"` で、このファイルの URL はすべて `/comments` から始まります。`"/add"` は `/comments/add` になります。

`methods=["POST"]` だけを書いたので、`/comments/add` はフォームの送信（POST）しか受け付けません。投稿の画面は別に作らず、タスクの詳細画面の下の欄から送ってきます。だからこの関数には「画面を出す」部分がありません。

`CommentForm()` は Day 23 に書いたフォームです。`validate_on_submit()` は、送られてきた `task_id` と `content` が決まりに合っているかを確かめます（Day 11）。合っていれば `if` の中に入ります。

`db.get_or_404(Task, form.task_id.data)` は、送られてきた番号のタスクを取り出し、無ければ 404 の画面を返します（Day 9）。`task_id` は画面に見えない欄から届きます。見えない欄でも、ブラウザの開発者ツールで書き換えれば好きな番号を送れます。だから届いた番号のタスクが本当にあるかを、ここで確かめます。

#### 権限を確かめて、コメントを保存する

`add_comment` を置き換えて、`task = …` の行の下に続きを足します。

```python
# filepath: app/routes/comment.py
# ◆ add_comment を置き換え
# ...
        task = db.get_or_404(Task, form.task_id.data)

        # アクセス権限チェック（タスク詳細と同じく、管理者かプロジェクトメンバー）
        if not (current_user.is_admin or task.project.is_member(current_user)):
            flash("❌ このタスクにコメントする権限がありません", "error")
            return redirect(url_for("task.detail", task_id=task.id))

        # コメントの作成
        comment = Comment()
        comment.content = form.content.data
        comment.task_id = task.id
        comment.user_id = current_user.id

        db.session.add(comment)
        db.session.commit()

        flash("💬 コメントを投稿しました！", "success")
        return redirect(url_for("task.detail", task_id=task.id))
```

`# ◆ add_comment を置き換え` は「`add_comment` の中身を、このコードで置き換える」という印です。先頭の `# ...` は「ここまでの行はそのまま残す」という意味です。印の行と `# ...` の行は打ちません。

`task.project.is_member(current_user)` は、プロジェクトのモデルに書いてある「この人はメンバーか」を答えるメソッドです。タスクの詳細画面を開けるのは、管理者かプロジェクトのメンバーだけでした（Day 19）。コメントを書ける人も同じにそろえます。詳細画面を開けない人が、URL に直接 POST してコメントを足すのを防ぎます。

条件に合わなければ `flash` でお知らせを出し、`redirect` で詳細画面へ戻します（Day 12 の POST の後に別の画面へ送る形）。

保存の 4 行は、`flask shell` で Day 23 に打った `Comment(…)` と同じことをしています。今日は `task_id` と `user_id` に番号を入れました。投稿した人は、ログインしている `current_user` です。フォームから受け取らないので、ほかの人の名前でコメントを書くことはできません。

#### 決まりに合わなかったとき

もう一度 `add_comment` を置き換えて、`if` を抜けた後の行を足します。

```python
# filepath: app/routes/comment.py
# ◆ add_comment を置き換え
# ...
        flash("💬 コメントを投稿しました！", "success")
        return redirect(url_for("task.detail", task_id=task.id))

    # バリデーションエラーの場合
    for field, errors in form.errors.items():
        for error in errors:
            flash(f"❌ {error}", "error")

    # エラーがある場合はタスク詳細ページに戻る
    task_id = request.form.get("task_id", type=int)
    if task_id:
        return redirect(url_for("task.detail", task_id=task_id))

    return redirect(url_for("task.list_tasks"))
```

ここに来るのは `validate_on_submit()` が `False` を返したとき、たとえば本文が空白だけのときです。`form.errors` には `{'content': ['コメントを入力してください']}` のような辞書が入っています（Day 23 の Step 5 で見た形）。二重の `for` で、欄ごとのエラーの文を 1 つずつ `flash` に渡します。

戻り先は、送られてきた `task_id` から決めます。`request.form.get("task_id", type=int)` は、届いた値を整数に直して返します（Day 11）。数に直せない値や空の値なら `None` になるので、そのときはタスクの一覧へ送ります。

この関数はどの道を通っても `redirect` で終わります。コメントの投稿で画面を作らないからです。

#### 編集のビュー

`add_comment` の下に `edit_comment` を足します。

```python
# filepath: app/routes/comment.py
# ◆ add_comment の後に追加
@comment_bp.route("/<int:comment_id>/edit", methods=["GET", "POST"])
@login_required
def edit_comment(comment_id):
    comment = db.get_or_404(Comment, comment_id)

    # 編集権限チェック
    if not comment.can_edit(current_user):
        flash("❌ このコメントを編集する権限がありません", "error")
        return redirect(url_for("task.detail", task_id=comment.task_id))

    form = CommentEditForm(obj=comment)

    if form.validate_on_submit():
        comment.content = form.content.data
        db.session.commit()

        flash("✅ コメントを更新しました！", "success")
        return redirect(url_for("task.detail", task_id=comment.task_id))

    return render_template("comment/edit.html", form=form, comment=comment)
```

`# ◆ add_comment の後に追加` は「`add_comment` の関数の下に、このコードを足す」という印です。関数の間の空行は 2 行あけます。

`"/<int:comment_id>/edit"` の `<int:comment_id>` は、URL の中の数を引数 `comment_id` として受け取る書き方です（Day 17）。`/comments/3/edit` を開くと、`comment_id` に `3` が入ります。

`comment.can_edit(current_user)` は Day 23 に書いたメソッドで、書いた本人か管理者なら `True` を返します。画面のボタンを隠しても、URL を打てば誰でもこの関数まで来られます。だから関数の入口で確かめます。

`CommentEditForm(obj=comment)` の `obj=comment` は、「欄の初めの値を `comment` から取る」という指定です。編集画面を開くと、入力欄に今の本文が入った状態で出ます。保存のボタンを押した後（POST）は、`obj` より送られてきた値が優先されます。

GET で開いたときと決まりに合わない値が届いたときは、`if` の中を飛ばします。最後の `render_template` が編集画面を出します。

#### 削除のビュー

`edit_comment` の下に `delete_comment` を足します。

```python
# filepath: app/routes/comment.py
# ◆ edit_comment の後に追加
@comment_bp.route("/<int:comment_id>/delete", methods=["POST"])
@login_required
def delete_comment(comment_id):
    comment = db.get_or_404(Comment, comment_id)

    # 削除権限チェック
    if not comment.can_delete(current_user):
        flash("❌ このコメントを削除する権限がありません", "error")
        return redirect(url_for("task.detail", task_id=comment.task_id))

    task_id = comment.task_id

    db.session.delete(comment)
    db.session.commit()

    flash("🗑️ コメントを削除しました", "success")
    return redirect(url_for("task.detail", task_id=task_id))
```

削除は POST だけにしました。GET の URL で消せると、リンクを開いただけで消えてしまうからです（Day 18 のプロジェクトの削除と同じ理由）。

`task_id = comment.task_id` で、消す前に戻り先の番号を取っておきます。`db.session.delete(comment)` と `commit()` の後は、その行はデータベースにありません。先に番号を控えておけば、消した後でも詳細画面へ戻れます。

`can_delete` は `can_edit` より許す人が 1 種類多く、タスクを作った人も入ります（Day 23）。自分のタスクに付いた困ったコメントを、タスクの作成者が消せるようにするためです。

#### 確認方法

ファイルを保存して、Python がファイルを読めるかを確かめます。

```text
poetry run python -c "from app.routes.comment import comment_bp; print(comment_bp.name, comment_bp.url_prefix)"
```

```text
comment /comments
```

Blueprint の名前と、URL の頭が出ました。まだ `create_app` に登録していないので、ブラウザで `/comments/…` を開いても 404 です。登録は Step 4 でします。

#### 確認ポイント

- `comment /comments` の 1 行が出る
- `comment.py` に `add_comment`・`edit_comment`・`delete_comment` の 3 つの関数が並ぶ

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ModuleNotFoundError: No module named 'app.routes.comment'` | ファイルの名前が `comment.py` でない。または `app/routes` の外に作った | VS Code の左の一覧で、`app/routes/comment.py` の場所にあるかを見る |
| `ImportError: cannot import name 'CommentEditForm' from 'app.forms.comment'` | Day 23 の Step 5 で `CommentEditForm` を書いていない | Day 23 の Step 5 の 3 つ目のコードを `app/forms/comment.py` に足す |
| `IndentationError: unexpected indent` | 2 つ目・3 つ目のコードの行の頭の空白の数が、上の行とずれた | `task = …` の行と、その下の `# アクセス権限チェック` の行の頭の空白を 8 個にそろえる |

### Step 2: コメント編集画面を書く（15分）

Step 1 の `edit_comment` が最後に出す画面を書きます。`app/templates` の中に `comment` のフォルダを作り、その中に `edit.html` を作ります。

```jinja
{# filepath: app/templates/comment/edit.html #}
{% extends "base.html" %} {% block title %}コメント編集{% endblock %}
{% block content %}
<div class="container mt-4">
  <h1 class="h3 mb-3">コメント編集</h1>
  <p class="text-muted">
    投稿者: {{ comment.user.name }} ／ 投稿日時: {{ comment.created_at.strftime('%Y/%m/%d %H:%M') }}
  </p>
  <form method="POST">
    {{ form.hidden_tag() }}
    {{ form.content(class="form-control mb-2") }}
    {% for error in form.content.errors %}
    <div class="text-danger small">{{ error }}</div>
    {% endfor %}
    {{ form.submit(class="btn btn-primary") }}
    <a href="{{ url_for('task.detail', task_id=comment.task_id) }}" class="btn btn-secondary">キャンセル</a>
  </form>
</div>
{% endblock %}
```

形は Day 13 のプロフィール編集画面と同じです。`{% extends "base.html" %}` でナビと枠を借り、`{% block content %}` の中に画面の中身を書きます（Day 6）。

| 行 | 役割 |
|----|------|
| `comment.user.name` | Day 23 の `relationship` で、コメントから書いた人をたどる |
| `strftime('%Y/%m/%d %H:%M')` | 日時を `2026/11/02 12:18` の形の文字にする |
| `form.hidden_tag()` | CSRF の合言葉（Day 12）を見えない欄で出す |
| `form.content(…)` | 本文の入力欄。`obj=comment` のおかげで今の本文が入って出る |
| `form.content.errors` | 決まりに合わなかったときの文。空なら 1 行も出ない |
| `form.submit(…)` | Day 23 に書いた `"✅ 更新"` のボタン |

`<form method="POST">` には `action` を書いていません。`action` が無いフォームは、今開いている URL（`/comments/3/edit`）へ送ります。表示も保存も同じ `edit_comment` が受け持つので、送り先を書かなくて済みます。

「キャンセル」はボタンではなくリンクにしました。フォームを送らずにタスクの詳細画面へ戻るだけだからです。Day 23 の `CommentEditForm` には `cancel` のボタンもありますが、この画面では使いません。

#### 確認方法

テンプレートの書き間違い（`{% endfor %}` の閉じ忘れなど）は、`flask shell` で読み込むと見つかります。

```text
poetry run flask shell
```

```text
>>> app.jinja_env.get_template("comment/edit.html")
<Template 'comment/edit.html'>
>>> exit()
```

`<Template 'comment/edit.html'>` が返れば、Jinja がファイルを最後まで読めています。画面に出すのは Step 4 の後です。

#### 確認ポイント

- `app/templates/comment/edit.html` の場所にファイルがある
- `get_template` が `<Template 'comment/edit.html'>` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateNotFound: comment/edit.html` | フォルダの名前が `comments` になっている。または `templates` の外に作った | `app/templates/comment/edit.html` の場所に置き直す |
| `jinja2.exceptions.TemplateSyntaxError: Unexpected end of template.` | `{% endfor %}` か `{% endblock %}` が無い | 最後の 2 行と、`{% for error … %}` の 2 行下を見比べる |

### Step 3: タスク詳細にコメント欄を足す（18分）

タスクの詳細画面（Day 19 の `detail.html`）の下に、コメントの一覧と投稿の欄を足します。ビュー関数の `detail` は、Day 19 から `comments` という名前で、そのタスクのコメントを古い順に渡しています。今日はそれを並べるだけです。

3 つのコードに分けて足します。

#### コメントを並べる

```jinja
{# filepath: app/templates/task/detail.html #}
{# ◆ block content を置き換え #}
{# ... #}
  </table>

  <h2 class="h5 mt-4">コメント</h2>
  {% for comment in comments %}
  <div class="border-bottom pb-2 mb-2">
    <strong>{{ comment.user.name }}</strong>
    <small class="text-muted">{{ comment.created_at.strftime('%Y-%m-%d %H:%M') }}</small>
    <div>{{ comment.content|nl2br }}</div>
  </div>
  {% else %}
  <p class="text-muted">まだコメントはありません。</p>
  {% endfor %}
</div>
{% endblock %}
```

`{# ◆ block content を置き換え #}` は「`{% block content %}` の中身を、このコードで置き換える」という印です。先頭の `{# ... #}` は、詳細の表の閉じタグ `</table>` までをそのまま残す意味です。印の行と `{# ... #}` の行は打ちません。

`{% for comment in comments %}` から `{% endfor %}` までが、コメント 1 件ごとに繰り返されます（Day 7）。間にある `{% else %}` は、`comments` が空のときだけ使われる部分です。コメントが 0 件なら「まだコメントはありません。」の 1 行が出ます。

`comment.content|nl2br` の `nl2br` は、`create_app` に足してあるフィルターです。本文の改行を `<br>`（HTML の改行）に変えます。そのとき `<` や `>` を先に `&lt;` `&gt;` へ置き換えます。だから本文に `<script>` と書かれても、ただの文字として出ます（Day 17 の XSS の話）。

#### 自分のコメントに編集と削除を出す

`block content` を置き換えて、日時の行と本文の行の間にボタンを足します。

```jinja
{# filepath: app/templates/task/detail.html #}
{# ◆ block content を置き換え #}
{# ... #}
    <small class="text-muted">{{ comment.created_at.strftime('%Y-%m-%d %H:%M') }}</small>
    {% if comment.user_id == current_user.id or current_user.is_admin %}
    <a href="{{ url_for('comment.edit_comment', comment_id=comment.id) }}" class="btn btn-link btn-sm">編集</a>
    <form method="post" action="{{ url_for('comment.delete_comment', comment_id=comment.id) }}" class="d-inline"
      onsubmit="return confirm('本当にこのコメントを削除しますか？')">
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />
      <button type="submit" class="btn btn-link btn-sm text-danger">削除</button>
    </form>
    {% endif %}
    <div>{{ comment.content|nl2br }}</div>
{# ... #}
```

真ん中の `{% if %}` の条件は、Comment の `can_edit` と同じ「書いた本人か管理者か」です。条件に合わない人の画面には、ボタンそのものが出ません。押せないボタンを見せないためで、守りの本体は Step 1 のビューの入口です。

削除は `<a>` のリンクではなく `<form method="post">` にしました。Step 1 の `delete_comment` が POST しか受け付けないからです。`onsubmit="return confirm(…)"` は、送る前にブラウザの小窓で確かめる書き方です（Day 18）。「キャンセル」を押すと `false` が返り、フォームは送られません。

`class="d-inline"` は、フォームを前の文字の続きに並べる Bootstrap の指定です。これが無いと、「削除」だけが次の行に落ちます。

#### 投稿の欄を置く

最後に `block content` を置き換えて、一覧の下に投稿のフォームを足します。

```jinja
{# filepath: app/templates/task/detail.html #}
{# ◆ block content を置き換え #}
{# ... #}
  {% endfor %}

  <form action="{{ url_for('comment.add_comment') }}" method="post">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />
    <input type="hidden" name="task_id" value="{{ task.id }}" />
    <textarea name="content" class="form-control mb-2" rows="3" placeholder="コメントを入力..." required></textarea>
    <button type="submit" class="btn btn-primary">コメント投稿</button>
  </form>
</div>
{% endblock %}
```

このフォームは `CommentForm` の部品（`form.content()` など）を使わず、HTML で直接書きました。それでも Step 1 の `CommentForm()` で受け取れます。フォームクラスが見るのは、届いた値の `name` だからです。

| `name` | 受け取る欄（Day 23 の CommentForm） |
|--------|-----------------------------------|
| `csrf_token` | Flask-WTF が自動で足す CSRF の欄 |
| `task_id` | `task_id = HiddenField(…)` |
| `content` | `content = TextAreaField(…)` |

`name` の綴りが 1 字でも違うと、フォームはその欄を「空」と読みます。`task_id` の値には `{{ task.id }}` で、今開いているタスクの番号を入れます。どのタスクへのコメントかを、見えない欄でビューに伝えるためです。

`<textarea>` の `required` は、空のまま「コメント投稿」を押すとブラウザが止める指定です。空白だけは止めないので、そこは Step 1 の `validate_on_submit()` が断ります。

#### 確認方法

`poetry run flask run --debug` で起動し、ログインしてタスクの詳細画面を開きます。

![ブラウザに werkzeug.routing.exceptions.BuildError と Could not build url for endpoint 'comment.edit_comment' の文が出たエラー画面](./screenshots/day24/build-error.png)

```text
werkzeug.routing.exceptions.BuildError: Could not build url for endpoint 'comment.edit_comment' with values ['comment_id']. Did you mean 'project.edit' instead?
```

この時点ではエラーが出るのが正しい状態です。`url_for('comment.edit_comment', …)` は、登録された URL の一覧から `comment.edit_comment` を探します。`comment_bp` をまだ登録していないので見つからず、URL を作れません。昨日 `flask shell` で作ったコメントがあると、ボタンの行の `url_for` で止まります。コメントが無いタスクでも、投稿の欄の `url_for('comment.add_comment')` で同じエラーになります。Ctrl+C で止め、Step 4 へ進みます。

#### 確認ポイント

- `detail.html` の `</table>` の下に、`コメント` の見出しから `</form>` までが入っている
- 詳細画面を開くと `BuildError` が出て、`comment.` で始まる名前が書かれている

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateSyntaxError: Encountered unknown tag 'endblock'.` で始まり、`'endfor'` を含む文 | `{% endfor %}` を書き忘れた | 1 つ目のコードの `{% else %}` の 2 行下に `{% endfor %}` があるかを見る |
| `jinja2.exceptions.TemplateSyntaxError: Encountered unknown tag 'endfor'.` で始まり、`'endif'` を含む文 | 2 つ目のコードの `{% endif %}` を書き忘れた | `</form>` の下に `{% endif %}` があるかを見る |
| `BuildError` の文に `comment.` ではなく `task.` で始まる名前が出る | `url_for` の名前の綴りを変えてしまった | 詳細画面の上の方の `url_for('task.…')` の行を、Day 19 のコードと見比べる |

### Step 4: comment_bp を登録する（9分）

Step 3 のエラーを消すには、Step 1 の `comment_bp` を `create_app` に登録します。Day 6 で `main_bp` を登録したのと同じ 2 行です。

```python
# filepath: app/__init__.py
# ◆ create_app を置き換え
# ...
        return f"{hours}:{mins:02d}"

    from app.routes.comment import comment_bp
    from app.routes.main import main_bp
# ...
    app.register_blueprint(user_bp)
    app.register_blueprint(comment_bp)
    app.register_blueprint(project_bp)
# ...
```

`# ◆ create_app を置き換え` は「`create_app` の中身を、このコードで置き換える」という印です。`# ...` の 3 か所は、そこにある行をそのまま残します。`# ...` のすぐ上と下の行は今あるままの行で、足す場所の目印になります。足すのは次の 3 行だけです。

| 足す行 | 入る場所 |
|--------|---------|
| 空行と `from app.routes.comment import comment_bp` | `format_time` のフィルターの `return` の下、`from app.routes.main …` の上 |
| `app.register_blueprint(comment_bp)` | `app.register_blueprint(user_bp)` の下 |

`from app.routes.comment import comment_bp` を `create_app` の中に書くのは、ほかの Blueprint と同じ理由です。`comment.py` は 4 行目で `from app import db` を読みます。ファイルの頭で読むと、`app/__init__.py` がまだ `db` を作り終える前に `comment.py` が `db` を探してしまいます。関数の中なら、`db` ができた後に読まれます。

`register_blueprint` の順番は、URL の決まり方には関わりません。`/comments` で始まる URL は `comment_bp` しか持っていないからです。

#### 確認方法

登録された URL の一覧を出します。

```text
poetry run flask routes
```

```text
Endpoint                   Methods    Rule
-------------------------  ---------  --------------------------------------------------------
comment.add_comment        POST       /comments/add
comment.delete_comment     POST       /comments/<int:comment_id>/delete
comment.edit_comment       GET, POST  /comments/<int:comment_id>/edit
main.index                 GET        /
```

一覧の頭に `comment.` で始まる 3 行が増えました。`main.index` の下には、プロジェクト・タスク・ユーザーの行が続きます（ここでは省きました）。Step 3 の `url_for('comment.edit_comment', …)` は、この一覧の 3 行目から URL を作ります。

`poetry run flask run --debug` で起動し直して、タスクの詳細画面を開きます。

![タスクの詳細画面の下に「コメント」の見出しがあり、hanako の「見出し案を3つ書きました」に編集と削除のリンクが付き、その下に入力欄が並ぶ](./screenshots/day24/comments-first.png)

`BuildError` が消え、詳細の表の下に「コメント」の見出しが出ました。Day 23 の Step 7 で `flask shell` から作ったコメントが 1 件並びます。自分のコメントなので「編集」と「削除」も出ています。コメントが無いタスクを開くと「まだコメントはありません。」が出ます。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- `flask routes` に `comment.add_comment`・`comment.delete_comment`・`comment.edit_comment` の 3 行が出る
- タスクの詳細画面にコメントの見出しと投稿の欄が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `NameError: name 'comment_bp' is not defined` | `register_blueprint(comment_bp)` は書いたが、import の行が無い | `from app.routes.comment import comment_bp` を `from app.routes.main …` の上に足す |
| `flask routes` に `comment.` の行が出ない | `register_blueprint(comment_bp)` の行が無い。または保存していない | `app.register_blueprint(user_bp)` の下に足して保存する |
| `ImportError: cannot import name 'db' from 'app'` で始まる文 | import の行を `create_app` の外（ファイルの頭）に書いた | 行を消し、`create_app` の中の `from app.routes.main …` の上に書き直す |

### Step 5: render.yaml を書く（branch は main）（24分）

ここから後半の公開です。Render には、ブラウザの画面で 1 つずつ設定を選んで公開する方法もあります。この教材では、設定をファイルに書いて GitHub に置く方法を使います。Render はこのファイルを Blueprint（Render が読む、作る物の一覧を書いた指示書）として読み、Web サービスとデータベースを一度に作ります。

ファイルに書く理由は 2 つあります。画面で選んだ設定は、何を選んだかが後から見えません。ファイルなら Git の記録に残り、間違えたら直して push し直せます。もう 1 つは、教材のとおりに打てば誰でも同じ設定になることです。

プロジェクトのいちばん上のフォルダ（`app` と同じ並び）に `render.yaml` を作ります。Flask の `app` の中ではありません。Render はリポジトリのいちばん上にある `render.yaml` を探すからです。

```text
redmine-clone/
├── app/
├── config.py
├── gunicorn.conf.py
├── pyproject.toml
└── render.yaml   ← 今日作る
```

YAML（ヤムル。字下げで入れ子を表す設定ファイルの書き方）は、行の頭の空白の数で意味が変わります。Python と同じく、空白の数をそろえて打ちます。タブは使えません。

40 行あるので、3 つのコードに分けて書きます。

#### Web サービスの名前と、build と start の命令

```yaml
# filepath: render.yaml
services:
  - type: web
    name: redmine-clone
    runtime: python
    plan: free
    # build では DB に触れない。Poetry は Render の Python ランタイムに入っているものを使い、
    # 版は envVars の POETRY_VERSION の1か所で決める。1行目でビルドログに実際の版を出す。
    buildCommand: |
      poetry --version
      poetry install --only main --no-interaction
      mkdir -p instance logs uploads
    # preDeployCommand は有料の plan だけで使えるので、テーブルの作成（flask db upgrade）は
    # 起動の前段に置く。upgrade が失敗したら gunicorn は起動せず、ヘルスチェックが通らないので切り替わらない。
    startCommand: flask db upgrade && gunicorn -c gunicorn.conf.py "app:create_app()"
    branch: main
```

YAML の `#` から行の終わりまでは、Python と同じくメモ（コメント）です。Render は読みません。

`services:` の下の `- type: web` から始まる塊が、Web サービス（ブラウザからの頼みに答えるアプリ）1 つ分です。`-` は「一覧の 1 つ目」の印です。

| 行 | 意味 |
|----|------|
| `name: redmine-clone` | Render の画面に出るサービスの名前。本番の URL の頭にも使われる |
| `runtime: python` | Python の入ったサーバーで動かす |
| `plan: free` | 無料の大きさ（Render の説明書では CPU 0.1 個分・メモリ 512MB）で動かす |
| `buildCommand` | コードを取ってきた後に 1 回だけ打つ命令。部品を入れる |
| `startCommand` | アプリを起動する命令 |
| `branch: main` | GitHub の `main` ブランチのコードを使う |

`buildCommand: |` の `|` は「次の行から、字下げした行を 1 行ずつ命令として打つ」という印です。3 行の命令が上から順に打たれます。

1 行目の `poetry --version` は Poetry の版を出すだけの命令です。Render のログに版が出るので、どの Poetry で入れたかが後から分かります。

2 行目の `poetry install --only main --no-interaction` は、Day 3 の `poetry install` と同じく部品を入れます。`--only main` で、pytest や black のような開発のときだけ使う部品を外します。本番では使わないからです。`--no-interaction` は、途中で質問が出ても止まらずに進める指定です。Render の build には、答えを打つ人がいません。

3 行目の `mkdir -p instance logs uploads` はフォルダを作る命令です。`instance` は `create_app` も起動のときに作るので、ここで作らなくても困りません。`logs` と `uploads` は、今のアプリでは使っていません。

`startCommand` の `&&` は「左の命令が成功したときだけ、右の命令を打つ」という意味です。

```mermaid
flowchart LR
    A["flask db upgrade"] -->|成功| B["gunicorn で起動"]
    A -->|失敗| C["起動しない<br>前の版が動き続ける"]
```

`flask db upgrade` は、Day 9 から手元で打ってきた命令と同じです。本番の PostgreSQL は最初は空です。`migrations/versions` の記録を古い順に当てて、`user` から `comments` までの表を作ります。2 回目からの起動では、まだ当てていない記録だけを当てます。新しい記録が無ければ何もしません。

`gunicorn -c gunicorn.conf.py "app:create_app()"` は、手元で gunicorn を試したときと同じ起動の命令です。`flask run` は 1 人で試すための開発用のサーバーで、本番では使いません（Day 14）。`gunicorn.conf.py` の `bind` は、Render が環境変数 `PORT` で渡す番号で待ち受けます。

コメントにある `preDeployCommand` は、build の後・起動の前に 1 回だけ打つ命令を書く欄です。説明書によると有料の plan だけで使えます。無料で使うので、`flask db upgrade` を `startCommand` の前に置きました。

#### 環境変数のうち、Python と Poetry の版

```yaml
# filepath: render.yaml
# ◆ ファイル全体を置き換え
# ...
    branch: main
    envVars:
      - key: PYTHON_VERSION
        value: 3.14.6
      - key: POETRY_VERSION
        value: 2.5.1
      # tracked の poetry.toml（create = true、in-project = true）より環境変数が優先される。
      # 依存を .venv ではなく、Render が起動に使う Python の環境へ入れるため。
      - key: POETRY_VIRTUALENVS_CREATE
        value: "false"
```

`# ◆ ファイル全体を置き換え` は「ファイルの 1 行目から最後の行までを、このコードで置き換える」という印です。先頭の `# ...` は `branch: main` の行までをそのまま残す意味です。印の行と `# ...` の行は打ちません。

`envVars:` の下には、本番のサーバーに渡す環境変数（Day 5 の `.env` に書いたような、アプリの外から渡す設定）を `- key:` と `value:` の組で並べます。手元の `.env` は Git に入れていないので、Render には届きません。本番で使う値は、ここに書くか Render に作らせます。

| key | value | 意味 |
|-----|-------|------|
| `PYTHON_VERSION` | `3.14.6` | Render が使う Python の版。Day 1 で入れた 3.14 にそろえる |
| `POETRY_VERSION` | `2.5.1` | Render が使う Poetry の版。Day 3 で入れた版にそろえる |
| `POETRY_VIRTUALENVS_CREATE` | `"false"` | Poetry に `.venv` を作らせない |

Render の説明書（[Setting Your Python Version](https://render.com/docs/python-version)、2026 年 11 月 2 日に確認）によると、`PYTHON_VERSION` には `3.14.6` のように 3 つの数まで書きます。書かないと Render の決めた版で動きます。手元と同じ版を書いておけば、「手元では動くのに本番では動かない」の原因を 1 つ減らせます。

`POETRY_VIRTUALENVS_CREATE` が要るのは、手元の `poetry.toml` に `create = true` と `in-project = true` があるからです。手元では、この設定で部品をプロジェクトの中の `.venv` に入れ、`poetry run` で使ってきました（Day 3）。`startCommand` は `poetry run` を付けずに `flask` と `gunicorn` を打ちます。部品が `.venv` に入ったままだと、Render の Python からは見えません。`"false"` を渡して、部品を Render の Python に直接入れさせます。環境変数は `poetry.toml` より優先されます。

`"false"` を `"` で囲んだのは、YAML が囲まない `false` を「文字」ではなく「真偽の値」と読むからです。環境変数は文字で渡すものなので、文字の `"false"` にします。

#### データベースと鍵

```yaml
# filepath: render.yaml
# ◆ ファイル全体を置き換え
# ...
        value: "false"
      - key: DATABASE_URL
        fromDatabase:
          name: redmine-db
          property: connectionString
      - key: SECRET_KEY
        generateValue: true
      - key: FLASK_APP
        value: "app"
      - key: FLASK_ENV
        value: "production"
    autoDeploy: true

databases:
  - name: redmine-db
    plan: free
    ipAllowList: []
```

先頭の `# ...` は `value: "false"` の行までを残します。

ファイルの下の `databases:` が、PostgreSQL のデータベース 1 つ分です。`name: redmine-db` で名前を付け、`plan: free` で無料の大きさにします。`ipAllowList: []` は、Render の外からこのデータベースにつなぐのを全部断る指定です（`[]` は空の一覧）。データベースに話しかけるのは、同じ Render の中の Web サービスだけだからです。

| key | 書き方 | 入る値 |
|-----|--------|--------|
| `DATABASE_URL` | `fromDatabase` | `redmine-db` につなぐための URL（`postgresql://` で始まる） |
| `SECRET_KEY` | `generateValue: true` | Render が作った、でたらめな長い文字 |
| `FLASK_APP` | `value` | `flask` の命令が読むアプリ（`app` のフォルダ） |
| `FLASK_ENV` | `value` | `production` の文字 |

`fromDatabase` は「下の `databases:` で作るデータベースの、`connectionString`（つなぐための URL）を入れる」という書き方です。データベースのパスワードを自分で打たずに済みます。届いた URL は、Day 12 の `normalize_database_url` が `postgresql+psycopg://` に書き換えてから使います。

`SECRET_KEY` は Day 5 で作った、ログインの Cookie に署名する鍵です。手元の `.env` の値を本番に使い回すと、鍵を知っている人が誰のログインでも作れてしまいます。`generateValue: true` で、Render に本番だけの鍵を作らせます。鍵は Render の中にだけあり、GitHub には残りません。

`FLASK_APP` は手元の `.env` と同じ値です。`startCommand` の `flask db upgrade` に、どのアプリの表を作るかを伝えます。

`FLASK_ENV` の行は、今の Flask（3.x）では読まれません。昔の Flask が開発用と本番用の切り替えに使っていた名前です。この行を消しても動きは変わりません。本番で `debug` を切るのは、`gunicorn` が `--debug` を付けずに起動するからです。そのとき Day 19 の `SESSION_COOKIE_SECURE` は `True` になり、Cookie は HTTPS でしか送られません。Render の URL は `https://` なので、ログインはそのまま使えます。

`autoDeploy: true` は、`main` に push があるたびに Render が作り直す指定です。明日からの Day は、push するだけで本番が新しくなります。

#### 確認方法（macOS・Linux）: Render と同じ命令を手元で打つ

`startCommand` と同じ命令を手元で打ち、命令の綴りに間違いが無いかを確かめます。gunicorn は Windows では動かないので（Day 14）、Windows の人はこの確認を飛ばし、次の Step へ進みます。

```text
poetry run flask db upgrade && poetry run gunicorn -c gunicorn.conf.py "app:create_app()"
```

```text
INFO  [alembic.runtime.migration] Context impl SQLiteImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
[2026-11-02 12:20:00 +0000] [21272] [INFO] Starting gunicorn 21.2.0
[2026-11-02 12:20:00 +0000] [21272] [INFO] Listening at: http://0.0.0.0:8000 (21272)
[2026-11-02 12:20:00 +0000] [21272] [INFO] Using worker: sync
[2026-11-02 12:20:00 +0000] [21274] [INFO] Booting worker with pid: 21274
[2026-11-02 12:20:00 +0000] [21275] [INFO] Booting worker with pid: 21275
```

手元では `poetry run` を付けます。手元の部品は `.venv` に入っているからです。`Running upgrade` の行が出ないのは、手元のデータベースにはもう全部の記録が当たっているからです。Render の最初の起動では、`Running upgrade` の行が記録の数だけ出ます。

`Listening at: http://0.0.0.0:8000` は、8000 番で待ち受けている印です。`Booting worker` が 2 行あるのは、`gunicorn.conf.py` の `workers = 2` で 2 つの係を起こしたからです。ブラウザで `http://127.0.0.1:8000/login` を開くとログインの画面が出ます。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- `render.yaml` が `app` のフォルダの中ではなく、`pyproject.toml` と同じ並びにある
- `branch: main` と `autoDeploy: true` の行がある
- （macOS・Linux）`Listening at: http://0.0.0.0:8000` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `command not found` と `gunicorn` を含む行 | `&&` の右の `gunicorn` の前に `poetry run` を書き忘れた | `&&` の右も `poetry run gunicorn …` にする |
| `[ERROR] Connection in use: ('0.0.0.0', 8000)` | 前に起動した gunicorn がまだ動いている | そのターミナルで Ctrl+C を押してから打ち直す |

### Step 6: flask run で画面を開いて確かめる（10分）

コメントの投稿・編集・削除を順に試し、2 人目のユーザー taro からの見え方と比べます。taro は Day 22 で社内報のメンバーに入れました。まだならメンバー画面で足しておきます。

```text
poetry run flask run --debug
```

#### 投稿する

自分のユーザーでログインし、ナビの「タスク」から `11月号の原稿を書く` を開きます。下の欄に次の 2 行を打ち、「コメント投稿」を押します。1 行目の終わりで Enter を押すと、欄の中で改行できます。

```text
<b>太字</b>にはなりません
2行目です
```

![上に「コメントを投稿しました！」が出て、2 件目のコメントに <b>太字</b>にはなりません と 2行目です が 2 行で並ぶ詳細画面](./screenshots/day24/comment-posted.png)

上に緑の枠で `💬 コメントを投稿しました！` が出て、コメントが 2 件になります。2 件目は、`<b>` が文字のまま出て、2 行に分かれています。`nl2br` が先に `<` を `&lt;` に変え、その後で改行を `<br>` に変えたからです。

ターミナルには次の 2 行が出ます。

```text
127.0.0.1 - - [02/Nov/2026 12:19:24] "POST /comments/add HTTP/1.1" 302 -
127.0.0.1 - - [02/Nov/2026 12:19:24] "GET /tasks/1/ HTTP/1.1" 200 -
```

`302` は「別の URL へ行ってください」という返事です（Day 12）。`add_comment` は保存した後に画面を作らず、詳細画面の URL を返しました。ブラウザはその URL を開き直し、新しいコメントの入った画面を受け取りました。

続けて、欄にスペースを 3 つだけ打って「コメント投稿」を押します。

![上に赤い枠で「コメントを入力してください」が出たタスクの詳細画面](./screenshots/day24/comment-blank.png)

赤い枠で `❌ コメントを入力してください` が出て、コメントは増えません。ブラウザの `required` は空白を文字と数えて通しましたが、`DataRequired` は空白だけの値を空と読みます。そこで Step 1 の `for error in errors` の行が、この文を `flash` に渡しました。

#### 編集する

1 件目のコメントの「編集」を押します。

![見出し「コメント編集」の下に投稿者 hanako と投稿日時、今の本文が入った入力欄、更新とキャンセルのボタンが並ぶ画面](./screenshots/day24/comment-edit.png)

URL は `/comments/1/edit` です。入力欄には今の本文が入っています。本文を `見出し案を3つ書きました。2つ目が本命です` に直し、「✅ 更新」を押します。詳細画面に戻り、`✅ コメントを更新しました！` が出て、1 件目の本文が変わります。

#### 削除する

2 件目のコメントの「削除」を押します。ブラウザの小窓に `本当にこのコメントを削除しますか？` が出るので、「OK」を押します。

![上に「コメントを削除しました」が出て、コメントが 1 件に戻った詳細画面](./screenshots/day24/comment-deleted.png)

`🗑️ コメントを削除しました` が出て、コメントは 1 件に戻ります。

#### taro から見る

ナビの「ログアウト」を押し、taro でログインし直します。同じタスクを開き、`写真は私が選びます` と投稿します。

![hanako のコメントには編集と削除が無く、taro のコメントにだけ編集と削除が付いた詳細画面](./screenshots/day24/comments-taro.png)

hanako のコメントには「編集」と「削除」が出ていません。taro が書いたコメントにだけ出ます。`detail.html` の `{% if comment.user_id == current_user.id or current_user.is_admin %}` が、行ごとに「書いた本人か」を確かめたからです。

最後に、ボタンを通らずに URL を打ちます。ブラウザのアドレスバーに `http://127.0.0.1:5000/comments/1/edit` と打って開きます。1 番は hanako のコメントです。

![上に赤い枠で「このコメントを編集する権限がありません」が出たタスクの詳細画面](./screenshots/day24/comment-denied.png)

編集画面は開かず、詳細画面に戻されて `❌ このコメントを編集する権限がありません` が出ます。ボタンを隠しただけでは、URL を知っている人を止められません。止めたのは Step 1 の `edit_comment` の入口の `can_edit` です。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- 投稿すると `💬 コメントを投稿しました！` が出て、`<b>` が文字のまま出る
- 空白だけを送ると `コメントを入力してください` のお知らせが出る
- taro の画面では、hanako のコメントに「編集」と「削除」が出ない
- taro が `/comments/1/edit` を開くと `このコメントを編集する権限がありません` のお知らせが出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| 投稿すると `Bad Request` と `The CSRF token is missing.` が出る | 投稿のフォームの `csrf_token` の行が無い。または `name` の綴りが違う | Step 3 の 3 つ目のコードの 2 行目と見比べる |
| 投稿すると `❌ コメントするタスクがありません` が出る | 投稿のフォームの `task_id` の行が無い。または `name="task_id"` の綴りが違う | Step 3 の 3 つ目のコードの 3 行目と見比べる |
| taro で開くと `このタスクにはアクセスできません。` が出る | taro が社内報のメンバーでない | 自分のユーザーでログインし、社内報のメンバー画面から taro を足す（Day 22） |
| 「削除」を押しても小窓が出ずに消える | `onsubmit="return confirm(…)"` の行が無い | Step 3 の 2 つ目のコードの `<form method="post" …` の次の行と見比べる |

### Step 7: commit・push し、Render の Blueprint で初回デプロイして本番の URL を開く（20分）

今日の変更を記録して GitHub に送り、Render で公開します。

#### commit して push する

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
	modified:   app/templates/task/detail.html

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/routes/comment.py
	app/templates/comment/
	render.yaml

no changes added to commit (use "git add" and/or "git commit -a")
```

`Untracked files` に `render.yaml` があることを確かめます。Render は GitHub にある `render.yaml` しか読めません。

```text
git add .
git commit -m "コメントの投稿・編集・削除と render.yaml"
git push
```

```text
[main 44bac40] コメントの投稿・編集・削除と render.yaml
 5 files changed, 176 insertions(+)
 create mode 100644 app/routes/comment.py
 create mode 100644 app/templates/comment/edit.html
 create mode 100644 render.yaml
To https://github.com/<ユーザー名>/redmine-clone.git
   54d35f2..44bac40  main -> main
```

`54d35f2..44bac40` は「GitHub の `main` を、前の記録から今の記録まで進めた」という印です。7 文字の並びは、あなたの画面では違う文字になります。前の日までの記録をまだ送っていなければ、その記録もここで一緒に送られます。

`git push` の出力は、手元に作った送り先で同じ命令を打って確かめたものです。`To` の行の URL だけ、GitHub の形に書き換えました。

#### Render のアカウントを作る

ここから先の Render の画面は、この教材を作るときに操作して確かめていません。手順は Render の説明書（[Render Blueprints](https://render.com/docs/infrastructure-as-code)、2026 年 11 月 2 日に確認）に書かれている名前で書きます。画面の文言は Render の都合で変わることがあります。そのため、公開できたかは最後に本番の URL を開いて判断します。

1. ブラウザで `https://render.com` を開き、右上の `Sign Up`（登録）を押す
2. GitHub で登録する方を選び、Day 18 で作った GitHub のアカウントでログインする
3. GitHub の画面で、Render にアカウントの情報を渡してよいかを聞かれたら許可する

GitHub で登録すると、Render が GitHub のリポジトリを読めるようになります。Render はそこからコードを取ってきます。

#### Blueprint で公開する

1. Render のダッシュボード（ログインした後の最初の画面）で `New` を押し、`Blueprint` を選ぶ
2. リポジトリの一覧から `redmine-clone` を探し、横の `Connect` を押す。一覧に無ければ、GitHub に Render がリポジトリを読む許可を足す画面へ進み、`redmine-clone` を選ぶ
3. Blueprint の名前に `redmine-clone` と入れ、ブランチは `main` を選ぶ
4. `render.yaml` から読んだ作る物の一覧が出る。`redmine-clone`（Web サービス）と `redmine-db`（データベース）の 2 つが並ぶことを確かめる
5. `Deploy Blueprint` を押す

```mermaid
sequenceDiagram
    participant R as Render
    participant G as GitHub
    participant D as redmine-db
    R->>D: PostgreSQL を作る
    R->>G: main のコードを取ってくる
    R->>R: buildCommand（poetry install）
    R->>R: startCommand（flask db upgrade）
    R->>D: 表を作る
    R->>R: gunicorn で起動
```

4 で一覧の代わりに赤い文が出たら、`render.yaml` の書き方に間違いがあります。文に書かれた行の番号を手掛かりに、手元の `render.yaml` の字下げと綴りを Step 5 のコードのとおりに直し、commit・push してからやり直します。

#### ログを読む

`Deploy Blueprint` を押すと、Web サービスの作り直しが始まります。サービスの名前（`redmine-clone`）を押すと、左に `Logs`（ログ。サーバーが打った命令と出力の記録）があります。初めての公開は部品を全部入れるので、数分かかります。

ログは上から下へ、起きた順に並びます。今日の命令が出す行は、手元で打ったときと同じ文です。順に、次の行が出るかを見ます。

| 順番 | 探す行 | 打った命令 |
|------|--------|-----------|
| 1 | `Poetry (version 2.5.1)` | `poetry --version` |
| 2 | `Installing` で始まる行が部品の数だけ | `poetry install` |
| 3 | `Running upgrade` の行が記録の数だけ | `flask db upgrade` |
| 4 | `Listening at: http://0.0.0.0:10000` | `gunicorn` |

4 の番号が手元の 8000 と違うのは、Render が `PORT` に `10000` を渡すからです（Render の説明書 [Environment Variables](https://render.com/docs/environment-variables) による）。

途中で止まったときは、赤い行や `Error` の入った行のうち、いちばん上のものを読みます。下の方の行は、最初のエラーの後に続けて出た行です。どの命令の行の後で止まったかを見れば、build で止まったのか、起動で止まったのかが分かります。起動で止まったときは、手元の `poetry run flask run --debug` で同じエラーが出ないかも確かめます。

#### 本番の URL を開く

ダッシュボードで `redmine-clone` を押すと、画面の上に `https://` で始まり `.onrender.com` で終わる URL が出ます。この URL を開きます。

トップページが出れば、公開できています。本番のデータベースは、手元の `instance/site.db` とは別のものです。手元で登録した hanako も taro も、本番にはいません。ナビの「登録」から、本番用のユーザーを登録してログインします。

続けて、プロジェクトを 1 つ作り、タスクを 1 件作って、詳細画面からコメントを投稿します。手元と同じお知らせが出れば、Render の上で PostgreSQL を使って動いています。

#### 無料の plan で知っておくこと

Render の説明書（[Deploy for Free](https://render.com/docs/free)、2026 年 11 月 2 日に確認）には、無料の plan について次のことが書かれています。

| 何に | 起きること |
|------|-----------|
| Web サービス | 15 分のあいだ誰も開かないと止まる。次に開いたとき、動き出すまで 1 分ほどかかる |
| データベース | 作ってから 30 日で期限が切れる。その後 14 日のうちに有料に切り替えないと、データごと消える |

URL を開いて読み込みがなかなか終わらないときは、止まっていたサービスが動き出すのを待っています。1 分ほど待ちます。

データベースの 30 日は、今日から数えます。この教材の残りの Day 25〜30 は 30 日のうちに収まります。教材を終えた後も使い続けたいデータは、本番に置かないでください。

#### 確認ポイント

- `git push` の出力に `main -> main` が出る
- Render のログに `Listening at: http://0.0.0.0:10000` が出る
- 本番の URL（`https://…onrender.com`）でユーザー登録・ログイン・コメントの投稿ができる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| Blueprint の画面で `render.yaml` が見つからないと出る | `render.yaml` を push していない。または `app` のフォルダの中に作った | `git status` で `render.yaml` が残っていないかを見る。`pyproject.toml` と同じ並びに置き、commit・push し直す |
| 本番のログインで `メールアドレスまたはパスワードが正しくありません。` が出る | 手元で登録したユーザーでログインした | 本番のナビの「登録」から登録し直す |
| ログが `poetry install` の途中で止まり、`Error` の行がある | 手元で `pyproject.toml` を書き換えたまま `poetry.lock` を直していない | 手元で `poetry install` を打ってエラーが出ないことを確かめ、`poetry.lock` も commit・push する |
| 本番の URL を開くと読み込みが 1 分ほど続く | 無料の Web サービスが止まっていた | そのまま待つ。止まる前の状態に戻る |

## 今日手に入れたもの

タスクの詳細画面で、コメントを投稿・編集・削除できるようになりました。ボタンは書いた本人と管理者にだけ出て、ビューの入口でも同じ条件で確かめます。

そして、アプリがインターネットに出ました。`render.yaml` の 40 行は、コードの取り先・入れる部品・起動の命令・つなぐデータベースを Render に伝えています。明日からは、push するだけで本番が作り直されます。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| デプロイ | 新しいコードで本番のアプリを作り直して動かすこと |
| Render | 作ったアプリをインターネットに公開するサービス |
| `render.yaml` | Render に作る物（Web サービスとデータベース）と、その設定を伝えるファイル |
| Blueprint | Render が `render.yaml` を読んで、書かれた物をまとめて作る仕組み |
| `buildCommand` | コードを取ってきた後に 1 回打つ命令。部品を入れる |
| `startCommand` | アプリを起動する命令。起動のたびに打たれる |
| `envVars` | 本番のサーバーに渡す環境変数の一覧 |
| `fromDatabase` | Render が作ったデータベースにつなぐ URL を、環境変数に入れる書き方 |
| `generateValue` | Render にでたらめな長い文字を作らせて、環境変数に入れる書き方 |
| ログ | サーバーが打った命令と、その出力の記録 |

## 理解チェック

今日書いたコードと、ブラウザに出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. Step 3 を書いた後、Step 4 の前に詳細画面を開くと `BuildError` が出ました。なぜですか。**

A. `url_for('comment.edit_comment', …)` が、登録された URL の一覧から `comment.edit_comment` を探したからです。`comment_bp` をまだ `create_app` に登録していなかったので、一覧に無く、URL を作れませんでした。

**Q2. 詳細画面の `{% if %}` で、ほかの人のコメントのボタンを隠しました。それでも `edit_comment` の入口の `can_edit` は要りますか。**

A. 要ります。`{% if %}` はボタンを出すかどうかを決めるだけです。taro が `/comments/1/edit` を直接打ったとき、止めたのは `edit_comment` の `can_edit` でした。

**Q3. `render.yaml` の `startCommand` から `flask db upgrade &&` を消すと、本番では何が起きますか。**

A. 本番の PostgreSQL に表が作られないまま gunicorn が起動します。登録やログインでデータベースを読もうとしたとき、表が無いというエラーになります。

## 次回予告

明日の Day 25 では、管理者だけが開けるユーザーの一覧・詳細・編集の画面を作ります。公開したアプリには、作った人の知らない人も登録します。誰が登録しているかを見られる画面が要ります。

最後に今日の変更と同じく commit・push して、Render が自動で本番を作り直すのを確かめます。

---

## 次に読むもの

- 前の日: [Day 23](./day23_Commentモデルとコメントのフォーム.md)
- 次の日: [Day 25](./day25_管理者のユーザー管理.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
