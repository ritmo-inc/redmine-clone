# Day 18: プロジェクトの作成・編集・削除と、GitHub への push

Day 17 ではプロジェクトの一覧と詳細の画面を作りました。ただ一覧の画面にはプロジェクトを足す入口がまだありません。プロジェクトを入れるには `flask shell` を開く必要があります。

今日はその入口を作ります。作成・編集・削除の 3 つの画面と、一覧に置く 3 つのボタンです。その前にこれまでの記録をインターネット上の置き場 GitHub に送ります。Day 24 でアプリを公開するときに公開先のサービスは GitHub からコードを受け取るからです。

## 今日のゴール

Day 18 を終えると手元の Git の記録を GitHub へ送れるようになります。ブラウザの画面からプロジェクトを作り、名前を直し、消せるようにもなります。

![一覧の右上に新規プロジェクト、各行に編集と削除のボタンが並んだ画面](./screenshots/day18/list-buttons.png)

- [ ] GitHub に空のリポジトリを作り `git push -u origin main` でこれまでの記録を送る
- [ ] `app/routes/project.py` に作成・編集・削除の 3 つのビュー関数を書く
- [ ] 作成と編集で共通の入力欄 `_form.html` と、作成画面・編集画面のテンプレートを書く
- [ ] 一覧に新規作成・編集・削除のボタンを足してブラウザで 3 つの操作を試す
- [ ] 今日の変更を commit して `git push` で GitHub にも送る

## なぜこれをやるのか

Day 4 から残してきた Git の記録は自分のパソコンの `redmine-clone/.git` の中にしかありません。パソコンが壊れれば記録も一緒に消えます。GitHub（Git の記録を預かるインターネット上のサービス）に写しを置きます。そうすれば手元が壊れても記録が残ります。

もう 1 つの理由は公開の準備です。Day 24 で使う Render（アプリをインターネット上で動かすサービス）は GitHub のリポジトリからコードを取り出して起動します。GitHub にコードが無いと Render は何も起動できません。今日のうちに送る手順を一度通しておきます。

アプリの側ではプロジェクトを画面から増やせないと後の Day に進めません。Day 19 から作るタスクはどれかのプロジェクトに属します。プロジェクトを作るたびに `flask shell` を開くのではアプリを使う人は困ります。

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| GitHub とリモート | ギットハブ・リモート | GitHub は Git の記録を預かるサービス。手元のリポジトリから見た GitHub 上のリポジトリをリモート（remote）と呼ぶ | 学校のロッカー。家の机（手元）とは別の場所に、同じノートの写しを置いておく |
| push | プッシュ | 手元の commit のうち、リモートにまだ無いものを送る操作 | 家で書いたノートのページを、ロッカーの写しにも貼り足す |
| 認証とトークン | にんしょう・トークン | 送り主が本人かを GitHub が確かめること。macOS と Linux ではパスワードの代わりにトークン（GitHub が発行する長い合言葉）を使う | ロッカーの鍵。鍵を持つ人だけが中身を入れ替えられる |

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | GitHub にリポジトリを作り、git push -u origin main で送る | 25分 |
| Step 2 | 作成・編集・削除のビューを書く | 42分 |
| Step 3 | 共通フォームを書く | 12分 |
| Step 4 | 作成画面を書く | 12分 |
| Step 5 | 編集画面を書く | 12分 |
| Step 6 | 一覧に新規作成・編集・削除を足す | 12分 |
| Step 7 | flask run で画面を開いて確かめる | 10分 |
| Step 8 | git add と git commit でこの Day の終わりを残す | 3分 |

**合計時間**: 約 128 分です。

表の分は手を動かす時間です。GitHub の画面を読む時間とエラーを直す時間に 20 分ほどかかります。全部で約 148 分です。いつもより長い Day なので Step 1 の後で一度休んでもかまいません。Step 1 だけで GitHub への送信は完結しています。

### Step 1: GitHub にリポジトリを作り、git push -u origin main で送る（25分）

GitHub に空のリポジトリを作り、手元の記録を全部送ります。今日のコードを書く前に送る理由は、送れない原因とコードの打ち間違いを分けて調べるためです。送れないときに原因が GitHub 側にあるのか自分のコードにあるのかを迷わずに済みます。

```mermaid
flowchart LR
    A["手元の redmine-clone<br>.git に Day 17 までの記録"] -->|git push| B["GitHub の redmine-clone<br>（Private）"]
    B -.->|Day 24| C["Render が<br>コードを取り出して起動"]
```

GitHub の画面は英語です。この Step の手順は 2026 年 10 月の GitHub の画面に合わせて書いています。ボタンの位置や文字は GitHub の更新で変わることがあります。

#### アカウントを作る

GitHub のアカウントをまだ持っていないときはブラウザで `https://github.com/signup` を開きます。メールアドレス・パスワード・ユーザー名（英数字と `-` の名前）を入れて進みます。途中で国や地域を選ぶ欄と、人間かどうかを確かめる簡単なパズルが出ます。国は住んでいる国を選び、パズルは画面の指示どおりに解きます。登録したメールアドレスに数字の確認コードが届きます。そのコードを画面に入れるとアカウントができます。

| 困ったこと | すること |
|-----------|---------|
| 確認コードのメールが届かない | 数分待ってから、メールの受信箱と迷惑メールのフォルダの両方を探す。見つからなければ、入れたメールアドレスの綴りを見直す。コードを送り直す案内が画面にあれば、それを使う |
| ユーザー名が使えないと出る | 同じ名前の人がもういる。数字や `-` を足して別の名前にする |
| ログインの後に、2 段階の確認（2FA）を設定するよう画面に出る | 2FA は、パスワードに加えてスマートフォンなどで本人かを確かめる仕組み。画面の案内のとおりに設定する。設定の途中で出る復旧用のコードは、スマートフォンを無くしたときの入口になるので、メモして手元に保管する |

ユーザー名はリポジトリの URL の一部になります。この後の `<ユーザー名>` は自分のユーザー名に読み替えてください。

#### 空のリポジトリを作る

GitHub にログインした画面の右上にある `+` を押し、`New repository` を選びます。

| 入力欄 | 入れる値 | 理由 |
|--------|---------|------|
| `Repository name` | `redmine-clone` | 手元のフォルダと同じ名前にして取り違えを防ぐ |
| 公開範囲 | `Private` | 自分だけが読めるリポジトリにする。奥付のとおり、この教材のコードは第三者と共有できない |
| README・`.gitignore`・license の追加 | どれも追加しない | 手元にもう記録がある。GitHub 側でファイルを足すと記録が 2 本に分かれ、push が断られる |

