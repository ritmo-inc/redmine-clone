# PR #145 の画面の変更の証拠（2026-11-01）

撮ったときの head: `8fd99c0fdfa8fc1b3d6a4f8c57c8963fce3ad72b`（branch `claude/redmine-clone-teaching-material-ewgl8o`）

動画（webm）と、最後の画面の PNG が、流れごとに1組ずつある。画面の上の黄色い帯に、手順の番号・何をするか・どうなるはずか・今の URL を出し、結果が出たら帯を ✅／❌ つきの結果に書き換えている。

このフォルダは `material/**`（scaffold-manifest.json の除外）に入るので、販売 ZIP には入らない。

## 撮り方

```bash
S=<作業用のフォルダ>
git archive 8fd99c0fdfa8fc1b3d6a4f8c57c8963fce3ad72b | tar -x -C $S/app
cd $S/app
export DATABASE_URL=sqlite:///$S/evidence.db SECRET_KEY=evidence-secret-xyz
flask --app app:create_app db upgrade
flask --app app:create_app seed          # admin@example.com / Admin123!、user1@example.com / User123! など（app/seed.py）
PORT=$(python3 scripts/loop-runner/loop_runner.py free-port)
PORT=$PORT gunicorn -c gunicorn.conf.py "app:create_app()"   # 本番と同じ起動。CSRF は有効
node record.js http://localhost:$PORT <出力フォルダ> 8fd99c0fdfa8fc1b3d6a4f8c57c8963fce3ad72b
```

- `record.js` はこのフォルダに入れてある。Playwright 1.63（Node）の Chromium、`locale: ja-JP`、画面 1280x720、`recordVideo` で録った
- gunicorn は本番の設定なので `SESSION_COOKIE_SECURE` が有効になる。Chromium は `http://localhost` を安全な接続と見なして Secure の Cookie を送るので、`localhost` で開いた
- 各手順の判定の結果は `results.json` にある（18件とも ok: true）

## ファイルと、何を示すか

