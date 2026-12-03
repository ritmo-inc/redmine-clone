# Day 24: コメントの投稿・編集・削除と、Render への公開

Day 23 で、データベースに `comments` の表とコメントのフォームを用意しました。ただ、コメントを付ける方法はまだ `flask shell` しかありません。タスクの詳細画面にも、コメントは 1 件も出ていません。

今日は前半で、タスクの詳細画面にコメント欄を作ります。書いた本人と管理者だけが、そのコメントを直したり消したりできます。後半では、ここまで作ったアプリを Render（作ったアプリをインターネット上で動かすサービス）に載せます。自分のパソコンを閉じていても、本番の URL を開けば誰でもアプリを使えるようになります。

## 今日のゴール

Day 24 を終えると、タスクの詳細画面の下にコメントが古い順に並び、入力欄から新しいコメントを投稿できるようになります。自分のコメントには「編集」と「削除」が出ます。ほかの人のコメントには出ません。さらに、`https://` で始まり `.onrender.com` で終わる本番の URL でアプリが開き、本番に登録したユーザーでログインできます。

![タスクの詳細画面の下に「コメント」の見出しがあり、hanako のコメント 2 件に編集と削除のリンク、その下に入力欄とコメント投稿のボタンが並ぶ](./screenshots/day24/comment-posted.png)

- [ ] `app/routes/comment.py` に投稿・編集・削除の 3 つのビュー関数を書く
- [ ] コメント編集画面のテンプレート `comment/edit.html` を書く
- [ ] タスクの詳細画面にコメントの一覧と投稿のフォームを足す
- [ ] `create_app` に `comment_bp` を登録する
- [ ] Render に本番の作り方を伝える `render.yaml` を書く
- [ ] 手元の `flask run` で、投稿・編集・削除と、taro からの見え方を確かめる
- [ ] commit・push し、Render の Blueprint で初めてのデプロイをして、本番の URL を開く

## なぜこれをやるのか

コメント欄は、タスクについての会話を残す場所です。「見出し案を書いた」「写真はこちらで用意する」のような書き込みが、タスクの説明とは別に積み重なります。

書き込みが残る場所には、守る決まりが要ります。taro が hanako のコメントを書き換えられたら、hanako が言っていないことを言ったことになります。決まりは Day 23 の `can_edit` と `can_delete` に書いてあります。今日はそれをビュー関数で使います。

公開を今日するのは、ここまでで「登録・ログイン・プロジェクト・タスク・コメント」がそろい、ほかの人に使ってもらえる形になったからです。Day 12 で PostgreSQL の URL を直す関数、Day 14 で gunicorn の設定、Day 18 で GitHub への push、Day 19 で本番の Cookie の設定を用意してきました。今日の `render.yaml` で、それらが 1 つにつながります。

```mermaid
flowchart LR
    A["手元のパソコン<br>git push"] --> B["GitHub の<br>redmine-clone"]
    B -->|render.yaml を読む| C["Render"]
    C --> D["web サービス<br>gunicorn でアプリを動かす"]
    C --> E["データベース<br>PostgreSQL"]
    D -->|DATABASE_URL| E
    F["ブラウザ"] -->|https://….onrender.com| D
```

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| Render へのデプロイ（`render.yaml`） | レンダー・デプロイ | デプロイは、書いたコードを本番のサーバーに置いて動かすこと。`render.yaml` に「部品の入れ方（buildCommand）」「起動のしかた（startCommand）」「本番で渡す値（envVars）」を書くと、Render がそのとおりにサーバーとデータベースを用意する | 料理教室に渡すレシピ。材料の買い方・下ごしらえ・火の通し方を紙に書いておけば、自分がいなくても同じ料理が出来上がる |

例えの「材料の買い方」が `buildCommand`、「火の通し方」が `startCommand` に当たります。レシピの紙が GitHub に置いてあるので、Render は push のたびに読み直せます。

コメントの側には新しい概念はありません。使うのは、入力の決まりを書くフォームクラス（Day 11）、HTML の命令を文字に直す自動エスケープ（Day 17）、作成・編集・削除のビュー（Day 18）です。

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

表の分は手を動かす時間です。Render の画面を読む時間と、エラーを直す時間に 20 分ほどを足して、全部で約 150 分を見込んでください。いつもより長い Day です。Step 4 の確認でコメント欄が出たところで、手元の作業は一区切りになります。そこで休んで、Step 5 から公開の作業を始めてもかまいません。

### Step 1: コメントのビューを書く（34分）

コメントを受け取って保存する関数・直す関数・消す関数の 3 つを、新しいファイル `app/routes/comment.py` に書きます。

| 関数 | URL | 受け付ける | すること |
|------|-----|-----------|---------|
| `add_comment` | `/comments/add` | POST | タスクの詳細画面から届いたコメントを保存する |
| `edit_comment` | `/comments/<番号>/edit` | GET・POST | 編集画面を出し、直した本文を保存する |
| `delete_comment` | `/comments/<番号>/delete` | POST | コメントを消す |

`app/routes` の中に `comment.py` を新しく作ります。

```text
app/
└── routes/
    ├── comment.py   ← 今日作る
    ├── main.py
    ├── project.py
    ├── task.py
    └── user.py
```

88 行あるので、5 つのコードに分けて書き足します。

#### Blueprint と、投稿の入口

```python
# filepath: app/routes/comment.py
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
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

        # アクセス権限チェック（タスク詳細と同じく、管理者かプロジェクトメンバー）
        if not (current_user.is_admin or task.project.is_member(current_user)):
            flash("❌ このタスクにコメントする権限がありません", "error")
            return redirect(url_for("task.detail", task_id=task.id))
```

`comment_bp` は、コメントの URL をまとめる Blueprint（Day 6 で作ったルートのまとまり）です。`url_prefix="/comments"` を付けたので、`/add` は `/comments/add` になります。

`methods=["POST"]` だけを受け付けるのは、投稿の画面がこの URL に無いからです。投稿のフォームはタスクの詳細画面に置き（Step 3）、送り先だけをここにします。画面を返す GET は要りません。

`CommentForm()` は Day 23 のフォームクラスです。作った時点で、送られてきた `task_id` と `content` を読み込みます。`validate_on_submit()` は「POST で届き、合言葉（`csrf_token`）が正しく、空でなく 1000 文字以内」のときだけ `True` を返します（Day 11）。

`db.get_or_404(Task, …)` は、見えない欄で届いたタスクの番号で行を探します。無い番号なら 404 の画面を出して、ここで終わります（Day 7）。

次の `if` が、今日のビューで大事な 1 行です。管理者か、タスクのプロジェクトのメンバーでなければ、保存せずに詳細画面へ戻します。タスクの詳細画面を見られる人と、コメントを書ける人をそろえています。

なぜ画面ではなくサーバーで確かめるのでしょうか。見えない欄の `task_id` の値は、ブラウザの開発者ツールで書き換えられるからです。taro が、自分の入っていないプロジェクトのタスクの番号に書き換えて送ることもできます。画面に何を出すかは、送られてくる中身を決めません。だから届いた側で毎回確かめます。

```mermaid
flowchart TD
    A["POST /comments/add"] --> B{"validate_on_submit()"}
    B -->|False| F["エラーを flash して戻す"]
    B -->|True| C["番号のタスクを探す<br>無ければ 404"]
    C --> D{"管理者か<br>プロジェクトのメンバーか"}
    D -->|いいえ| E["「権限がありません」<br>詳細画面へ"]
    D -->|はい| G["保存する（次のコード）"]
```

#### コメントを保存する

`add_comment` を置き換えて、権限の確かめの後ろに保存の行を足します。

```python
# filepath: app/routes/comment.py
# ◆ add_comment を置き換え
# ...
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

`# ◆ add_comment を置き換え` は「`add_comment` の関数を、このコードで置き換える」という印です。先頭の `# ...` は「ここまでの行はそのまま残す」という意味です。印の行と `# ...` の行は打ちません。1 つ目のコードの最後の `return redirect(…)` の行の下に、空行を 1 行あけて、`# コメントの作成` から始まる 11 行を足します。

字下げに気をつけてください。足す行は空白 8 つで、`if not (…)` の行と同じ深さです。空白 12 個にすると、権限が無いときにだけ動く行になり、コメントは保存されません。

`comment.user_id = current_user.id` で、書いた人はログイン中の人に決めます。書いた人の番号をフォームで受け取らないのは、受け取ると hanako の番号を入れて送るだけで hanako になりすませるからです。