最後に `Create repository` を押します。`Quick setup` で始まる画面に切り替わり、`https://github.com/<ユーザー名>/redmine-clone.git` の形の URL が出ます。`HTTPS` が選ばれていることを確かめ、URL の右にあるコピーのボタンを押します。HTTPS は、やり取りの中身を暗号にして送るつなぎ方です。URL が `https://` で始まるのはこのためです。くわしくは Day 19 で Cookie の設定と一緒に見ます。

同じ画面の下の方には `git remote add origin …` や `git branch -M main` などの命令の例も並びます。その例は写しません。代わりに次の教材の 2 行を打ちます。画面の例を打ってしまっても害はありません。そのときは `git remote -v` から続けます。

#### 送り先を登録する

`redmine-clone` の中で次の 2 行を打ちます。URL はコピーしたものを貼ります。

```text
git remote add origin https://github.com/<ユーザー名>/redmine-clone.git
git remote -v
```

```text
origin	https://github.com/<ユーザー名>/redmine-clone.git (fetch)
origin	https://github.com/<ユーザー名>/redmine-clone.git (push)
```

`git remote add` はリモートの URL に名前を付けて登録する命令です。`origin` は送り先によく付ける名前です。毎回 URL を打たずに済ませるための呼び名です。`git remote -v` は登録した送り先の一覧を出します。`(fetch)` は受け取るときの URL で、`(push)` は送るときの URL です。両方が同じ URL なら登録できています。

#### 送る

```text
git push -u origin main
```

`git push origin main` は「`main` ブランチの記録を `origin` に送る」という意味です。`-u` は「この後 `main` で `git push` だけを打ったら `origin` の `main` に送る」と覚えさせる指定です。1 回付ければ次からは `git push` だけで送れます。

初めて送るときは本人かどうかを確かめられます。ここは OS によって違います。

| OS | 出る画面 | すること |
|----|---------|---------|
| Windows | Git Credential Manager（Git for Windows に入っている、認証を預かる部品）の小さな画面 | `Sign in with your browser` を押す。開いたブラウザで GitHub にログインし、許可のボタンを押す |
| macOS | ターミナルに `Username for 'https://github.com':` | ユーザー名を打って Enter。次の `Password for` には、下の手順で作るトークンを貼って Enter |
| Linux | 端末に `Username for 'https://github.com':` | macOS と同じ。ユーザー名を打って Enter を押し、`Password for` にトークンを貼って Enter |

macOS と Linux の `Password for` にはアカウントのパスワードを入れても通りません。GitHub は Git の送信にパスワードを使わせないからです。代わりにトークンを作ります。

1. GitHub の画面の右上の自分のアイコンを押し、`Settings` を選ぶ
2. 左の一覧のいちばん下の `Developer settings` を押す
3. `Personal access tokens` の下の `Tokens (classic)` を押す
4. `Generate new token` を押し、`Generate new token (classic)` を選ぶ
5. `Note` に `redmine-clone` と入れ、`Expiration` は `90 days` を選ぶ
6. `repo` の四角にチェックを入れ、いちばん下の `Generate token` を押す
7. `ghp_` で始まる文字の並びが出る。右のボタンでコピーする

トークンはこの画面を閉じると二度と表示されません。`Password for` に貼った文字は画面に出ません。貼ったら何も見えないまま Enter を押します。macOS は貼ったトークンをキーチェーン（パスワードを預かる macOS の仕組み）に覚えさせます。だから次からは聞かれません。

Linux の Git はトークンを覚える部品を持っていません。そのままでは push のたびに `Username` と `Password` を聞かれます。毎回貼るのを避けたいときは次の 1 行を打ちます。

```text
git config --global credential.helper store
```

次の push で貼ったトークンがホームフォルダの `.git-credentials` というファイルに保存されます。その後は聞かれません。このファイルにはトークンがそのままの文字で入ります。パソコンを他の人と共用しているときは打たずに毎回貼ります。

送れると最後に次の 3 行が出ます。その上の `Enumerating objects` などの行の数字は記録の量によって変わります。

```text
To https://github.com/<ユーザー名>/redmine-clone.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
```

`[new branch]` は GitHub に `main` ブランチが新しくできたという印です。最後の行は `-u` が働いた印です。手元の `main` が `origin` の `main` を追いかけるようになりました。

GitHub のリポジトリの画面を開き直すと、`app` や `config.py` が並びます。`.env` と `instance` は並びません。Day 4 で読んだ `.gitignore` が記録から外しているので、GitHub にも送られません。鍵と手元のデータベースは手元にだけ残ります。

この Step の GitHub 側の画面（アカウント作成・リポジトリ作成・認証）は、教材を作る環境から操作して確かめていません。`git remote` と `git push -u` の出力は、手元に作った送り先で同じ命令を打って確かめたものです。GitHub の画面の文字は変わることがあるので、各段階が済んだかは、次の表の「画面の文字に頼らない目安」で見分けます。

| 段階 | 済んだときの目安 | 画面の文字に頼らない目安 |
|------|----------------|------------------------|
| アカウントを作る | 確認コードを入れた後、GitHub の画面の右上に自分のアイコンが出る | `https://github.com/<ユーザー名>` を開くと、自分のページが出る |
| 空のリポジトリを作る | `https://github.com/<ユーザー名>/redmine-clone.git` の形の URL が出る | `https://github.com/<ユーザー名>/redmine-clone` を開くと、404 の画面にならない |
| 本人の確かめ（Windows） | ブラウザで許可のボタンを押した後、ターミナルに `Enumerating objects` などの行が流れ始める | `git push -u origin main` の最後の行が `branch 'main' set up to track 'origin/main'.` になる |
| 本人の確かめ（macOS） | トークンを貼って Enter を押した後、ターミナルに `Enumerating objects` などの行が流れ始める | 同上 |

#### 確認ポイント

