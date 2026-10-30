# Render の build と起動を手元で再現した記録（Phase 3.5 検証3）

実行日・取得日: 2026-10-30。対象は修正前 `b7e597d`（Phase 3 の最後の commit。render.yaml・poetry.toml・init_db.py・pyproject の Python は develop と同じ）と、
修正後 `36bbc90`（render.yaml・poetry.toml を直した C-PROD）。作業ツリーではなく `git archive <commit>` のコピーで実行した。
8回とも、証跡を写す仕組みを直した `5ca5680` の `render_smoke.sh` で取り直した（Phase 3.5 の独立検証で、PID と作業ツリーの確認が repo の証跡に無いと指摘されたため。結果は最初の8回と同じ）。

## 結論

<!-- results:begin -->
- **修正前（b7e597d）は build の4行目 `poetry install --no-dev` で止まる**。(b) で実際に動いたのは、2行目の `pip install poetry` が venv に入れた 2.5.1（Render 既定の 2.1.3 は PATH で venv の後ろなので使われない。`build-4.txt` は 2.5.1 の出力）。Render 既定の 2.1.3 そのもので同じ引数を `--dry-run` で渡した (b'') も「The option "--no-dev" does not exist」で rc=1（`before/<スキーム>/b2-render-poetry.txt`・`before-renderlayout/<スキーム>/b2-render-poetry.txt`）。どちらの版が動いても4行目で止まる。6行目の `python init_db.py` も依存が無く失敗し、startCommand は `gunicorn: command not found`。Postgres のテーブルは0本。
- `--no-dev` だけを `--only main` に替えた修正前（診断用の変種 88b0c05。commit-tree で作った dangling commit で、ブランチには無い）は build が通るが、アプリは Postgres の URL を捨てて `sqlite:///…/instance/site.db` に書く（Postgres は0本、SQLite に user 4・project 2・task 3）。`/health` は 404 で、admin の主要 URL 20件のうち 7件が 500。**今の develop がもし動いていても、データはデプロイのたびに消える SQLite に入っていた**ことになる（Render で観測したわけではない）。
- **修正後（36bbc90）は build の全行が rc=0**、`poetry config virtualenvs.create` は `false`、`which python gunicorn` と `poetry env info -p` と `sys.prefix` は同じ venv、`import psycopg` は 3.3.6（binary）。startCommand の `flask db upgrade` で a746d6870e5f が当たり、`/health` 200、HTTP 24/24 が 200、Playwright の DOM 24件で失敗0。アプリの engine は `postgresql+psycopg://…`（driver psycopg）で、psql で `user 4 / project 2 / project_members 4 / task 3 / alembic_version 1`。**`postgres://` と `postgresql://` の両方で同じ結果。**
- グローバルの poetry 設定の diff は全実行で0（各 `<label>/global-diff.txt` が空）。作業ツリーの `git status` は8回とも実行の前後で同じ（`worktree-before.txt`・`worktree-after.txt` はどちらも空、`worktree-diff.txt` も空。証跡は8回すべてが終わってから写した）。起動したプロセスグループは16回（8回×2スキーム）とも `pgrep -g` で0件（`<label>/<スキーム>/stop.txt`。止める直前のプロセスは `procs-before-stop.txt`）、Postgres の postmaster の PID は8回とも消えた（`<label>/stop.txt`。`kill -0` と `ps -p` の結果）。

### venv の置き方による違い（POETRY_VIRTUALENVS_CREATE が効く場面）

Render の venv が build のときに有効（VIRTUAL_ENV）かは docs に無い。docs にあるのは `VENV_ROOT /opt/render/project/src/.venv` だけ。そこで3通りで試した。

| 置き方 | 修正前の変種（create は poetry.toml の true） | 修正後（create は環境変数の false） |
|---|---|---|
| A. venv を有効にする（VIRTUAL_ENV あり、`$RUN/<s>/venv`） | 有効な venv に入る（「activated virtual environment … never create a new virtual environment」のとおり）。build・起動とも通る | 有効な venv に入る。全部通る |
| B. 有効にせず、venv をリポジトリの外に置き PATH の先頭にだけ置く | Poetry が `src/.venv` を新しく作ってそこへ入れ、PATH の python からは見えない。`init_db.py` が失敗し、`gunicorn: command not found`（**プランの 9c の予想どおり**） | Poetry が自分の Python（3.13.17）を使おうとして「Current Python version (3.13.17) is not allowed by the project (>=3.14,<3.15)」で失敗。docs の「otherwise it will install dependencies into the systems python environment」のとおり |
| C. Render と同じ置き方（venv を `src/.venv` に置き、`VENV_ROOT`、build に `CI=true`、起動に `GUNICORN_CMD_ARGS=--preload --access-logfile - --bind=…`。VIRTUAL_ENV は無し） | `src/.venv`（= Render の venv）に入り、build・起動とも通る | `src/.venv` に入り、全部通る（HTTP 24/24、DOM 失敗0、`--preload` でも動く） |