保存した後は、詳細画面へ `redirect` します（Day 18 と同じ形）。POST の返事で画面を返すと、ブラウザの再読み込みで同じコメントがもう一度送られます。詳細画面へ移しておけば、再読み込みは詳細画面の GET になります。

#### 入力が足りなかったときに戻す

もう一度 `add_comment` を置き換えて、関数の最後に行を足します。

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

`flash("💬 …")` と、その下の `return` の 2 行は今ある行で、足す場所の目印です。その下に、空行を 1 行あけて、`# バリデーションエラーの場合` から始まる 11 行を足します。足す行の字下げは空白 4 つで、`if form.validate_on_submit():` と同じ深さです。

ここへ来るのは、`validate_on_submit()` が `False` だったときです。`form.errors` は「欄の名前 → エラーの文のリスト」の辞書です。

```text
{'content': ['コメントを入力してください']}
```

2 重の `for` で、すべての文を 1 つずつ赤い枠のお知らせ（`flash`）にします。投稿の画面はタスクの詳細画面なので、エラーもそこに出したいからです。

`request.form.get("task_id", type=int)` は、送られてきた `task_id` を数として読みます。数に直せなければ `None` です。読めたらそのタスクの詳細画面へ、読めなければタスクの一覧へ戻します。

#### 編集の入口

`add_comment` の関数の下に、2 行空けて足します。

```python
# filepath: app/routes/comment.py
# ◆ add_comment の後に追加
@comment_bp.route("/<int:comment_id>/edit", methods=["GET", "POST"])
@login_required
def edit_comment(comment_id):
    comment = db.get_or_404(Comment, comment_id)

    # 編集権限チェック
    if not comment.can_edit(current_user):
        abort(403)

    form = CommentEditForm(obj=comment)

    if form.validate_on_submit():
        comment.content = form.content.data
        db.session.commit()

        flash("コメントを更新しました！", "success")
        return redirect(url_for("task.detail", task_id=comment.task_id))

    return render_template("comment/edit.html", form=form, comment=comment)
```

`# ◆ add_comment の後に追加` は「`add_comment` の関数の下に、このコードを足す」という印です。

形は Day 18 のプロジェクトの `edit` と同じです。直してよい人でなければ、編集の画面を出さずに `abort(403)` で 403 の画面にします。GET では今の本文を入れた編集画面を出し、POST では直した本文を保存して詳細画面へ戻ります。`CommentEditForm(obj=comment)` の `obj=` は、入力欄の最初の値を `comment.content` から取る指定です。POST で届いたときは、届いた値のほうが優先されます。

GET と POST のどちらでも、最初に `comment.can_edit(current_user)` を確かめます。Day 23 で書いたメソッドで、書いた本人か管理者なら `True` です。

| 開いた人 | `can_edit` | 結果 |
|---------|-----------|------|
| コメントを書いた本人 | `True` | 編集画面が出る |
| 管理者 | `True` | 編集画面が出る |
| それ以外（taro など） | `False` | 403 の画面 |

Step 3 で、ほかの人のコメントには「編集」のリンクを出さないようにします。それでも、アドレスバーに `/comments/1/edit` と打てばこの関数に届きます。リンクを隠すことと、開くのを止めることは別の仕事です。止めるのはこの `if` です。

#### 削除の入口

`edit_comment` の関数の下に、2 行空けて足します。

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

削除は POST だけを受け付けます。GET で消せる URL にすると、リンクを開いただけで消えてしまいます。ブラウザが先読みのために開いた場合や、誰かが送ったリンクを開いた場合も消えます。データを変える操作は POST にし、フォームの合言葉（`csrf_token`。Day 11）を一緒に送らせます。合言葉の無い POST は、Day 12 でつないだ `CSRFProtect` がビュー関数より先に断ります。ほかのサイトに仕込まれたフォームからは、正しい合言葉を送れません。

`task_id = comment.task_id` を、消す前に取っておくのには理由があります。`db.session.delete(comment)` と `commit` の後は、そのコメントはデータベースから無くなっています。戻り先のタスクの番号を、先に控えておきます。

権限は `can_delete` で確かめます。Day 23 の表のとおり、書いた本人・タスクを作った人・管理者の 3 人に許します。

#### 確認方法

まだ `create_app` に `comment_bp` を登録していないので、画面からは使えません。ファイルが Python として読めるかを `flask shell` で確かめます。`poetry run flask shell` を打ち、`>>>` の後ろを打ちます。

```text
>>> from app.routes.comment import comment_bp
>>> comment_bp.name, comment_bp.url_prefix
('comment', '/comments')
>>> exit()
```

`comment` は Blueprint の名前で、`url_for('comment.add_comment')` のように URL を組み立てるときの頭に付きます。

#### 確認ポイント

- `from app.routes.comment import comment_bp` がエラーにならない
- `('comment', '/comments')` が返る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ImportError: cannot import name 'CommentEditForm' from 'app.forms.comment'` | Day 23 に書いたフォームのクラス名と綴りが違う | Day 23 のフォームのファイルを開き、`class CommentEditForm(AppForm):` の綴りになっているか確かめる |
| `IndentationError: unexpected indent` | `# ◆` の行か `# ...` の行まで打った | 印の行と `# ...` の行を消す |
| `NameError: name 'request' is not defined` | 1 行目の `from flask import …` に `request` が無い | 1 つ目のコードの 1 行目のとおり 7 つの名前を並べる |

### Step 2: コメント編集画面を書く（15分）

Step 1 の `edit_comment` が出す画面です。今の本文が入った入力欄と、「更新」のボタンと、詳細画面へ戻るリンクを並べます。

`app/templates` の中に `comment` のフォルダを作り、その中に `edit.html` を作ります。

```text
app/
└── templates/
    ├── comment/
    │   └── edit.html   ← 今日作る
    ├── project/
    └── task/
```