- `git remote -v` に `origin` の行が 2 行出る
- `git push -u origin main` の最後の行が `branch 'main' set up to track 'origin/main'.` になる
- GitHub のリポジトリの画面に `app` が並び、`.env` は並ばない

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `error: remote origin already exists.` | `git remote add` を 2 回打った | `git remote set-url origin <URL>` で URL を打ち直す |
| `fatal: 'origin' does not appear to be a git repository` | `git remote add origin <URL>` を打つ前に `git push` を打った | `git remote add origin <URL>` を打ってから `git push -u origin main` を打ち直す |
| `! [rejected]` と `(fetch first)` を含む行 | リポジトリを作るときに README などを追加した | GitHub のリポジトリの `Settings` の最下部の `Delete this repository` で消し、何も追加せずに作り直す |
| `fatal: Authentication failed for` で始まる文 | macOS でトークンではなくパスワードを入れた。またはトークンの `repo` にチェックが無い | トークンを作り直し、`git push -u origin main` を打ち直して新しいトークンを貼る |
| Windows で `fatal: Authentication failed for` で始まる文 | Git Credential Manager の画面を閉じた、ブラウザで許可を押さなかった、または前に覚えさせた古い認証が残っている | スタートメニューで「資格情報マネージャー」を開き、「Windows 資格情報」の一覧に `git:https://github.com` があれば「削除」を押す。`git push -u origin main` を打ち直し、出た画面で `Sign in with your browser` からやり直す |
| Windows で Git Credential Manager の画面が出ず、ターミナルに `Username for 'https://github.com':` が出る | Git for Windows を入れるときに Git Credential Manager を選ばなかった | macOS の行と同じく、ユーザー名を打ち、`Password for` には上の手順で作ったトークンを貼る |
| Windows でブラウザが開かないまま止まる | 既定のブラウザが決まっていない、または開いたブラウザの画面が裏に隠れている | タスクバーにブラウザが増えていないか見る。見つからなければ Ctrl+C で止め、Chrome か Edge を開いてから `git push -u origin main` を打ち直す |
| `remote: Repository not found.` | URL の綴りが違う。または別のアカウントでログインした | `git remote -v` で URL を見比べ、違えば `git remote set-url origin <URL>` で直す |
| `error: src refspec main does not match any` | ブランチの名前が `main` ではない（`git branch` に `* master` と出る） | `git branch -m main` で名前を `main` に変え、`git push -u origin main` を打ち直す |

### Step 2: 作成・編集・削除のビューを書く（42分）

プロジェクトを作る・直す・消すの 3 つのビュー関数を `app/routes/project.py` に足します。どれも詳細の画面の関数 `detail` の下に並べます。

3 つとも「URL を受け取る → 権限を確かめる → データベースを変える → 別の画面へ送る」という順で進みます。違うのは真ん中でデータベースに何をするかです。

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant F as create
    participant D as データベース
    B->>F: GET /projects/create/
    F-->>B: 空のフォームの画面
    B->>F: POST /projects/create/（入力した値）
    F->>F: validate_on_submit で入力を確かめる
    F->>D: add と commit
    F-->>B: 302 で詳細の画面へ送る
```

#### フォームの import を足す

```python
# filepath: app/routes/project.py
# ◆ import に追加
from app import db
from app.forms.project import ProjectForm, ProjectMemberForm
from app.models.project import Project
```

前後の 2 行は Day 17 までに書いた行です。足す場所の目印にします。間の 1 行が今日足す行です。`ProjectForm` は `app/forms/project.py` に書いてあるプロジェクトの入力欄のクラスです。`ProjectMemberForm` は Day 22 のメンバー画面で使います。今日は使いません。同じファイルから読むクラスなので 1 行にまとめておきます。

#### create の if と try を書く

まず入力が正しいときと失敗したときの分かれ道だけを書きます。プロジェクトを組み立てる行は次のコードで足します。

```python
# filepath: app/routes/project.py
# ◆ detail の後に追加
@project_bp.route("/create/", methods=["GET", "POST"])
@login_required
def create():
    form = ProjectForm()

    if form.validate_on_submit():
        try:
            # フォームデータを安全に取得
            name = (form.name.data or "").strip()
            description = (form.description.data or "").strip()

            flash("プロジェクトが作成されました。", "success")
            return redirect(url_for("project.detail", project_id=project.id))

        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Project creation failed: {e}")
            flash("プロジェクトの作成に失敗しました。", "error")
    else:
        if form.errors:
            current_app.logger.warning(f"Form validation errors: {form.errors}")

    return render_template("project/new.html", form=form)
```

`methods=["GET", "POST"]` で 1 つの関数が 2 種類の頼み方を受けます。最初にリンクから開いたときは GET です。`validate_on_submit()` は GET では `False` を返します。だから最後の `return` に進み、空のフォームを出します。

保存ボタンを押すと POST で届きます。`validate_on_submit()` は POST の値を入力欄の決まりに当てます。全部守られていれば `True` を返します。`True` なら `try` の中へ進み、最後は `redirect` で詳細の画面へ送ります。Day 12 のログインと同じく POST の後は別の URL へ送ります。送らずに画面を返すとブラウザの再読み込みで同じ POST がもう一度届きます。そうなると同じプロジェクトが 2 つできます。

`(form.name.data or "").strip()` の `or ""` は値が `None` のときに空の文字に置き換えます。`None` には `strip()` が無く、そのまま呼ぶとエラーになるからです。`strip()` は前後の空白を取ります。名前の後ろにうっかり打った空白をデータベースに入れないためです。

`flash`（次に開く画面の上に 1 回だけ出すお知らせ）の 2 つ目の値は種類です。`base.html` はこの種類で枠の色を変えます。`"success"` は緑の枠で、`"error"` は赤の枠になります。

入力が決まりを守っていないときは `else` に進みます。`form.errors` には入力欄ごとのエラーの文が入っています。ここでは文をターミナルに書き出すだけです。画面に出すのは Step 3 のテンプレートの役目です。最後の `return` は同じ画面を返します。画面には入れた値とエラーの文が入ったフォームが出ます。

この時点の `project.id` の `project` はまだどこでも作っていません。エディタは `project` に下線を引きます。下線は次のコードで消えます。

#### create にプロジェクトを組み立てる行を足す

```python
# filepath: app/routes/project.py
# ◆ create を置き換え
# ...
            description = (form.description.data or "").strip()

            # 新しいプロジェクトを作成
            project = Project()
            project.name = name
            project.description = description
            project.status = form.status.data
            project.created_by = current_user.id

            # 作成者を自動的にメンバーに追加
            project.members.append(current_user)

            # データベースに保存
            db.session.add(project)
            db.session.commit()

            flash("プロジェクトが作成されました。", "success")
# ...
```

先頭と最後の `# ...` は「ここは今の行のまま」の印です。この行は打ちません。`description = …` の行と `flash(…)` の行はさっき書いた行です。この 2 行の間に空行から `db.session.commit()` までの 14 行を差し込みます。