- 読み取れること: Render の docs どおりの置き方（C）なら、`virtualenvs.create` が true でも false でも入れ先は `src/.venv` で同じになる。B のように venv が `{project-dir}/.venv` に無く有効でもない環境では、true だと別の venv ができて gunicorn が見えず、false だと Poetry 自身の Python に入れようとする。どちらも壊れ方が違うだけで動かない。
- **残るリスク:** 修正後でも B では build の2行目 `poetry install --only main` が rc=1 になる（`after-novenv/<スキーム>/build-rc.txt`・`build-2.txt`）。Render の docs どおりの C では通るが、Render の build のときに venv が有効か、venv が `src/.venv` にあるかは docs で確かめられていない。PR 本文の「マージ後に確かめること」に入れ、マージ後のビルドログの2行目（install の出力に入れ先の venv が出る）で確かめる。
- そのため `POETRY_VIRTUALENVS_CREATE=false` は、C の環境で結果を変えるものではなく、**`poetry config` の行（効かない上にグローバル設定へ書き込む）を消しても venv を新しく作らせないための指定**として残した。Render の実際の build がどれに当たるかは、マージ後のビルドログ（1行目の `poetry --version` と install の出力）で確かめる。
<!-- results:end -->

## 一次ドキュメント（取得日はすべて 2026-10-30）

| 確かめたこと | 出典 | 記述 |
|---|---|---|
| (i) Render が Poetry を用意するか | https://render.com/docs/poetry-version | 「It's automatically included in Render's native Python runtime.」。poetry.lock の有無で入るかどうかが変わる、という記述は無い |
| (ii) 版の指定と既定 | 同上 | 「set your service's POETRY_VERSION environment variable to any version number that's compatible with your Python version」。既定は 2025-06-12 以降に作ったサービスで 2.1.3、それより前は 1.7.1 / 1.1.x / 1.0.x |
| (iii) Render の Poetry と `pip install poetry` のどちらが PATH で先か | poetry-version・python-version・troubleshooting-python-deploys・environment-variables | **記載なし**（未確認） |
| Render の Python の venv | https://render.com/docs/environment-variables | Python 3 の既定の環境変数に `VENV_ROOT /opt/render/project/src/.venv`、`GUNICORN_CMD_ARGS --preload --access-logfile - --bind=0.0.0.0:10000`、`CI true (build time only)`。venv が build のときに有効（VIRTUAL_ENV）になっているかは**記載なし** |
| PYTHON_VERSION | https://render.com/docs/python-version | 「You must specify a fully qualified version」「You can specify any released version from 3.7.3 onward」。既定は 3.14.8 |
| preDeployCommand | https://render.com/docs/deploys | 「The pre-deploy command is available for paid web services, private services, and background workers.」 |
| ヘルスチェックの失敗 | https://render.com/docs/health-checks | 「If this condition is not met within 15 minutes, Render cancels the deploy and continues routing traffic to your service's existing instances.」 |
| Free の web service の Shell | https://render.com/docs/ssh 、https://render.com/docs/free | Shell の表で「Free web service ❌ ❌」。Free は「Shell access via SSH or the Render Dashboard」を使えない |
| Poetry の設定の優先順 | https://python-poetry.org/docs/configuration/ （Configuration sources） | 「1. Environment variables (for example, POETRY_VIRTUALENVS_CREATE) 2. The local poetry.toml file 3. The global config.toml file 4. The setting's default value」 |
| `virtualenvs.create` | 同上 | false のとき「If it detects an already enabled virtual environment or an existing one in … {project-dir}/.venv it will install dependencies into them, otherwise it will install dependencies into the systems python environment.」。また「If Poetry detects it's running within an activated virtual environment, it will never create a new virtual environment, regardless of the value set for virtualenvs.create.」 |
| `--no-dev` | https://github.com/python-poetry/poetry/blob/main/CHANGELOG.md （2.0.0） | 「Remove deprecated CLI options and methods」。実物では、2.5.1 は build の4行目（`before/<スキーム>/build-4.txt`）、2.1.3 は (b'') の `--dry-run`（`before/<スキーム>/b2-render-poetry.txt`）で「The option "--no-dev" does not exist」 |