| ファイル | 示すこと | 対応するコード（head 8fd99c0 の行） | 結果 |
|---|---|---|---|
| `01_login_next.webm` / `.png` | (a) `/login?next=/profile` でログインすると `/profile` に着く。(b) `/login?next=////evil.example/` でログインすると、外のサイトではなく `/` に着く。(c) `page.on('response')` で見たログインの応答の Location ヘッダーは、(a) が `/profile`、(b) が `/` | `app/routes/user.py:72-79`（`/` で始まり、`//` で始まらず、`\` を含まず、表示できない文字を含まないときだけ next を使う） | ✅ |
| `02_profile_name_length.webm` / `.png` | プロフィールの名前に51文字（「あ」×51）を入れて保存すると「名前は50文字以内、メールアドレスは120文字以内で入力してください。」が出る（HTTP 200）。読み直しても名前は `user1` のまま | `app/routes/user.py:112-117`（`edit_profile` の長さの検査） | ✅ |
| `03_admin_edit_duplicate_name.webm` / `.png` | admin が user2 の名前を `user1`（別の人の名前）に変えると「このユーザー名は既に使用されています。」が出る（HTTP 200、500 にならない）。読み直しても `user2` のまま | `app/routes/user.py:213-219`（`edit_user` の重複の検査。比べる相手から外すのは、編集される人 `user.id`） | ✅ |
| `04_search.webm` / `.png` | (a) `/search/?date_to=9999-12-31` が 200 で開く。(b) `/search/?keyword=タスク&priority=abc` は 200 で、フォームが出て結果は0行。(c) `/search/?keyword=タスク` で、シードのタスク1・タスク2 の2件が出る | `app/routes/search.py:22`（URL の値をフォームに入れる）、`app/routes/search.py:35`（`form.validate()` が選択肢に無い値を断る）、`app/routes/search.py:111`（終了日を `time.max` と組み合わせて比べる）、`app/forms/search.py:39`・`64`（優先度の選択肢と日付の欄） | ✅ |
| `05_project_delete.webm` / `.png` | タスクが2件あるテストプロジェクト1 の詳細で「削除」を押すと、確かめのダイアログ「このプロジェクトを、中のタスクも一緒に削除します。取り消せません。」が出る。1回目はキャンセルして詳細画面のまま。2回目に OK すると「プロジェクトが削除されました。」が出て一覧から消え、「タスク」で検索してもタスク1・タスク2 は出ない（DB にも残っていない） | `app/templates/project/detail.html:18`（確かめの文）、`app/models/project.py:63`（`cascade="all, delete-orphan"` でタスクも消える） | ✅ |
| `06_project_list_delete.webm` / `.png` | user1 でプロジェクト一覧（`/projects/`）を開き、テストプロジェクト2 の行の「削除」を押すと、確かめのダイアログ「このプロジェクトを、中のタスクも一緒に削除します。取り消せません。」が出る。1回目はキャンセルして一覧に残る。2回目に OK すると「プロジェクトが削除されました。」が出て一覧から消える。削除の前に「タスク3」で検索すると1行出ていたのが0行になり、タスク3 の URL（`/tasks/3/`）は 404 になる（DB にも残っていない） | `app/templates/project/list.html:22`（一覧の確かめの文）、`app/models/project.py:63`（`cascade="all, delete-orphan"`） | ✅ |
| `07_profile_email_length.webm` / `.png` | user1 のプロフィール編集で、(a) メールアドレスにちょうど120文字（`"a"×108+"@example.com"`）を入れると「プロフィールを更新しました。」で保存され、読み直すと120文字のまま入っている。(b) 121文字（`"a"×109+"@example.com"`）だと「名前は50文字以内、メールアドレスは120文字以内で入力してください。」が出て（HTTP 200）、読み直してもメールは (a) の120文字のまま。(c) 名前にちょうど50文字（「あ」×50）は保存される。(d) 51文字（「あ」×51）はエラーで、読み直しても50文字のまま | `app/routes/user.py:112-117`（`edit_profile` の長さの検査） | ✅ |
| `08_admin_edit_length.webm` / `.png` | admin が user2 を編集して、(a) 名前に51文字（「い」×51）→ エラー、(b) メールに121文字（`"c"×109+"@example.com"`）→ エラー。どちらも HTTP 200 で、読み直すと名前 `user2`・メール `user2@example.com` のまま。(c) 名前50文字・メール120文字（`"c"×108+"@example.com"`）→「ユーザー情報を更新しました。」で `/user/<id>` へ移り、読み直すと両方とも送った値が入っている | `app/routes/user.py:206-211`（`edit_user` の長さの検査） | ✅ |
| `09_register_email_length.webm` / `.png` | (a) `/register` のメールの欄には `maxlength="120"` が付いていて、ブラウザでは120文字で止まる。その maxlength を外して121文字（`"b"×109+"@example.com"`）で登録すると、HTTP 200 で登録画面のまま、メールの欄に WTForms の「Field cannot be longer than 120 characters.」が出る。そのメールでログインすると「メールアドレスまたはパスワードが正しくありません。」で断られる（ユーザーは作られていない）。(b) 120文字（`"b"×108+"@example.com"`）なら `/login` へ移り「アカウントが正常に作成されました。ログインしてください。」が出て、そのメールでログインできる | `app/forms/user.py:31`（`RegistrationForm.email` の `Length(max=120)`。これが欄の `maxlength="120"` にもなる） | ✅ |


06 を user1 で撮ったのは、プロジェクト一覧が自分がメンバーのプロジェクトだけを出すため（`app/routes/project.py:33`）。テストプロジェクト2 は user1 が作り、メンバーにも入っている。admin はメンバーではないので、admin の一覧には出ない。

07〜09 は 01〜06 のあとに同じ DB で続けて撮った。07 で user1 のメールを `"a"×108+"@example.com"` に変えるので、08 と 09 の120文字のメールは、重複の検査に当たらないよう `c` と `b` で作った。09 の121文字は、ブラウザの `maxlength` があるとそもそも送れない（Playwright の `fill` も120文字で切る）。だから欄から `maxlength` を外して送り、ブラウザを通さずに送られたときのサーバーの検査を見ている。WTForms の長さのエラーは英語のまま出る。