`Project()` で空のプロジェクトを作り、入力欄の値を 1 つずつ入れます。`created_by` には今ログインしている人の id を入れます。詳細の画面の権限を確かめる `check_project_access` はこの値で作成者かどうかを見分けます。

`project.members.append(current_user)` は作成者をメンバーにする行です。一覧の関数 `list_projects` は自分がメンバーのプロジェクトだけを一覧に出します。この行が無いと作った本人の一覧に自分のプロジェクトが出ません。

`db.session.add` と `commit` はユーザーを `flask shell` から入れたときと同じ命令です。`commit` が終わった時点でデータベースが `id` を決めます。だからその下の `project.id` で詳細の URL を作れます。

`commit` の途中で失敗すると `except` に進みます。`rollback` で書きかけの変更を取り消し、エラーの中身をターミナルに出します。画面には赤の枠で失敗を伝え、入れた値の入ったフォームを返します。

#### edit の骨組みを書く

```python
# filepath: app/routes/project.py
# ◆ create の後に追加
@project_bp.route("/<int:project_id>/edit/", methods=["GET", "POST"])
@login_required
def edit(project_id):
    project = db.get_or_404(Project, project_id)

    # アクセス権限をチェック（作成者または管理者のみ編集可能）
    if not (current_user.is_admin or project.created_by == current_user.id):
        abort(403)

    form = ProjectForm(obj=project)

    return render_template(
        "project/edit.html",
        form=form,
        project=project,
        title="プロジェクトを編集",
        button_text="保存",
    )
```

`<int:project_id>` は URL の数字を引数で受け取る書き方です。詳細の `detail` と同じです。`db.get_or_404` はその id のプロジェクトが無ければ 404 の画面を返します。

権限の `if` は `check_project_access` を使いません。`check_project_access` はメンバーにも `True` を返します。見ることはメンバー全員に許します。名前を書き換えるのは作った人と管理者だけです。権限が無ければ Day 17 の詳細と同じく `abort(403)` で 403 の画面にします。編集の画面そのものを見せないからです。

`ProjectForm(obj=project)` の `obj=` は「入力欄の最初の値をこのオブジェクトの同じ名前の属性から取る」という指定です。`project.name` が名前の欄に入り、`project.status` がステータスの欄に入った状態で画面が開きます。

`render_template` に渡す `title` と `button_text` は今日の `edit.html` では使いません。見出しとボタンの文字は Step 5 でテンプレートに直接書きます。テンプレートが使わない値を渡してもエラーにはならず無視されます。

#### edit に保存の処理を足す

```python
# filepath: app/routes/project.py
# ◆ edit を置き換え
# ...
    form = ProjectForm(obj=project)

    if form.validate_on_submit():
        try:
            # フォームデータを安全に取得して更新
            project.name = (form.name.data or "").strip()
            project.description = (form.description.data or "").strip()
            project.status = form.status.data

            # データベースに保存
            db.session.commit()

            flash("プロジェクトが更新されました。", "success")
            return redirect(url_for("project.detail", project_id=project.id))

        except Exception as e:
            db.session.rollback()
            flash("プロジェクトの更新に失敗しました。", "error")
            current_app.logger.error(f"プロジェクト更新エラー: {e}")

    return render_template(
# ...
```

`form = ProjectForm(obj=project)` の行と `return render_template(` の行の間に `if` から `logger.error` までを差し込みます。

POST で届いたときの `ProjectForm` は `obj=` の値より送られてきた値を優先します。だから `form.name.data` には画面で直した名前が入っています。

`create` と違って `db.session.add` がありません。`get_or_404` で取り出したプロジェクトはもうセッション（データベースに書く変更をためておく `db.session`）に入っています。属性を書き換えて `commit` すればその変更がデータベースに書き込まれます。

#### edit の失敗のときの画面を足す

```python
# filepath: app/routes/project.py
# ◆ edit を置き換え
# ...
            current_app.logger.error(f"プロジェクト更新エラー: {e}")
            return render_template(
                "project/edit.html",
                form=form,
                project=project,
                title="プロジェクトを編集",
                button_text="保存",
            )

    return render_template(
# ...
```

`logger.error` の行の下に `return render_template(` から `)` までの 7 行を差し込みます。字下げは `except` の中なので空白 12 個です。

関数の最後の `return` と同じ中身です。この行が無くても `except` を抜けた後で最後の `return` に進み、同じ画面になります。ここにも書いてあるのは、失敗したときに返す画面を `except` の中で読めるようにするためです。

#### delete を書く

```python
# filepath: app/routes/project.py
# ◆ edit の後に追加
@project_bp.route("/<int:project_id>/delete/", methods=["POST"])
@login_required
def delete(project_id):
    project = db.get_or_404(Project, project_id)

    # アクセス権限をチェック（作成者または管理者のみ削除可能）
    if not (current_user.is_admin or project.created_by == current_user.id):
        flash("このプロジェクトを削除する権限がありません。", "error")
        return redirect(url_for("project.detail", project_id=project_id))

    try:
        # プロジェクトを削除
        db.session.delete(project)
        db.session.commit()

        flash("プロジェクトが削除されました。", "success")
        return redirect(url_for("project.list_projects"))

    except Exception:
        db.session.rollback()
        flash("プロジェクトの削除に失敗しました。", "error")
        return redirect(url_for("project.detail", project_id=project_id))
```

`methods=["POST"]` だけで GET を受けません。GET はリンクを開くだけで届きます。消す URL が GET で動く場合を考えます。誰かが送ってきたリンクを開いただけでプロジェクトが消えます。POST だけに絞れば消せるのはフォームのボタンを押したときだけです。

権限を確かめる条件は `edit` と同じです。断り方は違います。削除はボタンを押して頼む処理なので、`flash` で知らせを積んで詳細の画面へ戻します（Day 17 の表の 2 行目）。`db.session.delete` と `commit` で消したら一覧へ送ります。消したプロジェクトの詳細の URL はもう 404 になるので一覧に送ります。

#### 確認ポイント

`redmine-clone` の中で次の命令を打ちます。

```text
poetry run flask routes
```

```text
Endpoint               Methods    Rule
---------------------  ---------  ----------------------------------
project.create         GET, POST  /projects/create/
project.delete         POST       /projects/<int:project_id>/delete/
project.detail         GET        /projects/<int:project_id>/
project.detail         GET        /projects/<int:project_id>
project.edit           GET, POST  /projects/<int:project_id>/edit/
project.list_projects  GET        /projects/
```