## 版を指定する場所の決定

(i) と (ii) が docs で確かめられたので、プランの分岐の「Render が Poetry を自動で入れ、POETRY_VERSION で版を指定できる場合」を採った。
envVars に `POETRY_VERSION=2.5.1` を足し、buildCommand の `pip install poetry`（と `pip install --upgrade pip`）を消した。
(iii) は docs に無いので、buildCommand の1行目に `poetry --version` を置き、Render のビルドログで実際に動いた版が読めるようにした。
2.5.1 にしたのは、poetry.lock をこの版で作り直したため（app-triage.md の「Python と Poetry の版」）。手元の `.tool-versions` と CI（ci.yml の `--version 2.5.1`）も同じ版。

## 手順

スクリプトは `render-build/tools/`（実行したものの写し。Python の2本は lint の対象から外すため `.py.txt` にした）。
`render_smoke.sh` の `NO_VIRTUAL_ENV`・`RENDER_LAYOUT` は B・C を試す切り替え（付けなければ A）。8回とも `5ca5680` の版で実行した。
診断用の 88b0c05 は `git commit-tree` で作った、どのブランチにも属さない commit（`git cat-file -p 88b0c05` で中身を見られる。`git gc` で消える）。

| 手順 | やったこと |
|---|---|
| (0) 隔離 | `df -h / /mnt/e`（`/` の空き 27G。この環境には `/mnt/e` が無く、df は rc=1。`ls -d /mnt/e` の「No such file or directory」と一緒に `df.txt` に残した）。作業ツリーの `git status --short` を取る（`worktree-before.txt`）。実行ディレクトリ `$RUN`（scratchpad の `p35/smoke-<日時>-<label>`）を毎回新しく作る。build と起動は `env -i` で始め、`HOME`・`POETRY_CONFIG_DIR`・`XDG_*` を `$RUN/<スキーム>/` の下、`POETRY_CACHE_DIR`・`PIP_CACHE_DIR` を `$RUN/cache/` に向けた。元の環境の `poetry config --list` を前後で取った（`before-global.txt`・`after-global.txt`） |
| (a) venv | uv で素の venv を `--seed`（pip 入り）で作る。修正前は `PYTHON_VERSION` と同じ 3.11.11、修正後は 3.14.6。`sys.prefix` が venv を指すことを確かめ、違えば中止 |
| (a') Postgres | `/usr/lib/postgresql/16` の initdb・pg_ctl を `$RUN/pg` で使う。root では initdb できないので `unshare --user --map-user=1000 --map-group=1000` で起動した。DB は `smoke_postgres` と `smoke_postgresql` |
| (a'') envVars | render.yaml の `services[0].envVars` を yaml で読み、`value` はそのまま、`fromDatabase` は手元の URL（スキームは `postgres://` と `postgresql://` の2通り）、`generateValue` は `secrets.token_hex(32)`。それ以外の形なら中止。`PYTHON_VERSION` と venv の版が一致することを assert。一覧は `envvars.txt`（パスワードと SECRET_KEY は伏せた） |
| Render の Poetry の代わり | `POETRY_VERSION` があればその版（2.5.1）、無ければ Render の既定（2.1.3）を、PATH の venv の後ろに置いた |
| (b) build | buildCommand を書かれた順に1行ずつ別の `bash -c` で実行し、失敗しても次の行へ進めて rc を残した（`build-rc.txt`） |
| (b') 環境 | `which python gunicorn poetry`・`poetry --version`・`poetry env info -p`・`poetry config virtualenvs.create`・`sys.prefix`・`import flask_migrate`・`import psycopg`・`import psycopg2`・`.venv` の有無（`b-env.txt`） |
| (b'') Render の Poetry | build の `poetry install` の行を、Render が入れる版（`POETRY_VERSION`、無ければ既定 2.1.3）の `render-bin/poetry` で同じ引数に `--dry-run` を足して実行する（何も入れない）。(b) で動くのは PATH で先に見つかった poetry なので、Render 自身の版で引数が通るかは別に取った（`b2-render-poetry.txt`） |
| (d) 起動 | startCommand を `setsid` で新しいプロセスグループとして起動（`PORT` を渡す） |
| (e) DB と HTTP | `flask db upgrade`・`flask db current`・`flask seed`・アプリが使う engine の URL とドライバ（`e-db.txt`）。HTTP は urllib で匿名3件と admin で20件（`http.json`）、Playwright で同じ24件の DOM（`dom.json`）。psql で public スキーマの全テーブルの行数（`psql-counts.txt`。SQLite に書いていればその行数も） |
| (f) 後始末 | 止める直前のプロセスグループを `ps -g` で記録し（`procs-before-stop.txt`）、そのグループだけを TERM で止め、`pgrep -g` で0件を確認（`<スキーム>/stop.txt`）。Postgres は同じ unshare で `pg_ctl stop` し、postmaster の PID が `kill -0` と `ps -p` で消えたことを確認（`stop.txt`）。グローバルの poetry 設定の diff（`global-diff.txt`）と、作業ツリーの `git status --short` の前後（`worktree-before.txt`・`worktree-after.txt`・`worktree-diff.txt`）を比べた |

## 確かめられなかったこと

- Render の build 環境そのもの（PATH の順番、venv が有効になっているか、Render が入れた Poetry がどの Python で動くか）。手元では3通りの形（上の表）で試しただけ。B の形なら修正後も build の2行目で失敗するので、マージ後のビルドログで確かめる項目として PR 本文に残す。
- Render が実際に渡す `DATABASE_URL` のスキーム。docs は `postgresql://` だが、`postgres://` でも同じ結果になることを両方で確かめた。
- 今の Render のデプロイの成否（GitHub の deployments・statuses API は 403。下の節）。
- `flask db downgrade`（settings.json の deny に当たる）。

## 実行の一覧（証跡は `render-build/<label>/<スキーム>/`）

| label | commit | 置き方（上の表） | Python | Render の Poetry の代わり |
|---|---|---|---|---|
| `before` | b7e597d | A | 3.11.11 | 2.1.3（POETRY_VERSION 無し＝既定） |
| `before-renderlayout` | b7e597d | C | 3.11.11 | 2.1.3 |
| `before-onlymain` | 88b0c05（b7e597d の render.yaml の `--no-dev` だけを `--only main` にした診断用） | A | 3.11.11 | 2.1.3 |
| `before-onlymain-novenv` | 88b0c05 | B | 3.11.11 | 2.1.3 |
| `before-onlymain-renderlayout` | 88b0c05 | C | 3.11.11 | 2.1.3 |
| `after` | 36bbc90 | A | 3.14.6 | 2.5.1（POETRY_VERSION） |
| `after-novenv` | 36bbc90 | B | 3.14.6 | 2.5.1 |
| `after-renderlayout` | 36bbc90 | C | 3.14.6 | 2.5.1 |

envVars の修正前後の差（`render-build/envvars-postgresql.diff.txt`。`postgres` も同じ）:

```diff
< PYTHON_VERSION	value	3.11.11
---
> PYTHON_VERSION	value	3.14.6
> POETRY_VERSION	value	2.5.1
> POETRY_VIRTUALENVS_CREATE	value	false
```

各ファイル: `envvars.txt`（キー・種類・手元で与えた値）、`a-venv.txt`（sys.prefix と which）、`build-rc.txt`（各行の rc）、`build-N.txt`（各行の出力の抜粋）、
`b-env.txt`（(b') の記録とドライバの import）、`b2-render-poetry.txt`（Render の Poetry での `--dry-run`）、`procs-before-stop.txt`・`stop.txt`（止める前のプロセスと止めた後の `pgrep -g`）、`start.txt`、`e-db.txt`（upgrade・current・seed・engine の URL とドライバ）、`http.json`、`dom.json`（`after` と `after-renderlayout` だけ。修正前はサーバーが起動しないか、診断用なので撮っていない）、
`psql-counts.txt`、実行全体の `df.txt`、`before-global.txt`・`after-global.txt`・`global-diff.txt`（空＝diff 0）、`stop.txt`（Postgres の PID と作業ツリーの比較の結果）、`worktree-before.txt`・`worktree-after.txt`・`worktree-diff.txt`。

## 今の本番のデプロイ状態（GitHub、読み取りのみ。2026-10-30）

| API | 結果 |
|---|---|
| `gh api repos/ritmo-inc/redmine-clone/deployments` | 403「Resource not accessible by integration」 |
| `commits/develop/status` | 403 |
| `environments` | プロキシで 403 |
| `commits/develop/check-runs` | 0件 |
| `commits/develop/check-suites` | 16件すべて `queued`・conclusion 無し（`render` を含む。head は 3a1aa37、2026-10-28） |

**Render のデプロイの成否は GitHub からは見えない（未確認）。** 上の再現から言えるのは、今の develop の buildCommand は Render 既定の Poetry 2.1.3 でも 2.5.1 でも4行目で失敗する、ということだけ。
Render が buildCommand の途中の行の失敗で build を止めるかどうか（スクリプト全体の rc を見るのか）は docs で確かめていない。