```html
{# filepath: app/templates/comment/edit.html #}
{% extends "base.html" %} {% block title %}コメント編集{% endblock %}
{% block content %}
<div class="page">
  <h1 class="page-title mb-2">コメント編集</h1>
  <p class="text-muted">
    投稿者: {{ comment.user.name }} ／ 投稿日時: {{ comment.created_at.strftime('%Y/%m/%d %H:%M') }}
  </p>
  <form method="POST" class="form-card">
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

1 行目の `{# filepath: … #}` は書き込み先の印で、打ちません。

| 行 | 意味 |
|----|------|
| `comment.user.name` | Day 23 の `relationship` で、コメントから書いた人をたどった名前 |
| `strftime('%Y/%m/%d %H:%M')` | 日時を `2026/11/01 00:44` の形の文字にする。投稿日時は Day 19 のタスクの作成日時と同じく世界標準時（UTC）で入るので、日本の時刻より 9 時間前に出る |
| `<form method="POST">` | `action` を書かないフォームは、今開いている URL（`/comments/<番号>/edit`）へ送る |
| `form.hidden_tag()` | フォームクラスの見えない欄（ここでは合言葉の `csrf_token`）をまとめて書き出す |
| `form.content(…)` | 本文の `<textarea>`。`obj=comment` のおかげで、今の本文が入って開く |
| `form.content.errors` | 送った本文が空や 1000 文字超えだったときのエラーの文 |

送り先を書かないのは、GET で開いた URL と保存の URL が同じ `edit_comment` だからです。

「キャンセル」はボタンではなくリンクです。Day 23 の `CommentEditForm` には `cancel` のボタンもありますが、この画面では書き出しません。リンクなら何も送らずに詳細画面を開くので、保存の処理は動きません。

#### 確認方法

編集画面を開けるのは Step 4 の後です。ここではテンプレートの文法だけを確かめます。`poetry run flask shell` で打ちます。

```text
>>> t = app.jinja_env.get_template("comment/edit.html")
>>> t.name
'comment/edit.html'
>>> exit()
```

`get_template` はテンプレートを読み込んで、文法を確かめます（Day 17）。`{% endblock %}` が足りないと、ここで `TemplateSyntaxError` が出ます。

#### 確認ポイント

- `t.name` が `'comment/edit.html'` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateNotFound: comment/edit.html` | フォルダの名前が `comments` になっている。または `templates` の外に作った | VS Code の一覧で `app/templates/comment/edit.html` の場所と名前を見直す |
| `jinja2.exceptions.TemplateSyntaxError: Unexpected end of template.` で始まる文 | 最後の `{% endblock %}` か `{% endfor %}` が無い | コードの最後の行と、`{% for error … %}` の 2 行下を見比べる |

### Step 3: タスク詳細にコメント欄を足す（18分）

タスクの詳細画面の下に、コメントの一覧と投稿のフォームを足します。`app/templates/task/detail.html` の表の `</table>` の下に入ります。

詳細のビュー関数（Day 19）は、`comments` という名前でコメントを古い順に並べたリストを渡しています。Day 23 で Task に `comments` を足したので、今日からはリストに中身が入ります。

#### コメントの一覧

`{% for comment in comments %}` から `{% endfor %}` までは 1 つのまとまりです。編集・削除のボタンが 2 つに分かれたので 27 行とほかのブロックより長めですが、途中で切らずに載せています。

<!-- code-block-length-exception: complete-copy-unit -->
```html
{# filepath: app/templates/task/detail.html #}
{# ◆ block content を置き換え #}
{# ... #}
  </table>

  <h2 class="section-title">コメント</h2>
  {% for comment in comments %}
  <div class="comment d-block">
    <strong class="comment-author"><span class="user-avatar avatar-sm">{{ comment.user.name[0] }}</span>{{ comment.user.name }}</strong>
    <small class="text-muted">{{ comment.created_at.strftime('%Y-%m-%d %H:%M') }}</small>
    {% if comment.can_edit(current_user) %}
    <a href="{{ url_for('comment.edit_comment', comment_id=comment.id) }}" class="btn btn-link btn-sm">編集</a>
    {% endif %}
    {% if comment.can_delete(current_user) %}
    <form method="post" action="{{ url_for('comment.delete_comment', comment_id=comment.id) }}" class="d-inline"
      onsubmit="return confirm('本当にこのコメントを削除しますか？')">
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />
      <button type="submit" class="btn btn-link btn-sm text-danger">削除</button>
    </form>
    {% endif %}
    <div class="comment-body mt-1">{{ comment.content|nl2br }}</div>
  </div>
  {% else %}
  <p class="text-muted">まだコメントはありません。</p>
  {% endfor %}
</div>
{# ... #}
```

`{# ◆ block content を置き換え #}` は「`{% block content %}` から `{% endblock %}` までを、このコードで置き換える」という印です。前後の `{# ... #}` は「ここは今の行のまま」です。`</table>` と `</div>` の 2 行は今ある行で、足す場所の目印です。その間に、空行と `<h2 …>コメント</h2>` から `{% endfor %}` までの 20 行を差し込みます。

`{% for … %}` から `{% else %}` までが、コメント 1 件ごとに繰り返す部分です。

コメント 1 件の見た目は `tokens.css` の class で付けます。

| class | 見た目 |
|------|------|
| `comment d-block` | 1 件ごとに角の丸い白いカードで囲み、カードの間を少し空ける。`d-block` で中身を上から下へ並べる |
| `comment-author` | 書いた人の名前を太くする。前の丸は Day 22 と同じ `user-avatar avatar-sm` |
| `comment-body` | 本文を濃い字で、行の間を広めに出す。改行は `nl2br` が `<br>` に変えたものが出る |

投稿のフォームに付けた `form-card mt-3` は、入力欄とボタンを白い面で囲み、上に少し間を空けます。`{% for %}` の中の `{% else %}` は、リストが空のときだけ出す部分です。コメントが 1 件も無いタスクでは「まだコメントはありません。」が出ます。

`{% if comment.can_edit(current_user) %}` と `{% if comment.can_delete(current_user) %}` で、「編集」と「削除」を出す人を決めます。テンプレートからモデルのメソッドをそのまま呼んでいるので、条件はビュー関数が確かめるのと一字も違いません。`can_edit` は書いた本人と管理者、`can_delete` はそれにタスクを作った人を足した 3 人です。

| 見ている人 | 自分のコメント | ほかの人のコメント |
|-----------|--------------|------------------|
| 一般のユーザー | 編集・削除が出る | 何も出ない |
| タスクを作った人 | 編集・削除が出る | 削除だけ出る |
| 管理者 | 編集・削除が出る | 編集・削除が出る |

タスクを作った人には、ほかの人のコメントにも「削除」が出ます。自分のタスクの欄は自分で片付けられるようにするためです。`can_edit` にタスクを作った人はいないので、「編集」は出ません。

この `if` は見せ方を決めるだけです。Step 1 で書いたとおり、送られた操作を止めるのはビュー関数の `can_edit` と `can_delete` です。テンプレートが同じメソッドを呼ぶので、見せる側と止める側がずれることはありません。

削除のフォームは、Day 22 のメンバーを外すボタンと同じ作りです。`onsubmit="return confirm(…)"` で確かめの小窓を出し、「キャンセル」なら送りません。`csrf_token()` は合言葉を書き出す関数で、フォームクラスを使わないボタンだけのフォームで使います。

#### 本文を nl2br で出す

本文は `{{ comment.content|nl2br }}` の形で出します。`nl2br` は Day 17 に作ったフィルターで、2 つのことをします。

```mermaid
flowchart LR
    A["1行目です<br>（改行）<br>2行目に &lt;b&gt;太字&lt;/b&gt;"] -->|"1. escape"| B["&amp;lt;b&amp;gt; のように<br>無害な文字に直す"]
    B -->|"2. 改行を &lt;br&gt; に"| C["画面では 2 行に分かれ<br>&lt;b&gt; は文字のまま出る"]
```

コメントは、ログインした人なら誰でも書けます。本文に `<script>` のような HTML の命令を書かれても、ほかの人の画面では動かない作りにします（Day 17 の XSS）。`nl2br` は先に `<` を `&lt;` に直し、その後で改行を `<br>` にします。順番が逆だと、利用者が書いた `<` まで HTML として残ってしまいます。

`nl2br` を付けずに `{{ comment.content }}` と書くと、Jinja の自動エスケープで `<` は直ります。ただ改行は HTML では空白 1 つの扱いなので、2 行に書いたコメントが 1 行につながって出ます。

#### 投稿のフォーム

もう一度 `block content` を置き換えて、一覧の下にフォームを足します。

```html
{# filepath: app/templates/task/detail.html #}
{# ◆ block content を置き換え #}
{# ... #}
  {% endfor %}

  <form action="{{ url_for('comment.add_comment') }}" method="post" class="form-card mt-3">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />
    <input type="hidden" name="task_id" value="{{ task.id }}" />
    <textarea name="content" class="form-control mb-2" rows="3" placeholder="コメントを入力..." required></textarea>
    <button type="submit" class="btn btn-primary">コメント投稿</button>
  </form>
</div>
{# ... #}
```

`{% endfor %}` と `</div>` の 2 行は今ある行です。その間に、空行と `<form …>` から `</form>` までの 6 行を差し込みます。

このフォームは、Step 1 の `CommentForm` のクラスで書き出さず、HTML を直接書いています。それでも `CommentForm` で読めるのは、欄の `name` がクラスの欄の名前とそろっているからです。

| HTML の欄 | `CommentForm` の欄 | 入る値 |
|-----------|------------------|--------|
| `name="csrf_token"` | `csrf_token`（`AppForm` の親の `FlaskForm` が持つ） | 合言葉 |
| `name="task_id"` | `task_id`（`HiddenField`） | このタスクの番号 |
| `name="content"` | `content`（`TextAreaField`） | 打った本文 |

`required` は、空のまま「コメント投稿」を押すとブラウザが止める印です。ただし空白だけを打つと、ブラウザは通します。そのときは `CommentForm` の `DataRequired` が断ります。ブラウザの確かめは打ち間違いを早く知らせるためのもので、守りはサーバーの確かめです。

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant F as Flask（comment_bp）
    participant D as データベース
    B->>F: POST /comments/add（csrf_token・task_id・content）
    F->>F: validate_on_submit・権限の確かめ
    F->>D: INSERT INTO comments
    F-->>B: 302 /tasks/1/ へ
    B->>F: GET /tasks/1/
    F->>D: task.comments を読む
    F-->>B: コメント欄のある詳細画面
```

#### 確認方法

`poetry run flask run --debug` で起動し、はなこ（`hanako@example.com`）でログインして、ナビの「タスク」から `11月号の原稿を書く` を開きます。まだ `comment_bp` を登録していないので、画面はエラーになります。

```text
werkzeug.routing.exceptions.BuildError: Could not build url for endpoint 'comment.edit_comment' with values ['comment_id']. Did you mean 'project.edit' instead?
```

今の時点では、これが正しい結果です。`url_for('comment.edit_comment', …)` は「`comment` の Blueprint の `edit_comment` の URL を作って」という意味です。`create_app` がまだ `comment_bp` を知らないので、URL を作れずに止まりました。Day 23 で作ったコメントが 1 件あるので、一覧の中の「編集」のリンクで先に止まります。コメントが 1 件も無いタスクでは、`'comment.add_comment'` の名前で同じエラーが出ます。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- 詳細画面が `BuildError` になり、`'comment.edit_comment'` か `'comment.add_comment'` の名前が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateSyntaxError: Encountered unknown tag 'endblock'. Jinja was looking for the following tags: 'endfor' or 'else'.` | `{% endfor %}` を消した、または打っていない | 1 つ目のコードの `{% else %}` の 2 行下に `{% endfor %}` を戻す |
| `BuildError` の名前が `'comment.edit_coment'` のように綴りが違う | `url_for` の中の関数の名前を打ち間違えた | Step 1 の関数の名前（`edit_comment`・`delete_comment`・`add_comment`）と見比べる |

### Step 4: comment_bp を登録する（9分）

Step 3 のエラーを消すために、`create_app` に `comment_bp` を登録します。Day 19 で `task_bp` を足したときと同じ 2 か所に、1 行ずつ足します。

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

足すのは 3 行です。

| どこに | 足す行 |
|-------|-------|
| `format_time` のフィルターの最後の `return f"…"` と `from app.routes.main …` の間 | 空行と `from app.routes.comment import comment_bp` |
| `app.register_blueprint(user_bp)` と `app.register_blueprint(project_bp)` の間 | `app.register_blueprint(comment_bp)` |

ほかの行はそのままです。import の行は名前の ABC 順（comment → main → project → task → user）に並べます。

`register_blueprint` を呼ぶと、`comment_bp` の 3 つの URL がアプリに加わります。`url_for('comment.add_comment')` も、ここで初めて `/comments/add` を返せるようになります。

#### 確認方法

アプリが知っている URL の一覧を出す命令 `flask routes` を打ちます。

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

先頭の 3 行に `comment.` で始まる行が並べば、登録できています。続きにはプロジェクト・タスク・ユーザーの行が並びます。`Methods` の列で、投稿と削除は `POST` だけだと分かります。

続けて `poetry run flask run --debug` で起動し、`11月号の原稿を書く` の詳細画面を開き直します。説明のカードの下に「コメント」の見出しが出て、Day 23 に `flask shell` で作った `見出し案を3つ書きました` が並びます。自分のコメントなので「編集」と「削除」も出ます。その下に入力欄と「コメント投稿」のボタンが出ます。ここで手元の作業は一区切りです。Ctrl+C で止めます。

#### 確認ポイント

- `flask routes` に `comment.add_comment`・`comment.edit_comment`・`comment.delete_comment` の 3 行が出る
- 詳細画面に「コメント」の見出しと、Day 23 のコメントが出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| 詳細画面が `BuildError` のまま | `app.register_blueprint(comment_bp)` の行が無い。またはファイルを保存していない | 保存して起動し直す。Ctrl+C で止めてから `poetry run flask run --debug` を打ち直す |
| `NameError: name 'comment_bp' is not defined` | `register_blueprint` の行だけ足して、`from app.routes.comment import comment_bp` の行が無い | `from app.routes.main …` の行の上に import の行を足す |
| `ValueError: The name 'comment' is already registered for this blueprint.` で始まる文 | `register_blueprint(comment_bp)` の行を 2 回書いた | 2 行のうち 1 行を消す |

### Step 5: render.yaml を書く（branch は main）（24分）

ここから公開の準備です。Render に「どうやって部品を入れ、どうやって起動するか」を伝えるファイル `render.yaml` を書きます。

Render は Blueprint（`render.yaml` を読んで、サーバーとデータベースをまとめて用意する仕組み）で、このファイルを読みます。

Day 6 から使ってきた Flask の Blueprint（`comment_bp` のような、ルートのまとまり）とは、名前が同じだけの別の物です。この Day の後半で「Blueprint」と書いたら、Render の仕組みのほうを指します。

置き場所は `config.py` や `gunicorn.conf.py` と同じ、`redmine-clone` のいちばん上です。VS Code の左の一覧で `redmine-clone` の何も無いところを右クリックし、`New File...` を選んで `render.yaml` と打ちます。

```text
redmine-clone/
├── app/
├── config.py
├── gunicorn.conf.py
├── pyproject.toml
└── render.yaml   ← 今日作る
```

#### YAML の書き方

`render.yaml` は YAML（ヤムル）という書き方のファイルです。Python ではありません。最初に 3 つの決まりだけ覚えます。

| 書き方 | 意味 | 例 |
|--------|------|-----|
| `名前: 値` | 名前に値を結び付ける | `name: redmine-clone` |
| 字下げ（空白 2 つずつ） | 上の行の中身であることを表す | `envVars:` の下の行は envVars の中身 |
| `- ` で始まる行 | リストの 1 つ分 | `- key: PYTHON_VERSION` で 1 つの環境変数 |

字下げは空白で打ちます。Tab キーで字下げすると、Render がファイルを読めません。`#` から行の終わりまではコメント（読む人へのメモ）で、Render は読みません。

#### web サービスの作り方

40 行あるので、2 つのコードに分けて書きます。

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

1 行目の `# filepath: render.yaml` は書き込み先の印で、打ちません。

`#` で始まるコメントの行には、まだ説明していない言葉が 4 つ出てきます。コメントは Render が読まないので、意味が分からなくても写したとおりに打てば動きます。

| コメントの言葉 | 意味 |
|------|------|
| ランタイム | Render が用意する、Python などが入った実行の環境。`runtime: python` の行で選ぶ |
| ビルドログ | Render が buildCommand を流したときの出力の記録。Step 7 で Render の画面で読む |
| tracked | Git が記録している（GitHub にも送っている）ファイル。`poetry.toml` は記録に入っている |
| ヘルスチェック | サーバーが返事をできるかを、外から決まった URL で確かめること。startCommand の節で取り上げる |

`services:` の下が、Render に作らせる web サービス（ブラウザからのリクエストを受けて画面を返すサーバー）です。

| 名前 | 値 | 意味 |
|------|-----|------|
| `type` | `web` | ブラウザから開ける web サービスを作る |
| `name` | `redmine-clone` | Render の画面でサービスを見分ける名前 |
| `runtime` | `python` | Python が入ったサーバーを使う |
| `plan` | `free` | 料金のかからない plan で作る。使える範囲に制限がある（下で説明する） |
| `branch` | `main` | GitHub のどのブランチのコードを使うか |

free の plan で何がどこまで使えるかは、Render の料金の案内のページ（Pricing）と、説明書（Docs）の free の plan を説明したページに書いてあります。中身は Render の都合で変わるので、この教材には写しません。ファイルの下のほうの `databases:` の `plan: free` も同じで、無料のデータベースには、使える量の制限や、一定の期間で使えなくなる期限が付くことがあります。

Render の画面で、有料の plan へ切り替えるように求められたり、支払いの情報を入れるように求められたりしても、お金を払う必要はありません。そこで本番の作業を止めて、Step 7 の「本番に載せられないときの進め方」のとおり、手元で続けます。Day 25 から Day 30 の機能は、どれも手元の `flask run` で作って確かめられます。

`main` は、Day 18 に GitHub へ送ったブランチの名前です。手元の `git status` の 1 行目が `On branch main` なら、このままで合っています。違うブランチの名前を書くと、push しても Render はそのコードを使いません。

#### buildCommand: 部品を入れる

`buildCommand` は、新しいコードを受け取ったときに 1 回だけ流す命令です。`|` は「次の行から、字下げの続く行を 1 行ずつの命令として並べる」という YAML の書き方です。3 つの命令が上から順に動きます。

| 命令 | すること |
|------|---------|
| `poetry --version` | 使う Poetry の版をログに出す。ログを読むときの手がかりになる |
| `poetry install --only main --no-interaction` | `pyproject.toml` の部品を入れる。`--only main` は pytest などの開発用の部品を入れない指定。`--no-interaction` は途中で質問を出さない指定 |
| `mkdir -p instance logs uploads` | 3 つのフォルダを作る。`instance` は `create_app` も作る。`logs` と `uploads` は今のアプリでは使っていない |

`logs` と `uploads` を使わないのに作るのは、この教材のアプリの元になった版の buildCommand にこの行があり、そのまま残しているからです。空のフォルダが 2 つ増えるだけで、アプリの動きは変わりません。写すコードと 1 字ずつ見比べやすいように、この行もそのまま打ちます。

コメントの「build では DB に触れない」は、buildCommand でデータベースを使わないという決め事です。表を作る命令は次の startCommand に置きます。

#### startCommand: 表を作ってから起動する

`startCommand` は、サーバーを起動するたびに流す命令です。`&&` で 2 つの命令をつないでいます。

```mermaid
flowchart LR
    A["flask db upgrade"] -->|成功| B["gunicorn -c gunicorn.conf.py<br>&quot;app:create_app()&quot;"]
    A -->|失敗| C["gunicorn は起動しない"]
    B --> D["リクエストを受け付ける"]
```

`&&` は「左の命令が成功したときだけ、右の命令を動かす」という印です。

左の `flask db upgrade` は、Day 9 から使ってきた命令です。`migrations/versions` の記録を本番のデータベースに当てて、表を最新の形にします。初めてのデプロイでは、空のデータベースに Day 9・14・15・16・23 の 5 本の記録が順に当たり、すべての表ができます。2 回目からは、まだ当てていない記録だけが当たります。新しい記録が無ければ、何もせずに次へ進みます。

右の `gunicorn` は Day 14 で手元で起動した本番用のサーバーです。`-c gunicorn.conf.py` で Day 14 の設定ファイルを読みます。そこに書いた `bind` の `PORT` で、Render が渡すポートで待ち受けます。

表の作成を build ではなく起動の前に置いた理由が、コメントに書いてあります。Render には起動の前に 1 回だけ流す `preDeployCommand` という欄もあります。ただ、Render の説明書では有料の plan だけで使えるとされています。そこで、どの plan でも流れる startCommand の先頭に置きました。

コメントの後半の「ヘルスチェックが通らないので切り替わらない」は、今日のファイルには当てはまりません。Render にヘルスチェックの URL を伝えるには、`render.yaml` に `healthCheckPath` という行を書きます。このコメントは、その行がある形のファイルに合わせて書かれたものです。あなたの `render.yaml` にはこの行が無く、この教材の後の Day でも足しません。コメントのうち大事なのは前半です。`upgrade` が失敗すれば gunicorn は起動しないので、表がそろっていないアプリがリクエストを受け付けることはありません。

#### Python と Poetry の版

`envVars` は、本番のサーバーに渡す環境変数（Day 5 で見た、パソコンやサーバーが持つ名前つきの値）の一覧です。`- key:` で始まる 1 つ分が、1 つの環境変数です。

| `key` | `value` | 意味 |
|-------|---------|------|
| `PYTHON_VERSION` | `3.14.6` | Render で使う Python の版。`pyproject.toml` の `python = ">=3.14,<3.15"` に合わせる。Render は `3.14` ではなく、最後の数まで書いた版を求める |
| `POETRY_VERSION` | `2.5.1` | Render の Python に入っている Poetry の版を選ぶ。`poetry.lock` を作った版と合わせる |
| `POETRY_VIRTUALENVS_CREATE` | `"false"` | 部品を `.venv` に入れず、Render が起動に使う Python へ直接入れる |

手元の `poetry.toml` は、部品を `redmine-clone/.venv` に入れる設定です。手元では `poetry run` を付けると `.venv` の Python が動くので、それで困りません。本番の startCommand には `poetry run` がありません。部品を `.venv` に入れると、起動に使う Python から部品が見つからないおそれがあります。環境変数は `poetry.toml` より強く効くので、本番だけ `.venv` を作らない設定にできます。

`"false"` を `"` で囲んだのは、YAML が囲まない `false` を「正しくない」を表す値として読むからです。環境変数は文字なので、`false` という文字のまま渡します。

#### データベースと秘密の値

`render.yaml` に残りの 16 行を足します。

```yaml
# filepath: render.yaml
# ◆ ファイルを書き換え（... の行は残す）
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

`# ◆ ファイルを書き換え（... の行は残す）` は「`# ...` の行はそのまま残して、あとの行をこのコードのとおりにする」という印です。`# ...` は「ここまでの行はそのまま」です。`value: "false"` の行は今ある行で、足す場所の目印です。その下に `- key: DATABASE_URL` から最後の `ipAllowList: []` までを足します。

`databases:` は、Render に作らせるデータベースです。行の頭に空白を入れず、`services:` と同じ深さで書きます。

| 名前 | 値 | 意味 |
|------|-----|------|
| `name` | `redmine-db` | データベースの名前。上の `fromDatabase` の `name` と同じ名前にする |
| `plan` | `free` | 料金のかからない plan で作る |
| `ipAllowList` | `[]` | Render の外から直接つなげる相手の一覧。空のリストにして、外からの接続を許さない。アプリは Render の中からつなぐ |

残りの環境変数は次のとおりです。

| `key` | 書き方 | 意味 |
|-------|-------|------|
| `DATABASE_URL` | `fromDatabase` | `redmine-db` に接続する URL（`property: connectionString`）を、Render が入れる |
| `SECRET_KEY` | `generateValue: true` | Render が乱数の値を作って入れる |
| `FLASK_APP` | `"app"` | `flask` の命令が動かすアプリ。手元の `.env` の `FLASK_APP=app` と同じ値 |
| `FLASK_ENV` | `"production"` | 本番の印の名前。今の Flask（3.1）はこの名前を読まないので、動きは変わらない |

`DATABASE_URL` には、データベースのパスワードを含む URL が入ります。この値を `render.yaml` に直接書くと、GitHub に送られてしまいます。`fromDatabase` なら、Render が自分で作ったデータベースの URL を、自分で入れます。届いた `postgresql://…` の URL は、Day 12 の `normalize_database_url` が `postgresql+psycopg://…` に書き換えます。

`SECRET_KEY` も同じ理由です。Day 5 で、鍵の値は記録に入れないと決めました。`generateValue: true` にすると、値はファイルと GitHub のどちらにも残りません。

`FLASK_APP` が要るのは、`.env` が GitHub に送られていないからです（Day 18 で、`.gitignore` が外したのを見ました）。手元で `.env` に書いていた値のうち、本番で要るものはここで渡します。

`autoDeploy: true` は、`main` に push があるたびに Render が新しいコードでデプロイし直す指定です。Day 25 からは、push するだけで本番が新しくなります。

本番で守ることも、これで最後の 1 つがそろいます。

| 本番で守ること | 本番でどうなるか |
|---------------|----------------|
| デバッグを切る | startCommand は `--debug` を付けない gunicorn |
| `SECRET_KEY` を環境変数で渡す | `generateValue` で Render が作る |
| Cookie を HTTPS だけで送る | `--debug` が無いので Day 19 の `SESSION_COOKIE_SECURE` が `True`。本番の URL は `https://` |
| データベースを PostgreSQL にする | `fromDatabase` の `DATABASE_URL` |

#### 確認方法（macOS・Linux）: startCommand を手元で流す

Render の上で流れるのと同じ命令を、手元で流してみます。手元では `poetry run` を付けます。

```text
poetry run flask db upgrade && poetry run gunicorn -c gunicorn.conf.py "app:create_app()"
```

```text
INFO  [alembic.runtime.migration] Context impl SQLiteImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
[2026-11-01 00:45:11 +0000] [23726] [INFO] Starting gunicorn 21.2.0
[2026-11-01 00:45:11 +0000] [23726] [INFO] Listening at: http://0.0.0.0:8000 (23726)
[2026-11-01 00:45:11 +0000] [23726] [INFO] Using worker: sync
[2026-11-01 00:45:11 +0000] [23740] [INFO] Booting worker with pid: 23740
[2026-11-01 00:45:11 +0000] [23741] [INFO] Booting worker with pid: 23741
```

上の 2 行が `flask db upgrade` の出力です。手元の `instance/site.db` には、Day 23 までの記録がすべて当たっています。だから `Running upgrade` の行は出ません。`upgrade` が成功したので、`&&` の右の gunicorn が起動しました。`Booting worker` が 2 行なのは、Day 14 の `workers = 2` のとおりです。

ブラウザで `http://127.0.0.1:8000/login` を開くとログイン画面が出ます。確かめたら Ctrl+C で止めます。日時と番号はあなたの画面と違います。

#### 確認方法（Windows）

Windows では gunicorn が起動しません（Day 14 の `No module named 'fcntl'`）。Render のサーバーは Linux なので、本番では動きます。代わりに、書いたファイルが次の表の形になっているかを 1 つずつ確かめます。

| 見るところ | 正しい形 |
|-----------|---------|
| 1 行目と `databases:` の行 | 行の頭に空白が無い |
| `- type: web` と `- name: redmine-db` | 空白 2 つの後ろに `- ` |
| `envVars:` の下の `- key:` | 空白 6 つの後ろに `- ` |
| `branch:` の行 | `branch: main` |
| 字下げ | Tab を使わず、すべて空白 |

#### 確認ポイント

- macOS・Linux: `Listening at: http://0.0.0.0:8000` と `Booting worker` が 2 行出る
- `render.yaml` が `config.py` と同じ場所にあり、`branch: main` の行がある

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `Poetry could not find a pyproject.toml file in` で始まる文 | `redmine-clone` の外でターミナルを開いた | `cd` で `redmine-clone` に入ってから打ち直す |
| `[ERROR] Connection in use: ('0.0.0.0', 8000)` が 1 秒ごとに出る | 前に起動した gunicorn が止まっていない | 前の gunicorn のターミナルで Ctrl+C を押してから打ち直す |
| `ModuleNotFoundError: No module named 'fcntl'` | Windows で gunicorn を起動した | 正しい動きです。Windows の確認方法の表で見比べて先へ進む |
| `ParserError` のあとに `トークン '&&' は、現時点では有効なステートメント区切りではありません` を含む文（Windows の PowerShell） | `&&` でつないだ確認の命令を Windows で打った。PowerShell は `&&` を読めない | Windows では gunicorn が動かないのでこの確認は打たない。「確認方法（Windows）」の表で見比べて進める |

### Step 6: flask run で画面を開いて確かめる（10分）

公開の前に、手元でコメントの投稿・編集・削除を通して確かめます。hanako（自分のユーザー）と taro の 2 人で、見え方の違いも見ます。

```text
poetry run flask run --debug
```

```text
 * Serving Flask app 'app'
 * Debug mode: on
WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on http://127.0.0.1:5000
Press CTRL+C to quit
```

#### hanako で投稿する

自分のユーザー（はなこ、`hanako@example.com`）でログインし、`11月号の原稿を書く` の詳細画面を開きます。Day 23 の最後のままなら、もうはなこでログインしています。ナビの右端が `taro` なら「ログアウト」を押してから、はなこでログインし直します。入力欄に次の 2 行を打ち、「コメント投稿」を押します。1 行目の後で Enter を押して改行します。

```text
1行目です
2行目に <b>太字</b> と書きました
```

上に緑の枠で `💬 コメントを投稿しました！` が出て、一覧の 2 件目に新しいコメントが増えます（今日のゴールの画像）。本文は 2 行に分かれて出ます。2 行目の `<b>太字</b>` は太字にならず、`<b>` の文字がそのまま見えます。`nl2br` が、改行を `<br>` にし、`<` を無害な文字に直したからです。

ターミナルには次の 2 行が増えます。

```text
127.0.0.1 - - [01/Nov/2026 00:44:27] "POST /comments/add HTTP/1.1" 302 -
127.0.0.1 - - [01/Nov/2026 00:44:27] "GET /tasks/1/ HTTP/1.1" 200 -
```

POST の `302` は、`add_comment` が保存した後に詳細画面へ送り返した印です。続く GET で、詳細画面を開き直しています。日時はあなたの画面と違います。

続けて、入力欄に空白だけを打って「コメント投稿」を押します。赤い枠で `❌ コメントを入力してください` が出て、コメントは増えません。ブラウザの `required` は空白を文字として通しましたが、`DataRequired` が断りました。

#### 編集と削除

2 件目のコメントの「編集」を押します。「コメント編集」の見出しの下に、投稿者と投稿日時、今の本文が入った入力欄が出ます。

![コメント編集の画面。投稿者 hanako と投稿日時の下に、2 行の本文が入った入力欄と、更新とキャンセルのボタンが並ぶ](./screenshots/day24/comment-edit.png)

入力欄の中では `<b>` もそのままの文字で見えます。2 行目を `2行目を直しました` に書き換えて「更新」を押します。詳細画面に戻り、`コメントを更新しました！` が出て、本文が直っています。

次に、同じコメントの「削除」を押します。「本当にこのコメントを削除しますか？」の小窓で「OK」を押すと、`🗑️ コメントを削除しました` が出て、コメントが一覧から消えます。

アドレスバーに `http://127.0.0.1:5000/comments/1/delete` と打って開くと、次の画面が出ます。`1` は残っているコメントの番号です。番号は、そのコメントの「編集」のリンク先に出ている `/comments/<番号>/edit` の数字で確かめられます。ほかの番号だったときはその数字に置き換えます。

```text
Method Not Allowed
The method is not allowed for the requested URL.
```

アドレスバーで開くのは GET です。削除の URL は POST しか受け付けないので、Flask が 405 で断りました。コメント 1 は消えていません。

#### taro から見る

右上の「ログアウト」を押し、taro でログインし直します（taro は Day 22 で`社内ポータルの改修（第2期）`のメンバーにしました）。同じタスクの詳細画面を開きます。

| コメント | taro の画面 |
|---------|-----------|
| hanako の `見出し案を3つ書きました` | 本文だけが出る。「編集」「削除」は出ない |
| taro がこれから書くコメント | 「編集」「削除」が出る |

入力欄に `表紙の写真はこちらで用意します` と打って投稿します。taro のコメントには「編集」と「削除」が出ます。

アドレスバーに `http://127.0.0.1:5000/comments/1/edit` と打って、hanako のコメントの編集画面を開こうとします。`1` は hanako のコメントの番号です。taro の画面にはリンクが出ないので、ログアウトする前に hanako の画面で「編集」のリンク先を見て確かめておきます。ほかの番号だったときはその数字に置き換えます。編集画面の代わりに「403 アクセスできません」の画面が出ます。リンクが無くても、`edit_comment` の `can_edit` が止めました。

![taro が hanako のコメントの編集画面を開こうとして、403 アクセスできませんの画面が出た様子](./screenshots/day24/comment-denied.png)

```text
127.0.0.1 - - [01/Nov/2026 00:44:27] "GET /comments/1/edit HTTP/1.1" 403 -
```

最後にログアウトして、hanako でログインし直します。taro のコメントには「削除」だけが出て、「編集」は出ません。hanako はこのタスクを作った人なので消すことはできます。直せるのは書いた本人と管理者だけです（Step 3 の表）。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- 2 行で打ったコメントが 2 行で出て、`<b>` が文字のまま見える
- 空白だけの投稿で、赤い枠の「コメントを入力してください」が出る
- 編集で本文が直り、削除で一覧から消える
- taro の画面では hanako のコメントに「編集」「削除」が出ず、`/comments/1/edit` を開くと 403 の画面が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| 投稿しても何も増えず、お知らせも出ない | 投稿のフォームの `name="content"` の綴りが違い、`CommentForm` が本文を読めていない | Step 3 の 2 つ目のコードの `<textarea name="content" …>` と見比べる |
| `400 Bad Request` と `The CSRF token is missing.` の画面 | 投稿か削除のフォームに `<input type="hidden" name="csrf_token" …>` が無い | Step 3 のコードのとおり、`<form …>` のすぐ下に合言葉の欄を足す |
| 2 行で打ったコメントが 1 行につながって出る | `{{ comment.content\|nl2br }}` の `\|nl2br` が無い | Step 3 の 1 つ目のコードの `<div class="comment-body mt-1">{{ comment.content\|nl2br }}</div>` と見比べる |
| taro で hanako のコメントに「編集」が出る | Step 3 の `{% if comment.can_edit(current_user) %}` が別の条件になっている。または taro が管理者 | Step 3 の 1 つ目のコードの `{% if comment.can_edit(current_user) %}` の行と見比べる |
| taro で詳細画面を開くと「403 アクセスできません」 | taro が`社内ポータルの改修（第2期）`のメンバーでない | hanako でログインし、そのプロジェクトのメンバー画面で taro を足す（Day 22） |

### Step 7: commit・push し、Render の Blueprint で初回デプロイして本番の URL を開く（20分）

今日の変更を記録して GitHub に送り、Render で初めてのデプロイをします。

#### commit と push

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

書き足した 2 つのファイルが `modified`、新しく作った 3 つが `Untracked files` に並びます。`app/templates/comment/` はフォルダごと新しいので、中の `edit.html` はフォルダの名前で出ます。`render.yaml` が並んでいることを確かめてください。Render は GitHub にあるファイルしか読めません。

```text
git add .
git commit -m "コメントの投稿・編集・削除と render.yaml"
git push
```

```text
[main 1063b65] コメントの投稿・編集・削除と render.yaml
 5 files changed, 177 insertions(+)
 create mode 100644 app/routes/comment.py
 create mode 100644 app/templates/comment/edit.html
 create mode 100644 render.yaml
To https://github.com/<ユーザー名>/redmine-clone.git
   47595cf..1063b65  main -> main
```

`[main` の後ろの 7 文字と `..` の前後の文字は、あなたの画面では違う文字になります。GitHub のリポジトリの画面を開き直すと、`render.yaml` が並びます。

#### Render の画面について

この教材を作るときには、Render のアカウントを作る画面と Blueprint の画面を操作して確かめられていません。ここからの手順は、Render に何をさせたいかで書いています。ボタンの文字や位置は、Render の更新で変わることがあります。画面の文字が手順と違うときは、手順の「何をするか」に合う操作を探してください。うまくいったかは、最後にログと本番の URL で判断します。

この教材は、料金のかからない plan（free）だけで進めます。どの段階でも、次のどちらかが出たら先へ進まずに止まります。

| 出たもの | すること |
|---------|---------|
| 支払いの情報（クレジットカードの番号など）を入れる欄や、入れるよう求める画面 | 何も入れない。その画面で操作をやめ、この Step の最後の「本番に載せられないときの進め方」へ進む |
| 作るものの plan に free（Free）以外が出る | 適用のボタンを押さない。4 の手順で見直す |

```mermaid
flowchart TD
    A["1. GitHub のアカウントで<br>Render に登録する"] --> B["2. Render に redmine-clone を<br>読ませる許可を出す"]
    B --> C["3. 新しい Blueprint を作り<br>redmine-clone を選ぶ"]
    C --> D["4. render.yaml の中身を見て<br>適用する"]
    D --> E["5. データベース作成・build・起動を<br>ログで見守る"]
    E --> F["6. 本番の URL を開く"]
```

#### 1. Render に登録する

ブラウザで `https://render.com` を開き、新しくアカウントを作る画面へ進みます。登録の方法には GitHub のアカウントを使うものを選びます。GitHub のログイン画面が出たら、Day 18 に作ったアカウントを使います。

**できたかの確かめ:** Render のダッシュボード（ログインした後の最初の画面）が開けば、登録はできています。途中で次の画面が出たときは、表のとおりにします。

| 出た画面 | すること |
|---------|---------|
| メールアドレスを確かめるよう求める画面 | GitHub に登録したメールアドレスの受信箱を開き、Render から届いたメールのリンクを押してから、Render の画面に戻る。見つからなければ迷惑メールのフォルダも見る |
| 名前や使い道を聞く質問の画面 | 答えて先へ進む。その途中で支払いの情報を求められたら、上の表のとおり止まる |
| 支払いの情報を求める画面 | 何も入れずに止まる（上の表） |
| GitHub のログイン画面から先へ進まない | Day 18 の GitHub のメールアドレスとパスワードで入り直す。入れなければ、GitHub の画面で先にログインしてから 1 をやり直す |

#### 2. redmine-clone を読ませる許可を出す

GitHub が「Render に、あなたのアカウントの情報やリポジトリを見せてよいか」を聞く画面を出します。Day 18 の redmine-clone は Private（自分だけが読めるリポジトリ）です。Render が読めるように、許可するリポジトリに redmine-clone を含めます。すべてのリポジトリを許すか、選んだものだけを許すかを聞かれたら、選んだものだけにして redmine-clone を選びます。Render に読ませる必要の無いリポジトリまで見せないためです。

**できたかの確かめ:** 許可の画面を閉じて Render の画面に戻れば、この段階は終わりです。redmine-clone が許可に入ったかは、3 のリポジトリの一覧に出るかで確かめます。

許可の画面が出ないまま進んだときや、redmine-clone を選ばずに閉じたときは、後から GitHub の側で許可を直せます。次の名前は GitHub の更新で変わることがあるので、目安として読んでください。

1. GitHub の画面の右上の、自分のアイコンを押す
2. 出てきた一覧の Settings（設定）を開く
3. 左の一覧の Applications（アプリケーション）を開く
4. Installed GitHub Apps（入れたアプリ）か Authorized OAuth Apps（許可したアプリ）の並びから Render の行を探し、Configure（設定）を開く
5. Repository access（読ませるリポジトリ）で redmine-clone を選び、保存する

Render の画面のリポジトリの一覧の近くに、GitHub の許可を直すためのリンクが出ていることもあります。見つかれば、そこから開いても同じ設定の画面に進みます。

#### 3. 新しい Blueprint を作る

Render のダッシュボードで、新しく作るためのメニューを開きます。「New」や「＋」のような、新しく作ることを表すボタンがその入口です。文字や形は Render の更新で変わることがあります。開いた一覧から Blueprint を選び、リポジトリの一覧から redmine-clone を選びます。

**できたかの確かめ:** redmine-clone を選んだ後、Render が `render.yaml` を読み、作るもの（web サービスとデータベース）を並べた画面に進めば、できています。4 へ進みます。

| 出た画面 | すること |
|---------|---------|
| リポジトリの一覧に redmine-clone が出ない | 2 の許可に redmine-clone が入っていない。2 の「後から GitHub の側で許可を直す」手順で足し、Render の画面を開き直す |
| 新しく作るメニューに Blueprint が見つからない | web サービスやデータベースを 1 つずつ作る方法には進まない。この Step の最後の「本番に載せられないときの進め方」へ進む |
| `render.yaml` が見つからない、読めないと出る | 下の「よくあるエラー」の 1 行目のとおりに直す |

#### 4. render.yaml の中身を見て適用する

Render が `render.yaml` を読み、作るものを並べて見せます。名前を入れる欄があれば `redmine-clone` と入れます。次の 2 つが並んでいることを確かめます。

| 並ぶもの | `render.yaml` のどこから来たか |
|---------|-------------------------------|
| web サービス `redmine-clone` | `services:` の `name: redmine-clone` |
| データベース `redmine-db` | `databases:` の `name: redmine-db` |

web サービスとデータベースの両方の plan が Free（`plan: free`）になっていることも見ます。free 以外の plan が出ていたら、適用のボタンを押さずに、次の順で進めます。

1. 手元の `render.yaml` を開き、`plan: free` の行が `services:` の中と `databases:` の中の 2 か所にあるかを見る
2. 綴りや字下げが違っていれば直し、commit・push してから、3 の Blueprint の作成からやり直す
3. 2 か所とも正しく書けているのに free 以外の plan が出るなら、適用しない。支払いの情報も入れない。画面を閉じて、この Step の最後の「本番に載せられないときの進め方」へ進む

2 つとも free になっているのを確かめたら、適用（作成）のボタンを押します。

#### 5. ログを見守る

Render がデータベースを作り、web サービスの build と起動を始めます。終わるまで、画面を開いたまま待ちます。web サービスの画面を開くと、ログ（Render のサーバーで動いた命令の出力）が流れます。

ログは、web サービスの画面の中の「Logs」や「Events」のような名前のタブやメニューにあります。名前と置き場所は Render の更新で変わることがあります。見つからないときは、サービスの画面に並ぶメニューを 1 つずつ開き、時刻つきの行が上から下へ増えていく画面を探します。

ログの中で、次の行を順に探します。

| 段階 | 探す行 | 何が分かるか |
|------|-------|-------------|
| build | `Poetry (version 2.5.1)` | `POETRY_VERSION` の版が使われた |
| build | `poetry install` の後に、エラーの赤い行が出ない | 部品が入った |
| 起動 | `Context impl PostgresqlImpl.` | `flask db upgrade` が PostgreSQL につないだ |
| 起動 | `Running upgrade` を含む行が 5 行 | Day 9・14・15・16・23 の記録が順に当たった |
| 起動 | `Listening at: http://0.0.0.0:` を含む行と、`Booting worker` を含む行が 2 行 | gunicorn が起動した |

Render のログの行の頭には、時刻などが付くことがあります。だから探す文字が行のどこかに含まれていれば、その行が出たと見ます。

`Context impl` の行は、手元の Step 5 では `SQLiteImpl` でした。本番では `PostgresqlImpl` になります。`DATABASE_URL` に Render のデータベースの URL が入り、Day 12 の関数で PostgreSQL につなぐ準備ができた印です。`Running upgrade` の行の番号は、Day 23 までに手元で `flask db migrate` が作った記録の番号です。

最後に、サービスが動き始めた知らせがログか画面に出ます。サービスの画面の上のほうに、`https://` で始まり `.onrender.com` で終わる URL が出ます。これが本番の URL です。メモしておきます。Day 25 からも毎回開きます。

#### 6. 本番の URL を開く

本番の URL を開きます。「Redmine Clone」の見出しのトップページが出て、ナビに「ログイン」と「登録」が並びます。

free の plan では、最初の表示に時間がかかることがあります。画面が白いまま、または読み込み中のまま止まって見えるときは、しばらく待ってからブラウザの再読み込みのボタンを押します。

本番のデータベースは、手元の `instance/site.db` とは別のものです。手元で登録した hanako や taro は、本番にはいません。ナビの「登録」から、本番用のユーザーを登録します。登録が終わるとログイン画面に移ります。登録したメールアドレスとパスワードでログインし、右上のナビに自分の名前が出れば完了です。

登録とログインが通ったのは、本番の PostgreSQL に `user` の表ができ、そこに 1 行書き込めたからです。ログインの Cookie は `https://` の通信に乗っています（Day 19）。

#### 本番に載せられないときの進め方

次の 4 つのどれかで止まったときは、今日は本番への公開をしません。

1. plan が free にならない
2. 支払いの情報を求められた
3. Blueprint のメニューが見つからない
4. build や起動が失敗し、下の「よくあるエラー」の表に当てはまる行が無い。または表の直し方を試しても、同じ赤い行が出続ける

Render の画面は閉じ、支払いの情報は入れないままにします。4 で止まったときは、ログの最初のエラーの行を書き写しておきます。手元の `render.yaml` が Step 5 のコードと 1 行ずつ同じになっているかを確かめ、違いがあれば直して commit・push しておくと、後で公開し直すときに同じ所で止まりにくくなります。

アプリの機能を作る作業は、すべて手元の `http://127.0.0.1:5000` で進められます。Day 25〜30 の手元で動かす Step は、そのまま進めます。`git push` も今までどおり打ちます。GitHub に記録が残るので、後で公開するときにそのまま使えます。

飛ばすのは、本番の URL を開いて確かめるところだけです。

| Day | 飛ばすところ |
|-----|-------------|
| 24 | この Step の 5・6 と、確認ポイントの Render のログと本番の URL の 2 行 |
| 25〜29 | 最後の Step の、本番の URL を開いて確かめるところ（push までは行う） |
| 30 | Step 2（本番の URL で通しの操作を確かめる） |

#### 確認ポイント

- `git push` の出力に `main -> main` が出る
- Render のログに `Context impl PostgresqlImpl.` と `Listening at:` の行が出る
- 本番の URL でトップページが開き、本番に登録したユーザーでログインできる

#### よくあるエラー

最初に、ログの中でいちばん上に出たエラーの行を探して読みます。エラーの行は赤い色で出ることが多いですが、色が付かないこともあります。色で見つからなければ、`Traceback` か `Error` を含む行を上から探します。後ろの行は、最初のエラーに引きずられて出ていることが多いからです。その行を、次の表と `render.yaml` に照らします。

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| Blueprint の画面で `render.yaml` が見つからない、または読めないと出る | `render.yaml` を push していない、置き場所が `app` の中、ファイル名が違う、字下げに Tab が入っている | 手元で `git status` を打ち、未記録なら commit・push する。置き場所と字下げは Step 5 の表で 1 つずつ確かめる |
| リポジトリの一覧に redmine-clone が出ない | GitHub で Render に redmine-clone を読む許可を出していない | 2 の手順の「後から GitHub の側で許可を直す」とおりに、Settings の Applications から redmine-clone を足す |
| 登録の途中で、メールアドレスを確かめるよう求められて先へ進めない | Render から届いたメールのリンクをまだ押していない | 受信箱と迷惑メールのフォルダで Render からのメールを探し、リンクを押す |
| 支払いの情報（カードの番号など）を求められた | この教材では使わない、料金のかかる操作に進んだおそれがある | 何も入れずに画面を閉じる。4 の手順で `plan: free` を見直し、それでも求められるなら「本番に載せられないときの進め方」へ進む |
| build のログの `poetry install` の後に赤い行が出る | `pyproject.toml` か `poetry.lock` を push していない、または `POETRY_VERSION` の行の値が違う | `git status` で 2 つのファイルが記録に入っているか確かめる。`render.yaml` の `POETRY_VERSION` が `2.5.1` か見る |
| 起動のログに `ValueError: DATABASE_URL の` で始まる行 | `DATABASE_URL` の `fromDatabase` の `name` と、`databases:` の `name` が違う | 2 か所の名前を `redmine-db` にそろえて commit・push する |
| 本番の詳細画面で `500 問題が発生しました` と出て、ログの最後に `relation "comments" does not exist` を含む行がある | Day 23 の `migrations/versions` の記録を commit していない | 手元で `git status` を打ち、`migrations/versions` の記録のファイルを commit・push する |
| 本番でログインしても、すぐログイン画面に戻される | 本番の URL を `http://` で開いている | アドレスバーの URL を `https://` で始まる形に直して開き直す |
| 本番の URL を開いても、画面が白いまま長く変わらない | free の plan で、最初の表示に時間がかかっている | しばらく待ってから再読み込みする。何度読み込み直しても開かなければ、ログの最初のエラーの行を読む |
| ログの最初のエラーの行が、この表のどれにも当てはまらない | この教材を作るときに起きなかった失敗 | 手元の `render.yaml` が Step 5 のコードと 1 行ずつ同じかを確かめ、違いがあれば直して commit・push する。それでも同じ行が出るなら、本番の作業はそこで止め、「本番に載せられないときの進め方」のとおり手元で続ける |

## 今日手に入れたもの

タスクの詳細画面にコメント欄ができました。メンバーなら誰でも投稿でき、書いた本人と管理者だけが直したり消したりできます。画面のボタンを隠すだけでなく、ビュー関数が送られた操作を毎回確かめます。本文の HTML は文字のまま出て、改行は改行のまま出ます。

アプリは Render の上で、PostgreSQL のデータベースと一緒に動いています。`render.yaml` に部品の入れ方・起動のしかた・本番の値を書いたので、Render は push のたびに同じ手順で本番を作り直せます。本番の URL を知っている人なら、誰でもアプリを開けます。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| デプロイ | 書いたコードを本番のサーバーに置いて動かすこと |
| Render の Blueprint | `render.yaml` を読んで、web サービスとデータベースをまとめて用意する Render の仕組み |
| `render.yaml` | Render に渡す、本番の作り方と起動のしかたを書いた YAML のファイル |
| YAML | `名前: 値` と字下げで中身を表す、設定ファイルの書き方 |
| `buildCommand` | 新しいコードを受け取ったときに 1 回流す、部品を入れる命令 |
| `startCommand` | サーバーを起動するたびに流す命令。今日は `flask db upgrade` の後に gunicorn |
| `&&` | 左の命令が成功したときだけ、右の命令を動かす印 |
| `envVars` | 本番のサーバーに渡す環境変数の一覧 |
| `fromDatabase` | Render が作ったデータベースの接続の URL を、環境変数に入れる書き方 |
| `generateValue` | Render が乱数の値を作って、環境変数に入れる書き方 |
| `PYTHON_VERSION`・`POETRY_VERSION` | Render で使う Python と Poetry の版を決める環境変数 |
| `POETRY_VIRTUALENVS_CREATE` | `false` にすると、Poetry が `.venv` を作らず、動いている Python へ部品を入れる |
| 405 Method Not Allowed | その URL が受け付けない方法（POST だけの URL への GET など）で開いたときの返事 |

## 理解チェック

今日書いたコードと、画面やログに出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. ほかの人のコメントには「編集」のリンクを出さないのに、`edit_comment` の中でも `can_edit` を確かめるのはなぜですか。**

A. リンクが無くても、アドレスバーに `/comments/1/edit` と打てば `edit_comment` に届くからです。テンプレートの `if` は見せ方を決めるだけです。Step 6 で taro が URL を打って追い返されたのは、ビュー関数の `can_edit` のおかげです。

**Q2. `render.yaml` の `SECRET_KEY` に値を直接書かず、`generateValue: true` にしたのはなぜですか。**

A. `render.yaml` は GitHub に送るファイルだからです。値を書くと、リポジトリを読める人に Cookie の署名の鍵が知られます。`generateValue: true` なら Render が乱数を作り、本番のサーバーにだけ渡します。値はファイルと記録のどちらにも残りません。

**Q3. `startCommand` の `flask db upgrade && gunicorn …` で、`flask db upgrade` が失敗するとどうなりますか。**

A. `&&` は左の命令が成功したときだけ右を動かすので、gunicorn は起動しません。表がそろっていないままアプリがリクエストを受け付けることはありません。ログの最初の赤い行で、`upgrade` が失敗した理由を読みます。

## 次回予告

明日の Day 25 では、管理者だけが開けるユーザーの一覧・詳細・編集の画面を作ります。公開したアプリには、作った人の知らない人も登録するからです。

明日からは、`git push` をすると `autoDeploy: true` で本番が新しくなります。今日メモした本番の URL で、毎回の変更が届いたかを確かめます。

---

## 次に読むもの

- 前の日: [Day 23](./day23_Commentモデルとコメントのフォーム.md)
- 次の日: [Day 25](./day25_管理者のユーザー管理.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 24: コメントの投稿・編集・削除と、Render への公開 |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年11月1日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