`project.` で始まる行だけを抜き出しました。実際には `main.index` や `user.login` の行も上下に並びます。`Rule` の列が URL で、`Methods` の列が受け付ける頼み方です。

- `project.create`・`project.edit`・`project.delete` の 3 行が並ぶ
- `project.delete` の `Methods` が `POST` だけになっている

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `NameError: name 'ProjectForm' is not defined` | import の行を足していない | 最初のコードの `from app.forms.project import …` の行を足す |
| `AssertionError: View function mapping is overwriting an existing endpoint function: project.create` | `create` を 2 回書いた | ファイルの中で `def create` を探し、1 つだけ残す |
| `IndentationError` で始まる文 | 差し込んだ行の字下げの空白の数がずれた | エラーの文の行番号の行を開き、上の行と字下げをそろえる |
| `SyntaxError: expected 'except' or 'finally' block` | `try:` の下の `except` を消したか、字下げがずれた | `try:` と `except` の行頭をそろえる |

### Step 3: 共通フォームを書く（12分）

作成画面と編集画面の入力欄を 1 つのファイルにまとめます。2 つの画面の入力欄は名前・説明・ステータスの 3 つで同じです。別々に書くと入力欄を 1 つ足すときに 2 か所を直すことになり、片方を忘れます。

```text
app/templates/project/
├── _form.html    ← 今作る（入力欄だけ）
├── detail.html
├── edit.html     ← Step 5 で作る
├── list.html
└── new.html      ← Step 4 で作る
```

名前の先頭の `_` は「これだけでは 1 枚の画面にならない部品」という目印です。Flask が決めた規則ではありません。VS Code の左のファイルの一覧で画面のテンプレートと部品を見分けるための名前の付け方です。

```html
{# filepath: app/templates/project/_form.html #}
{{ form.hidden_tag() }}
{% for field in [form.name, form.description, form.status] %}
<div class="mb-3">
  {{ field.label(class="form-label") }}
  {{ field(class="form-select" if field.type == "SelectField" else "form-control") }}
  {% for error in field.errors %}
  <div class="text-danger small">{{ error }}</div>
  {% endfor %}
</div>
{% endfor %}
```

形は Day 12 のログイン画面の入力欄と同じです。`form.hidden_tag()` は CSRF（別のサイトから勝手にフォームを送らせる攻撃）を防ぐ合言葉 `csrf_token` を見えない入力欄として出します。`{% for %}` で 3 つの入力欄に同じ見た目を付け、入力欄ごとにエラーの文を赤い小さな字で出します。

違うのは 5 行目の `if` です。ステータスの欄だけは選択肢から選ぶ欄（`SelectField`）です。Bootstrap では選ぶ欄に `form-select` を付け、文字を打つ欄に `form-control` を付けます。`field.type` は入力欄の種類の名前を文字で返します。だから `"SelectField"` と比べて class を選び分けられます。

このファイルには `<form>` のタグがありません。送り先の URL とボタンの文字は画面ごとに違います。そこは Step 4 と Step 5 のテンプレートが受け持ちます。

#### 確認ポイント

- `app/templates/project/` に `_form.html` ができている
- 1 行目が `{{ form.hidden_tag() }}` になっている

この部品だけをブラウザで開く方法はありません。動きは Step 4 の作成画面で確かめます。

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateSyntaxError: Unexpected end of template` で始まる文（Step 4 で出る） | `{% endfor %}` が 1 つ足りない | `{% for %}` と `{% endfor %}` が 2 組あるかを数える |
| 画面にステータスの欄が文字を打つ欄の見た目で出る（Step 4 で分かる） | `"SelectField"` の綴りか大文字小文字が違う | `"SelectField"` と打ち直す |

### Step 4: 作成画面を書く（12分）

Step 2 の `create` が返す `project/new.html` を書きます。中身は見出しと、Step 3 の部品を入れた `<form>` です。

```html
{# filepath: app/templates/project/new.html #}
{% extends "base.html" %} {% block title %}新しいプロジェクト{% endblock %}
{% block content %}
<div class="page">
  <h1 class="page-title mb-4">新しいプロジェクト</h1>
  <form method="POST" class="form-card">
    {% include "project/_form.html" %}
    <button type="submit" class="btn btn-primary">保存</button>
    <a href="{{ url_for('project.list_projects') }}" class="btn btn-secondary">キャンセル</a>
  </form>
</div>
{% endblock %}
```

`{% include "project/_form.html" %}` は「この位置に `_form.html` の中身をそのまま入れる」という命令です。`{% extends %}` は外枠を借ります。`{% include %}` は逆に部品を中に差し込みます。差し込まれた部品はこの画面に渡された `form` をそのまま使えます。

```mermaid
flowchart TB
    A["base.html<br>（ナビとお知らせの枠）"] -->|extends| B["new.html<br>（見出し・保存・キャンセル）"]
    C["_form.html<br>（3 つの入力欄）"] -->|include| B
```

`<form method="POST">` には `action`（送り先の URL）がありません。`action` が無いフォームは今開いている URL に送ります。この画面の URL は `/projects/create/` です。保存を押すと同じ URL に POST が届き、Step 2 の `create` が受け取ります。

キャンセルは `<a>` のリンクで、押すと一覧へ戻ります。フォームを送らないので入れかけた値は保存されません。

#### 確認ポイント

`poetry run flask run --debug` で起動し、`http://127.0.0.1:5000/` を開いてナビの右端を見ます。Day 17 の最後に taro でログインしたので、ブラウザを開いたままなら `taro` と「ログアウト」が出ます。今日のプロジェクトは、はなこで作ります。`taro` が出ていたら「ログアウト」を押し、移ったログイン画面で、はなこ（`hanako@example.com`・パスワード `aikotoba456`）としてログインします。「ログイン」と「登録」が出ていたら、「ログイン」を押して、はなこでログインします。

ナビの右端が `はなこ` になったら、`http://127.0.0.1:5000/projects/create/` を開きます。

![新しいプロジェクトの見出しと 3 つの入力欄、保存とキャンセルのボタンが並んだ作成画面](./screenshots/day18/project-new.png)

- 見出しが「新しいプロジェクト」になる
- プロジェクト名・説明・ステータスの 3 つの欄が並び、ステータスは「進行中」と「完了」から選べる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateNotFound: project/_form.html` | Step 3 のファイル名が違う。または `project` の外に作った | VS Code の一覧で `app/templates/project/_form.html` の場所と綴りを確かめる |
| `jinja2.exceptions.TemplateNotFound: project/new.html` | このファイルの名前か置き場が違う | `app/templates/project/new.html` に置き直す |
| ログインの画面に送られる | ログインしていない。`create` には `@login_required` が付いている | ログインしてから開き直す |
| `/login` を開いても、ログイン画面にならずトップページに移る | taro でログインしたまま。Day 12 の `login` は、ログイン中の人をトップページへ送る | ナビの右端の「ログアウト」を押し、移ったログイン画面で、はなこでログインする |

### Step 5: 編集画面を書く（12分）

Step 2 の `edit` が返す `project/edit.html` を書きます。作成画面と違うのは見出しの文字とキャンセルの戻り先の 2 か所です。

```html
{# filepath: app/templates/project/edit.html #}
{% extends "base.html" %} {% block title %}プロジェクトを編集{% endblock %}
{% block content %}
<div class="page">
  <h1 class="page-title mb-4">プロジェクトを編集</h1>
  <form method="POST" class="form-card">
    {% include "project/_form.html" %}
    <button type="submit" class="btn btn-primary">保存</button>
    <a href="{{ url_for('project.detail', project_id=project.id) }}" class="btn btn-secondary">キャンセル</a>
  </form>
</div>
{% endblock %}
```

| 場所 | 作成画面（new.html） | 編集画面（edit.html） |
|------|---------------------|----------------------|
| 見出し | 新しいプロジェクト | プロジェクトを編集 |
| キャンセルの戻り先 | 一覧（`project.list_projects`） | 直しているプロジェクトの詳細（`project.detail`） |
| 入力欄 | `_form.html` | `_form.html`（同じ部品） |

キャンセルの戻り先の URL を作るにはプロジェクトの id が要ります。Step 2 の `edit` が `render_template` に `project=project` を渡したのはこのためです。

入力欄には最初から今の名前や説明が入って開きます。Step 2 の `ProjectForm(obj=project)` が値を詰めたフォームを `_form.html` がそのまま描くからです。テンプレートの側では何もしていません。

#### 確認ポイント

Step 7 でプロジェクトを作った後に開きます。その画面で見出しが「プロジェクトを編集」になり、名前の欄に今の名前が入っていれば正しく書けています。

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.UndefinedError: 'project' is undefined` | Step 2 の `edit` の `render_template` に `project=project` が無い | Step 2 の edit のコードと見比べて足す |
| `werkzeug.routing.exceptions.BuildError` で始まる文 | `'project.detail'` の綴りが違うか、`project_id=` を付け忘れた | `url_for('project.detail', project_id=project.id)` と打ち直す |

### Step 6: 一覧に新規作成・編集・削除を足す（12分）

ここまでの 3 つの画面へ一覧から行けるようにします。右上に新規作成のボタンを置き、各行の右端に編集と削除のボタンを置きます。一覧の見出しの行には空の `<th></th>` がもう 1 つ用意してあります。その下の列にボタンを入れます。

```html
{# filepath: app/templates/project/list.html #}
{# ◆ block content を置き換え #}
{# ... #}
    <h1 class="page-title">プロジェクト一覧</h1>
    <a href="{{ url_for('project.create') }}" class="btn btn-primary">新規プロジェクト</a>
  </div>
{# ... #}
        <td>{{ project.created_at.strftime('%Y-%m-%d') }}</td>
        <td class="text-end text-nowrap">
          {% if current_user.is_admin or project.created_by == current_user.id %}
          <a href="{{ url_for('project.edit', project_id=project.id) }}" class="btn btn-sm btn-outline-secondary">編集</a>
          <form action="{{ url_for('project.delete', project_id=project.id) }}" method="POST"
            onsubmit="return confirm('このプロジェクトを、中のタスクも一緒に削除します。取り消せません。')">
            <input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />
            <button type="submit" class="btn btn-sm btn-outline-danger">削除</button>
          </form>
          {% endif %}
        </td>
      </tr>
{# ... #}
```

`{# ... #}` の行は「ここは今の行のまま」の印です。この行は打ちません。足すのは次の 2 か所です。

| 足す場所 | 足す行 |
|---------|--------|
| `<h1 class="page-title">プロジェクト一覧</h1>` の下 | 新規プロジェクトの `<a>` の 1 行 |
| 作成日の `<td>` の下、`</tr>` の上 | `<td class="text-end text-nowrap">` から `</td>` までの 10 行 |

新規作成と編集は別の画面を開くだけなので `<a>` のリンクです。削除だけは `<form method="POST">` のボタンにします。Step 2 の `delete` は POST しか受けません。だからリンクでは消せません。

削除のフォームは `ProjectForm` のような入力欄のクラスを持ちません。そのため `form.hidden_tag()` を使えません。代わりに `csrf_token()` で合言葉を作り、見えない入力欄に入れて送ります。Day 12 で付けた CSRF の保護は合言葉の無い POST を全部断ります。この 1 行を忘れると削除のボタンは `400 Bad Request` の画面になります。

`onsubmit="return confirm('…')"` は、フォームを送る直前に動く JavaScript（ブラウザの中で動くプログラム）です。`confirm` は「OK」と「キャンセル」のボタンがある確認の小窓を出します。OK なら送り、キャンセルなら送るのをやめます。押し間違いの削除を、サーバーへ届く前に止めます。小窓の文に「中のタスクも一緒に」と書くのは、Day 16 で `Project` の `tasks` に `cascade` を付けたので、プロジェクトを消すとそのタスクも消えるからです。押す前に、何が消えるかを知らせます。

`class="text-end text-nowrap"` は、中の 2 つのボタンを列の右端に寄せ（`text-end`）、途中で折り返さないようにする（`text-nowrap`）Bootstrap の class です。削除の `<form>` は配布の `tokens.css` が横並びにするので、編集のボタンの横に並びます。

編集のボタンは灰色の枠（`btn-outline-secondary`）、削除は赤い枠（`btn-outline-danger`）です。この教材の画面では、赤は「新しく作る」「消す」のような目立たせたい操作と今いる場所にだけ使い、普段の操作は灰色にそろえます。

ボタンの 2 行を `{% if %}` で囲んでいるのは、押しても断られるボタンを見せないためです。編集と削除はプロジェクトを作った人か管理者だけが使えます。メンバーでも作成者でなければ、押した先のビューが断るだけです。出るだけ無駄なボタンは、はじめから描きません。`{% if current_user.is_admin or project.created_by == current_user.id %}` は「管理者、またはこのプロジェクトを作った人なら中身を描く」という条件です。サーバーの `edit`・`delete` が確かめるのと同じ条件なので、見せる人と使える人がずれません。

#### 確認ポイント

`http://127.0.0.1:5000/projects/` を開き、右上に「新規プロジェクト」のボタンが出ることを確かめます。プロジェクトが 1 つも無ければ編集と削除のボタンはまだ出ません。行が出るのは Step 7 で作った後です。

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `400 Bad Request` と `The CSRF token is missing.` の画面（削除を押したとき） | `csrf_token` の見えない入力欄が無い | 削除の `<form>` の中に `<input type="hidden" name="csrf_token" …>` の行を足す |
| `405 Method Not Allowed` の画面（削除を押したとき） | `<form>` の `method="POST"` が抜けた | `method="POST"` を足す |
| 確認の小窓が出ずに消える | `onsubmit` の綴りか `'` と `"` の組み合わせが違う | 上のコードの 2 行を見比べて打ち直す |

### Step 7: flask run で画面を開いて確かめる（10分）

作る・直す・消すの 3 つをブラウザから 1 回ずつ通して試します。

Step 4 で起動したサーバーが動いたままなら次の命令は打たずにログインへ進みます。止めていたときだけ次の命令で起動します。

```text
poetry run flask run --debug
```

Chrome か Edge で `http://127.0.0.1:5000/` を開き、ナビの右端が `はなこ` になっていることを確かめます。Day 13 の登録画面から作り、名前を `はなこ` に変えたユーザーです（メールアドレス `hanako@example.com`、パスワード `aikotoba456`）。今日作るプロジェクトは、Day 22 までこのユーザーのプロジェクトとして使います。`taro` が出ていたら「ログアウト」を押し、はなこでログインし直します。「ログイン」が出ていたら、それを押して、はなこでログインします。

#### 作る

1. `http://127.0.0.1:5000/projects/` を開き、右上の「新規プロジェクト」を押す
2. 名前を空のまま「保存」を押す
3. 名前に `社内ポータルの改修`、説明に `トップページとお知らせ欄を作り直す` と入れて「保存」を押す

2 では送信されません。名前の欄の下にブラウザの吹き出しが出ます。`ProjectForm` の名前の欄には `DataRequired` が付いています。WTForms はこの欄の `<input>` に `required` という印を付けて描きます。だから空のままではブラウザが送るのを止めます。送られていないのでターミナルに `POST` の行は増えません。

3 では詳細の画面に切り替わり、上に緑の枠で「プロジェクトが作成されました。」が出ます。

![緑の枠のお知らせと、作ったプロジェクトの詳細が出た画面](./screenshots/day18/project-created.png)

3 で「保存」を押した後のターミナルには次の 2 行が増えます。

```text
127.0.0.1 - - [31/Oct/2026 06:01:26] "POST /projects/create/ HTTP/1.1" 302 -
127.0.0.1 - - [31/Oct/2026 06:01:26] "GET /projects/1/ HTTP/1.1" 200 -
```

POST の返事は `302`（別の URL へ移ってほしいという返事）です。すぐ後にブラウザが詳細の URL を GET しています。Step 2 の `redirect` が働いた記録です。日時と `/projects/1/` の数字はあなたの画面と違うことがあります。

名前を `営業資料の整理` にしてステータスを「完了」にしたプロジェクトも 1 つ作っておきます。次の削除で使います。

#### 直す

一覧に戻り、`社内ポータルの改修` の行の「編集」を押します。見出しが「プロジェクトを編集」になり、名前の欄に `社内ポータルの改修` が入った画面が開きます。

![見出しがプロジェクトを編集で、今の名前と説明が入った編集画面](./screenshots/day18/project-edit.png)

名前の最後に `（第2期）` を足して「保存」を押します。詳細の画面に「プロジェクトが更新されました。」が出て、見出しも新しい名前に変わります。

#### 消す

一覧に戻り、`営業資料の整理` の行の「削除」を押します。「このプロジェクトを、中のタスクも一緒に削除します。取り消せません。」の小窓が出ます。

まず「キャンセル」を押します。何も起きず、行は 2 つのままです。ターミナルにも行は増えません。`confirm` が送るのを止めたのでサーバーには何も届いていません。

もう一度「削除」を押し、今度は「OK」を押します。一覧の上に「プロジェクトが削除されました。」が出て、`営業資料の整理` の行が消えます。

![緑の枠のお知らせと、1 行だけになった一覧](./screenshots/day18/project-deleted.png)

最後はアドレスバーで `http://127.0.0.1:5000/projects/1/delete/` を開きます。`Method Not Allowed` の画面が出れば正しい動きです。アドレスバーから開くのは GET で、`delete` は POST しか受けないからです。この画面は英語の白い画面のままです。Day 7 でアプリの見た目にそろえたのは 403・404・500 の 3 つだけで、405 は Flask が初めから持っている画面が出ます。リンクを開いただけでは消えないことをここで確かめられます。確かめたら Ctrl+C でサーバーを止めます。

#### 確認ポイント

- `/projects/` の右上に「新規プロジェクト」、各行に「編集」と「削除」のボタンが出る
- `/projects/create/` の見出しが「新しいプロジェクト」で、プロジェクト名の欄がある
- 「編集」を押して開いた画面の見出しが「プロジェクトを編集」になる
- 削除の小窓で「キャンセル」を押すと消えず、「OK」を押すと消える

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `/login` を開くと、ログイン画面にならずトップページに移る | 誰かでログインしたまま。`login` はログイン中の人をトップページへ送る | ナビの右端の名前を見る。`はなこ` ならそのまま進む。`taro` なら「ログアウト」を押し、はなこでログインし直す |
| `Address already in use` と `Port 5000 is in use by another program.`（起動したとき） | Step 4 で起動したサーバーが別のターミナルで動いたままになっている | 起動し直さずにそのままブラウザで開く。起動し直したいときは、そのターミナルで Ctrl+C を押して止めてから打つ |
| 作ったプロジェクトが一覧に出ない | Step 2 の `project.members.append(current_user)` の行が無い | 行を足してから、新しくもう 1 つ作る |
| 編集の URL（`/projects/<番号>/edit/`）を直接開くと「403 アクセスできません」の画面が出る | 別のユーザーで作ったプロジェクトの番号を打った。編集できるのは作った人と管理者だけで、そうでなければ一覧に編集のボタンも出ない | 今日の画面から作ったプロジェクトの番号で開く |
| 保存を押すと赤い枠で「プロジェクトの作成に失敗しました。」が出る | `commit` で失敗した。ターミナルに `Project creation failed:` で始まる行が出ている | その行の後ろの文を読む。`no such table` を含むなら `poetry run flask db upgrade` を打ち直す |
| `Method Not Allowed` の画面（削除のボタンを押したとき） | Step 6 の削除の `<form>` に `method="POST"` が無い | Step 6 のコードと見比べて足す |

### Step 8: git add と git commit でこの Day の終わりを残す（3分）

今日の変更を記録してから GitHub にも送ります。送る `git push` もこの Step で打ちます。

```text
git status
```

```text
On branch main
Your branch is up to date with 'origin/main'.

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   app/routes/project.py
	modified:   app/templates/project/list.html

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/templates/project/_form.html
	app/templates/project/edit.html
	app/templates/project/new.html

no changes added to commit (use "git add" and/or "git commit -a")
```

2 行目の `Your branch is up to date with 'origin/main'.` は Step 1 から出るようになった行です。「最後に GitHub から聞いた `main` と手元の記録が同じ」という意味です。

```text
git add .
git commit -m "プロジェクトの作成・編集・削除を作る"
```

```text
[main 92a787f] プロジェクトの作成・編集・削除を作る
 5 files changed, 152 insertions(+)
 create mode 100644 app/templates/project/_form.html
 create mode 100644 app/templates/project/edit.html
 create mode 100644 app/templates/project/new.html
```

`5 files changed` は書き換えた 2 つと新しく作った 3 つを合わせた数です。`create mode` の 3 行は今日作ったテンプレートです。先頭の 7 文字はあなたの画面では違う文字になります。

```text
git status
```

commit の後の `git status` の 2 行目は `Your branch is ahead of 'origin/main' by 1 commit.` に変わります。手元に GitHub へまだ送っていない記録が 1 つあるという知らせです。送ります。

```text
git push
```

```text
To https://github.com/<ユーザー名>/redmine-clone.git
   b1a3d19..92a787f  main -> main
```

Step 1 で `-u` を付けたので送り先を書かずに `git push` だけで送れました。`b1a3d19..92a787f` は「GitHub の `main` をこの記録からこの記録まで進めた」という意味です。7 文字の英数字はあなたの画面と違います。

```mermaid
flowchart LR
    A["今日の変更"] -->|git add . と git commit| B["手元の記録"]
    B -->|git push| C["GitHub の記録"]
```

#### 確認ポイント

- `git commit` の出力に `5 files changed` が出る
- `git push` の後の `git status` の 2 行目が `Your branch is up to date with 'origin/main'.` に戻る
- GitHub のリポジトリの画面を開き直すと `app/templates/project` の中に `_form.html` が並ぶ

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `5 files changed` ではなく `4 files changed` になる | どれかのファイルを保存していない | 保存してから `git add .` と `git commit` をもう一度打つ |
| `fatal: The current branch main has no upstream branch.` | Step 1 の `git push` で `-u` を付けなかった | `git push -u origin main` を打つ。次からは `git push` だけで送れる |
| `fatal: Authentication failed for` で始まる文 | macOS か Linux でトークンの期限が切れた、または貼ったトークンが違う（コピーし損ねた・別の文字を貼った） | Step 1 の手順でトークンを作り直し、聞かれたら新しいトークンを貼る |
| Windows で `fatal: Authentication failed for` で始まる文 | Git Credential Manager が覚えた認証が使えなくなった、または別の GitHub アカウントでサインインした | Step 1 のよくあるエラーの Windows の行のとおり、「資格情報マネージャー」で `git:https://github.com` を削除してから `git push` を打ち直す。別アカウントならリポジトリを作ったアカウントでサインインし直す |


## 今日手に入れたもの

GitHub に自分だけが読めるリポジトリを作り、Day 4 からの記録を送りました。今日の終わりの記録も `git push` で送ってあります。手元のパソコンが壊れても記録は GitHub に残ります。

アプリには作成・編集・削除の 3 つの画面がつながりました。作成と編集は入力欄の部品 `_form.html` を共有しています。名前を直せるのと消せるのは作った人と管理者だけです。削除は POST のボタンでしか動かず、押す前にブラウザが確かめます。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| GitHub | Git の記録をインターネット上で預かるサービス |
| リモートと `origin` | 手元のリポジトリから見た、別の場所のリポジトリ。`origin` はその URL に付けた呼び名 |
| `git push` | 手元にあってリモートに無い commit を送る命令。`-u` で送り先を覚えさせる |
| トークン | GitHub が発行する長い合言葉。macOS と Linux で Git の送信のパスワードの代わりに使う |
| `{% include %}` | 別のテンプレートの中身をその位置に差し込む Jinja の命令 |
| `obj=` | フォームの入力欄の最初の値を、オブジェクトの同じ名前の属性から取る指定 |

## 理解チェック

今日打った命令と出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. GitHub にリポジトリを作るときに README を追加しなかったのはなぜですか。**

A. 手元にはもう Day 4 からの記録があります。GitHub 側で README を足すと GitHub にだけある記録ができます。手元とつながらない記録が 2 本になり、`git push` が `! [rejected]` で断られます。

**Q2. `create` に `project.members.append(current_user)` が無いと作った人の画面はどうなりますか。**

A. プロジェクトはデータベースに入ります。それでも作った人の一覧には出ません。一覧を出す `list_projects` は自分がメンバーのプロジェクトだけを出すからです。

**Q3. 削除をリンク（`<a>`）ではなく POST のフォームにしたのはなぜですか。**

A. リンクは開くだけで GET が届きます。消す URL が GET で動けば、人から送られたリンクを開いただけで消えてしまいます。`delete` を POST だけに絞り、フォームのボタンを押したときにだけ消えるようにしました。フォームには `csrf_token` も入れます。だから別のサイトから勝手に送らせることもできません。

## 次回予告

明日の Day 19 ではタスクを作る画面と、タスクの詳細の画面を作ります。

今日作ったプロジェクトの中にタスクを足せるようになります。本番で Cookie を HTTPS の通信にだけ付ける設定も足します。

---

## 次に読むもの

- 前の日: [Day 17](./day17_プロジェクトの一覧と詳細テンプレートフィルター.md)
- 次の日: [Day 19](./day19_タスクの作成・詳細と本番でCookieをHTTPSに限る設定.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 18: プロジェクトの作成・編集・削除と、GitHub への push |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
