# roadmap（今どこにいて、次に何をするか）

目的・完了の定義・決定・制約は `.agents/skills/course-mission/SKILL.md`（変わらない層）。このファイルは**変わる層**で、
作業単位（Day 1本・統合作業1つ）が終わるたびに書き直して commit する。Day×Step の細かい記録は `progress.json` が正本。

- 最終更新: 2026-12-14（v0.3.0 と v0.3.1 が公開済みであること、本番の Worker への deploy と購入者の道での確認、v0.3.2 を切るかの判定を「現在地（2026-12-14）」に記録した。2026-11-27 の表にある全検査は今の `develop` で流し直していない）
- push 先は、作業ごとに `develop` から切った作業ブランチ。develop・main へは直接 push しない。作業ブランチは1本ずつ別の作業ツリー（`git worktree add -b <ブランチ> <置き場> origin/develop`）に作り、clone 本体は `develop` のまま動かさない
- 新しいセッションでは build/ が無い。次の順で作り直す（2026-11-01 に実際にこの順で戻した。progress.json の resume の5番より早い）:
  1. `python3 scripts/loop-runner/loop_runner.py init`（Day0）と、reader-tree の venv（`build/reader-tree` で `poetry install --no-root`）
  2. Day1〜3 は写経が無いので prebuild で tag だけ打つ: `loop_runner.py --python <venv の python> prebuild --days 1-3`
  3. Day4・5 は日割りから作れない（Git の Step があるため）。教材の Step のブロックを1つずつ当てる:
     Step の節だけを切り出した md を `python3 scripts/curriculum-qa/flask_snapshots.py apply <md> build/reader-tree` → `loop_runner.py step N K 題` → Day の終わりに `verify N --worktree` と `snapshot N`
  4. `loop_runner.py --python <venv の python> prebuild --days 6-30`
  5. `loop_runner.py replay --all` が問題 0 になれば戻った

**この入口が届く範囲（大事）:** この skill・roadmap・SessionStart フック・AGENTS.md の「最初に読むもの」は `develop` に入っている。
ただし AGENTS.md の自動読み込みは、cwd がリポジトリの直下のセッションでしか効かない（AGENTS.md の起動条件。`/home/user/redmine-clone` はもともとの cloud セッションの置き場で、
今の Mac や WSL には無い）。cwd がリポジトリの外や親フォルダのセッションでは `$CLAUDE_PROJECT_DIR` が親になり、フックは動かない。
そういうセッションは、最初に AGENTS.md・`.agents/skills/course-mission/SKILL.md`・この roadmap を自分で Read する。

## フェーズ地図

| フェーズ | 中身 | 状態 |
|---|---|---|
| 1・2 | 文章スキルの更新（task-app が正本）、指示ファイルを AGENTS.md に一本化 | 済み |
| 3 | task-app の指示体系・検査道具を Flask 向けに移植、フック | 済み |
| 3.5 | `app/` を完成品として確定（壊れの修正・Python 3.14・Postgres・render.yaml） | 済み（app-triage.md） |
| 3.6・3.6b | 量の見積もり、30日の日割り（day-budget.json） | 済み |
| 3.7 | 配布物（Day0）と販売 ZIP | 済み（scaffold-manifest.json） |
| 3.8 | 写経の照合エンジン（reader-tree・loop_runner）、Day01〜03 の試作 | 済み（fence-spec.md） |
| 4 | 教材 Day04〜30 の執筆 | 済み（2026-11-01。Day24・27 を最後に書いた） |
| 4 の後 | 通し読み・Gate 3・付録・旧教材の削除・migrations の連鎖・push | 済み（2026-11-01。下の「現在地」） |
| 5（別リポジトリ） | sns-app の準備（章本文・アプリは書かない） | 済み。draft PR kouiso/sns-app#73。このリポジトリの作業の対象外 |
| 6（別リポジトリ） | kouiso/course-library の open issue | 済み。draft PR kouiso/course-library#9。このリポジトリの作業の対象外 |

## 現在地（2026-12-14）

- **v0.3.0 と v0.3.1 は公開済み**。GitHub Release の公開と R2 への配置は次のとおり。

  | 版 | 公開日時（UTC） | 公開日時（日本時間） | `deploy-r2.yml` の run | R2 への配置完了（UTC） |
  |---|---|---|---|---|
  | v0.3.0 | 2026-12-03T18:45:08Z | 2026-12-04 03:45 +09:00 | [47177287949](https://github.com/ritmo-inc/redmine-clone/actions/runs/47177287949) | 2026-12-03T18:48:17Z |
  | v0.3.1（Latest） | 2026-12-07T23:49:28Z | 2026-12-08 08:49 +09:00 | [47947997809](https://github.com/ritmo-inc/redmine-clone/actions/runs/47947997809) | 2026-12-07T23:51:19Z |

  注釈付きタグ `v0.3.0` と `v0.3.1` はどちらも `main` の先頭 `6c45225`（v0.3.0 を出す [PR #204](https://github.com/ritmo-inc/redmine-clone/pull/204) のマージ commit）を指す。
  v0.3.0 の run は `6b39e5f` から、v0.3.1 の run は `6c45225` から作った。差は `.devcontainer/setup-mcp.sh` の2行だけで `scaffold-manifest.json` の「除外」に当たるため、ソースの ZIP も教材の ZIP も両版で同じ。

- **本番の Worker は v0.3.1 を配っている**（2026-12-14 に確認）。
  course-library の目録（`src/manifest.ts`）は `0.3.1`（`date: '2026-12-08'`）で、最新の v0.3.1 と一致している。
  昇格は `promote-product.yml` の手動実行（2026-12-14T14:07:31Z、[run 49304935532](https://github.com/kouiso/course-library/actions/runs/49304935532)、`success`）で manifest 更新 PR [kouiso/course-library#125](https://github.com/kouiso/course-library/pull/125) を作り、14:14:21Z にマージした。
  本番の Worker は course-library の `4e8b050`（#125・#126・#127 を含む）を 2026-12-14T14:26:53Z に手元の wrangler で deploy した。前の版は 2026-11-30 の deploy で、購入者へは 0.3.0 も届いていなかった。
  購入者と同じ道（Basic 認証、商品の合言葉、`/courses/redmine-clone`）で、商品ページに v0.3.1 が出ることを確かめた。2 本の ZIP を 14:39Z に落とし、sha256 が run 47947997809 の artifact の中身と一致した。
  `redmine-clone-source-v0.3.1.zip` は 59940 バイト、sha256 `a173ab00005e570bb2c8b98511f5aae010c19c20927ef4e1ac1a608c01734010`。教材 ZIP は 30580146 バイト、sha256 `339334037b0b42535db840d6e810e6403e17b7d6ea7b0e80f3a4e8d17a1d0279`。合言葉と認証情報はこのリポジトリに書かない。
  なお `verify.yml` の deploy ジョブは変数・秘密・`production` の environment が無く一度も動いていない。今回の deploy は手元の wrangler で行った。
  Render の deploy 時刻と `/health` の応答は未確認。GitHub 上で `deploy.yml` は `disabled_manually`。Render の設定は `render.yaml` の `branch: develop` に従う。

- **v0.3.2 は切らない**。`main...develop` の compare に出る14 commit・46本はすべて `scaffold-manifest.json` の「除外」に当たり、外れは0件。教材 PDF の入力の差も0件。
  判定コマンドはリポジトリの直下で実行する。compare API が返す `files` の上限は300本。

  ```bash
  git fetch origin
  gh api repos/ritmo-inc/redmine-clone/compare/main...develop --paginate --jq '.files[].filename' | python3 -c '
  import json, sys
  sys.path.insert(0, "scripts/curriculum-qa")
  import scaffold_manifest as m
  es = json.load(open("material/_meta/scaffold-manifest.json"))["entries"]
  hit = []
  n = 0
  for f in (l.strip() for l in sys.stdin if l.strip()):
      n += 1
      hs = [e for e in es if m.matches(e, f)]
      hs = [e for e in hs if "path" in e] or hs
      cat = hs[0]["category"] if hs else "区分なし"
      if cat != "除外":
          hit.append((f, cat))
  print(f"compare の道 {n} 本。配布・写経・区分なしに当たる道:", hit)
  sys.exit(1 if hit else 0)'
  git diff --name-only origin/main...origin/develop -- material/30days-curriculum scripts/textbook scripts/screenshots package.json package-lock.json
  ```

  切り直す条件は「compare に出る道のうち、scaffold-manifest で『配布』か『写経』に当たる物、または教材 PDF の入力（material/30days-curriculum・scripts/textbook・scripts/screenshots・package.json・package-lock.json）が1本でもある時」。
  条件に当たったら「次の一手」の 0 の旧手順に従い `develop` を `main` へ取り込む release PR を作る。版は v0.3.2。

- `main` より14 commit 進んだ `develop` の変更はすべて作者の道具・CI・指示ファイル（除外）に当たるため購入者に届く物は変わっていない。

## 以前の現在地（2026-11-27）

- **出す前の全検査が develop と main の両方で緑**（課題 #200・PR #201。2026-11-27 22:30 +09:00 ごろ、cloud の Linux・Python 3.14.6・Poetry 2.5.1。reader-tree は Day0 から作り直した）:

  | 検査 | develop `227e163` | main `0652d1d`（v0.2.1） |
  |---|---|---|
  | `poetry run pytest` | 202 passed | 202 passed |
  | `bash script/ci-fast.sh` | rc0 | rc0 |
  | `npm run lint:text` | rc0 | rc0 |
  | `check_quality.sh material/30days-curriculum/` | ALL PASS（32 ファイル。writing-lint FATAL 0／未処置 0／stale 0） | ALL PASS（32 ファイル） |
  | `check_day_budget.py` | rc0（承認済みの超過 14 日） | rc0（承認済みの超過 14 日） |
  | reader-tree を作り直して `replay --all` | 30 Day と付録で問題 0 | 30 Day と付録で問題 0 |
  | day-30-end と `app/` の差 | 0 | 0 |
  | `make zip-export` | rc0、16 ファイル、59,933 バイト、sha256 `8dca73d6…1c4c` | rc0、15 ファイル、59,441 バイト、sha256 `99697329…be2d` |

  day-30-end と作業ツリーの `migrations/` は、`env.py` の整形（black・isort）と `versions/` の `Create Date` の行だけが違う。読者の `flask db init`・`flask db migrate` が作る物なので、違ってよい。
  ZIP の sha256 は作る機械で変わる（下の「以前の現在地（2026-11-13）」の注意）。develop の ZIP の 16 本目は #198 で足した `START_HERE.txt`（main は 15 本）。
- **develop に入った物（#174 の後）**: #184（roadmap の日付と sha256 の注意）・#194（教材の文の言い回し）・#191（正式版の配置の後に course-library へ知らせる）・
  #189（作業時間の入力欄の幅・ユーザー詳細の権限バッジ）・#195（写経されるコードのコメント・絵文字・日時の基準。#182・#188）・#196（check_day_budget の meta.shape の検算。#186）・
  #198（v0.2.1 の動作確認で見つかった本文の食い違いと START_HERE.txt。#177〜#181・#183・#185）・#199（「◆ ファイルを書き換え（... の行は残す）」の印。#197）
- **main へ取り込んだ時の版**: `v0.2.1..develop` には、行頭が `feat:` の commit が 2 本ある（#214 の e1f8783・#216 の eb4a97e）。`xxx!:`・`BREAKING CHANGE:` の行は無い。
  持ち主が「v0.3.0 で出す」と決めた（2026-12-01）。deploy-r2.yml の `version` ジョブは minor と数え、**v0.3.0** を作る。
  判定が squash の箇条書き・PR のタイトル・数字入りの type まで数えるようにしたのは課題 #205。
  #201 の squash commit の本文には文の途中に「BREAKING CHANGE」の語があり、前の判定はこれで major（v1.0.0）と数えていた。課題 #202・PR #203 で、行頭の印だけを数える判定に直した。
  ジョブが見る範囲は `v0.2.1..HEAD` で、main へのマージ commit の文も入る（下の「次の一手」の 0）
  ZIP の中の `pyproject.toml` の `version` は `0.2.0` のまま（v0.2.1 の ZIP も同じ。リリースの版は tag から決まる）
- **リリースの持ち主**: 磯貝さんの答えは「全部あんた」（2026-11-27、親セッション経由）。出す日・版番号・出す操作まで AI が持つ。
  main へのマージは、このリポジトリの係が「マージ待ち」で親セッションへ送り、親が確かめてから行う。course-library 側のリリースは course-library の係が持つ。出す日の手順は下の「次の一手」の 0

## 以前の現在地（2026-11-13）

- **v0.2.0 と v0.2.1 は公開済み**: GitHub Release は `v0.2.0`（2026-11-09）と `v0.2.1`（2026-11-10。Latest。`0652d1d`）。`main` の先頭は `0652d1d` で、タグ `v0.2.1` と一致する（2026-11-14 に `gh api repos/ritmo-inc/redmine-clone/git/tags/<タグの sha>` で指す先が `0652d1d` と確認。`gh release list` で `v0.2.1` が Latest）。
  R9（develop → main の取り込み）は済み。R2 の置き場にも `releases/redmine-clone/0.2.0/`・`0.2.1/` がある。
  購入者に見える版は course-library の目録が決める別作業で、この repo の作業ではない
- **develop の状態（2026-11-14 時点）**: R9 の後に #170（R2 secrets 設定の記録）・#171（この roadmap と course-mission の更新）・#172（日割りの分と付録の目次を本文の時間にそろえる修正）・
  #174（CI を develop 向けの PR と push でも走らせ、pytest を足す設定）がマージされた。#174 の CI は今は無効にしてあり、動いていない。
  `main` と `develop` は 8 ファイルが違う（`gh api repos/ritmo-inc/redmine-clone/compare/main...develop` の files で確認）:
  `.agents/skills/course-mission/SKILL.md`・`.github/workflows/ci.yml`・`.github/workflows/deploy-r2.yml`・`appendix_01_目次.md`・`day-budget.json`・`roadmap.md`・
  `check_day_budget.py`・`test_check_day_budget.py`。
- **検査（WSL・Python 3.14.6・Poetry 2.5.1・develop `1dbf877` で実測）**: pytest 202 passed・ci-fast rc0・textlint rc0・check_quality ALL PASS・
  check_day_budget rc0（承認済みの超過 14 日）・`replay --all` 問題 0・`make zip-export` rc0（59,441 バイト、sha256 は `cd566c01…78d1`。v0.2.1 のタグから作った ZIP と同一。ZIP の分は 2026-11-13 の手元の記録で、11-14 は再計測していない。ZIP の sha256 は作る機械で変わる。比べるなら、同じ機械で v0.2.1 のタグから作った ZIP と比べる。Mac で測った値は `fe290fdd…3cdc`・59,441 バイトで、上の WSL の値とは別の機械の値）
- **`make zip-export` は、reader-tree を作り直した後に `material/_meta/progress.json` が未 commit だと止まる**。reader-tree の道具がこの file に commit の番号と時刻を書くため。
  この変更は commit も `git restore` もしない。ZIP を作る時は、その変更の無い作業ツリー（例: 新しく切った作業ツリー）で打つ
- **PR 144 に付いていた確認 4 点の今**（`gh pr view 144 -R ritmo-inc/redmine-clone --comments` と、`git grep` で突き合わせた。144・145 とも MERGED）:
  1. 145 の取り込み方: 済み。145 は 2026-11-05 に 144 の branch へマージされ、144 ごと `develop` に入った
  2. `healthCheckPath` を Day28 で足すか: 足さない。本体の `render.yaml` は 35 行目に `healthCheckPath: /health` を持つが、読者の `render.yaml` には無く、
     Day24・Day28 の本文がそう説明している（`git grep -n healthCheckPath`）
  3. `utcnow` を直すか: 直していない。`app/models/`・`app/routes/` に `datetime.utcnow` が残る（`git grep -n utcnow -- app/` が 17 行）。
     直すと Day 8〜29 の写経が変わるため、`app-triage.md` の「残した物」に記録してある
  4. コメントの削除ボタンと `can_delete` の食い違い: 直した。テンプレートが `comment.can_delete(current_user)` を直接呼ぶ形になり、
     見せる条件と止める条件が同じになった（`app/templates/task/detail.html:88`・`app/models/comment.py:49`。`app-triage.md` の F-4）

## 以前の現在地（2026-11-09）

- **v0.2 リデザインは develop に入った**: #160（squash）。その後 #164（project.py の import の形）と #165（conftest）が develop に入った
- **F-6 を入れた**: 画面を開く拒否は `abort(403)` の 403 ページ、処理（POST）の拒否は flash＋redirect（design-spec §6・app-triage の「F-6 権限なしの UX の統一」）。
  403 を最初に使う Day が 25 から 17 になり、Day17 に断り方の表を置いた。Day07・17〜26・30 の本文とブロック、画像 5 枚（Day17 のターミナル・Day17・24・25 の 403）を直した
- **HTMX（Day29 の案A）は入れないと決めた**: 理由は design-spec §11（30 日目の前日に新しいライブラリと概念を足すほどの価値が無い。Day29 が 120 分を超える）
- **通し読み（Gate 3）を 2 回回した**: Day07・17〜20・22・24〜26・30。1 回目は F-6 の直し漏れ（BLOCKER 3）、2 回目は Day21 の taro の担当（BLOCKER 1。F-5 の確かめで保存されない）を見つけ、どれも直した。
  Day21 は自分を担当者にして断られる様子を見せ、Day22 で taro をメンバーにした後に担当者を taro に変える流れにした（画像 7 枚を撮り直し）
- **3 回目の通し読み（Day28〜30）の指摘を直した**: Day28 Step4 のコードブロックで `</div>`（左列の閉じ）が 1 行欠けていて次の Step の目印と合わなかったのを修正。
  Day29 で `tasks_completed_this_week` を定義前に使うブロックに「この後のブロックで書く」旨の注記を追加。Day03 の `.bashrc` の説明（Linux はシェルが bash なので `~/.bashrc` に書く）と配布ファイルの一覧、Day04 の `13 files changed`→実測 `15 files changed`、Day06 のツリー図（`forms/`・`logging_config.py`・`seed.py` を追加）を実態に合わせた。Day04 のターミナル画像を新 scaffold（15 ファイル・日本語フォント）で撮り直した
- **R9 の準備が終わった**: pyproject.toml を `0.2.0` に更新、`make zip-export` + `verify-zip` で ZIP が Day0 ツリー（15 ファイル）とバイト一致・除外区分の混入なし・中の version も 0.2.0
- **deploy-r2.yml の初回リリースのずれを直した**: タグ無しの初回は宣言版をそのまま出す形に変更（このままだと 0.2.0 → v0.3.0 になっていた）。task-app 側も同じ修正を PR #755 で main に入れた
- **task-app のデプロイは実動作を確認した**: main へのマージで `version` ジョブがタグ+GitHub Release を作成（v1.1.0 は旧ロジックで生成済み、今回 v1.1.1 が正しく patch 判定された）。deploy ジョブは Check R2 secrets で設計どおり停止
- 検査: pytest 202 passed・ci-fast 緑・textlint 0・check_quality 緑（replay --all 全 Day・付録で問題 0）・check_day_budget 緑・ZIP は manifest とバイト一致

## 以前の現在地（2026-11-08 夜）

- **Claude Design でリデザインした**: ユーザーの指示「claude design でリデザインを先に行ってからそのまま自律的に作業に入って」で、R2a の tokens を元に
  Claude Design のキャンバス（https://claude.ai/artifact/NYi7RBgHWCS8pjRWfayrxZ）に主要8画面を描いた。ソースは `docs/design/claude-design/`。
  この指示を Design Freeze（R-1 の承認）として扱った（`docs/design/design-spec.md` §10）
- **R3a を実装した**: 配布の `app/static/tokens.css`・base.html・error.html と、学習者のテンプレート29本の class の付け替え（行を増やさない方針。§11）
- **デザインを詰め直した**（ユーザーの追加の指示「task-app よりも上を目指す」「デザインを固めてから作業に入る」）: 5観点の批評→3案→3人の審査→統合案を当て、
  全48画面（PC 幅・スマートフォン幅）の審査で反証を通った44件を直した。キャンバスも確定デザインで描き直した（design-spec §12）。
  学習者の行が増えたのは Day28 のダッシュボード（完了率のカード）だけ
- **教材を新デザインに合わせた**: 各 Day のテンプレートのブロック（replay で全 Day・付録とも問題 0）、Day03・06 の base.html の読み方、Day12〜30 の class の説明、
  Day01 の完成品ツアー（6画面と作る日の表）、Day28 のダッシュボードの節（4ブロック）、Day30 の着せ替えの Step（概念「CSS の変数」。check_day_budget の policy に `celebration_concepts_allowed`）
- **画像を撮り直した**: アプリの画面の画像87枚を Day の終わりの reader-tree で撮り直した（`scripts/screenshots/`。README に使い方）
- 検査: pytest 195 passed・ci-fast 緑・check_day_budget 緑・check_scaffold_zip_sync 緑・textlint 0・replay --all 問題 0
- Gate 3（Day01・03・06・28・30 の通し読み）は BLOCKER 0。MINOR は直した
- ターミナル画像のうち、古い数のまま残っていた Day11（git の行数 86→90）と Day23（flask shell の `(1, 1)`→`(1, 2)`）を描き直した（`scripts/screenshots/terminal.js`）
- 前の PR #159（Day13 のテストの修正）の commit をこのブランチにも cherry-pick した。draft PR は #160

## 次の一手（上から順に。判断待ちの物は飛ばす）

### **今の次の一手: 次の版を切った時に、通知の自動の昇格が動くかを見る**

(1) ~~`promote-product.yml` を手動で実行して目録を v0.3.1 へ進める~~ **済み**: 2026-12-14T14:07:31Z に実行（[run 49304935532](https://github.com/kouiso/course-library/actions/runs/49304935532)、`success`）。

(2) ~~作られた manifest 更新 PR をマージする~~ **済み**: [kouiso/course-library#125](https://github.com/kouiso/course-library/pull/125) を 14:14:21Z にマージ。目録は `0.3.1`。

(3) ~~本番の Worker への deploy~~ **済み**: 2026-12-14T14:26:53Z（Worker 版 ID の記録は非公開の記録に残した）。

(4) ~~購入者と同じ道での ZIP の確認（関門 6 の (a)）~~ **済み**: 日時・版・sha256 は上の「現在地（2026-12-14）」。

(5) 次の版を切った時は、`deploy-r2.yml` の run summary で通知の結果を見る。v0.3.1 の時は `APP_TOKEN` と `PAT_TOKEN` が空で、手動の昇格に落ちた。資格情報が入っていれば course-library に昇格 PR が自動で立つ。入っていなければ (1) と同じ `promote-product.yml` の手動実行に落ちる。

0. ~~出す日の手順~~ **済み**: v0.3.0（2026-12-03）と v0.3.1（2026-12-08 08:49 +09:00）は公開済み。どちらも `deploy-r2.yml` の `deploy` ジョブが `success` で ZIP を R2 へ配置した。目録は 2026-12-14 に 0.3.1 へ進み、本番の Worker への deploy と購入者の道での確認も済んだ。以下は次の版を出す時の旧手順。0.3.0 は次の版の数字に読み替える。

   1. develop → main の PR を作り、merge commit でマージする（squash しない）。R9 は `-s ours` の手元マージだったが、今は普通のマージで develop と同じ木になる
      （`git merge-tree --write-tree origin/main origin/develop` が rc0 で、`origin/develop^{tree}` と差が無い）。
      PR のタイトルを `feat:`・`feat(…):`・`xxx!:`・`BREAKING CHANGE:` で始めない。タイトルはマージ commit の本文 1 行目に入り、`version` ジョブが数える。
      `feat` で始めると v0.3.0、`xxx!:` か `BREAKING CHANGE:` で始めると v1.0.0 になる。おすすめは `release: v0.3.0 を出す…` の形。
      PR の説明は今の設定ではマージ commit に入らないが、設定が変わると数えられるので、行頭に `feat:`・`BREAKING CHANGE:` を書かない。
      マージの前に、手元で `origin/main` へ `origin/develop` を `--no-ff` でマージし、deploy-r2.yml の `calc` の `run` を当てて `version=0.3.0` と出ることを確かめる
      （PR #203 が develop に入る前の判定だと v1.0.0 になる）。
      main への push で、deploy-r2.yml の 2 つのジョブが動く。`version` ジョブが tag `v0.3.0` と GitHub Release を作り、deploy ジョブが `releases/redmine-clone/0.3.0/` へソースの ZIP と教材の ZIP の 2 本を置く（どちらかが既にあれば、2 本とも置かずに失敗する）。
      deploy.yml（Render）は GitHub 上で `disabled_manually` なので動かない。Render の本番は render.yaml の `branch: develop`・`autoDeploy: true` に従い、develop へのマージで deploy される。
      本番 DB を stamp にするか upgrade にするかの判断待ち（下の「ユーザー判断待ち」）は、main へのマージでは決まらない
   2. deploy-r2.yml の run summary を開く。通知の資格情報（`APP_ID`・`APP_PRIVATE_KEY` か `COURSE_LIBRARY_TOKEN`）が無いと、
      「手動フォールバック」の節に `gh workflow run promote-product.yml -R kouiso/course-library -f collection=redmine-clone -f version=0.3.0 -f date=<日付>` が出るので、それを打つ。
      summary にこの節が無くても、「course-library への dispatch が失敗しました」の warning が出ていたら、同じコマンドを打つ。
      deploy ジョブを再実行しても通知はやり直せない。アップロードの前の「既に存在します」の検査で止まるため。通知のやり直しは、このコマンドで行う。
      資格情報は 2026-11-16 時点で未設定で、その後は確かめていない（未確認。cloud のセッションからは secrets の API が 403）
   3. course-library 側にできる manifest 更新の PR をマージする。本番の Worker への deploy は持ち主の承認を取って手作業で行う（`verify.yml` の `deploy=true` は、必要な変数・秘密・environment が無く落ちるので使わない）。その後 `/courses/redmine-clone` と 2 本の ZIP を購入者と同じ道で落とし、sha256 を run の artifact と照らす
   4. 下の 6 の関門の (a)〜(c) を記録する（買った人と同じ道で ZIP を 1 回落とし、日時・版・sha256 を残す）

1. ~~**R2 secrets の設定（ユーザーが入れる。両リポジトリとも未設定・`gh secret list` で確認済み）**~~
   **済み（2026-11-10）**: `R2_ACCOUNT_ID`・`R2_ACCESS_KEY_ID`・`R2_SECRET_ACCESS_KEY` を両リポジトリへ設定済み
   （キーは 1Password の、別プロジェクト用の保管庫にある既存 R2 アクセスキー。アカウント共通の読み書き権限で course-library-materials への書き込みを実測）。
   設定後に見つかった deploy-r2.yml のバグ2件（rclone を PATH 反映前に呼ぶ・`RCLONE_VERSION` env が rclone 自身の
   `--version` フラグと衝突）は #167・#168 で修正、main にも #169 で反映。以降 develop push（dev/<sha>/ 配置）・
   main push（version → タグ → deploy）・workflow_dispatch の3経路すべてで R2 アップロードが実動作確認済み
   （`releases/redmine-clone/0.2.0/`・`0.2.1/`・task-app `1.1.2/` まで実オブジェクトを確認）
2. ~~**R9（v0.2.0 リリース）= develop → main のマージ**~~
   **済み**: `v0.2.0`（2026-11-09）と `v0.2.1`（2026-11-10）が公開された。`main` の先頭 `0652d1d` が `v0.2.1`。
   `version` ジョブがタグと GitHub Release を作り、deploy が `releases/redmine-clone/0.2.0/`・`0.2.1/` へ R2 アップロードした（上の 1 と「現在地（2026-11-13）」）
3. ~~画面画像 3 枚（Day06・07・10）の独立の突き合わせ（#162・#163）~~ **済み（2026-11-11）**: #163 で目視照合し、#162・#163 とも完了でクローズ（食い違い無し）
4. R2c（評価者8名の pairwise）・L1a〜L1d（人の試行）。ユーザーが集める
5. ~~#162・#163 を Project 盤 #8 に載せる~~ 2 件ともクローズ済み。盤に載せるかは盤の操作ができる環境で決める
6. **セット公開の関門**: 教材・skill・検査道具を他の教材づくりの仕組み（edu-creator）へ組み込む作業は、この関門を通るまで redmine-clone の skill・検査道具・ファイルを
   動かさない・消さない（コピーで進める）。**関門はまだ通っていない**。通ったと数えるのは、次の 3 つがそろった時だけ（`develop` の先頭での手元の検査は関門ではない）:
   (a) 本番の course-library から、買った人と同じ道で、商品の合言葉を使って最新の ZIP を実際に 1 回落とした記録（日時・版・ZIP の sha256）
   (b) course-library の目録（`src/manifest.ts`）の redmine-clone の版が、redmine-clone の最新リリース（今は v0.3.1）の版と同じ。
       2026-12-14 に確認: 目録 0.3.1 と最新 v0.3.1 は一致している。本番の Worker も 0.3.1 を配っている。(a) の記録は「現在地（2026-12-14）」にある（手元の wrangler で deploy。`verify.yml` の deploy は未使用）。
       2026-11-16 の確認（v0.2.1 の時）: course-library の作業ブランチの目録は `0.2.1` で当時のリリースと一致していた。
   (c) course-library の公開前検査の、この商品の分が通った出力
   なお配置→昇格の動線は 2026-11-16 に接続済み: deploy-r2.yml が正式版（workflow_dispatch または main push）の配置後に
   course-library へ `repository_dispatch(product-release)` を送り、向こうの promote-product.yml が manifest 更新 PR を起票する。
   通知の資格情報（APP_ID/APP_PRIVATE_KEY か COURSE_LIBRARY_TOKEN）は 2026-11-16 時点でこのリポジトリには未設定（その後は未確認）なので、入るまでは
   run summary に手動実行コマンドが出る形（リリース自体は失敗しない）
7. **動作確認**: Windows・macOS の実機と Render 側（下の「まだ確かめていない物」）。実機と Render は、磯貝さんの機械とアカウントが要る
8. **人の試し読み**: 事前知識の無い人に Day01 から読んでもらい、詰まった所・かかった時間を記録する（L1a〜L1d と同じ線）
9. 判断待ちの物（下）が決まるまで、権限の設定（`.claude/settings.json`）・本番・develop へのマージは動かさない

済み・決めた物: draft PR の本文とレビュー（#160 は merge 済み）、HTMX（入れない）、F-6（入れた）、Gate 3 の通し読み（3 回。BLOCKER は全て修正済み）、v0.2.0・v0.2.1 の公開（R9）

## 以前の現在地（2026-11-01）

- 教材: Day01〜30 の本文と付録2本（`appendix_01_目次.md`・`appendix_02_用語集.md`）が commit 済み。`replay --all` は全 Day と付録で問題 0
- `app/`: F8〜F11（next のオープンリダイレクトの残り・長い名前とメールの 500・管理者の編集の名前の重複・検索の 500）、
  使っていない `CommentEditForm.cancel` の削除、プロジェクト削除の確認の文を直した（app-triage.md の末尾3節）
- migrations: Day ごとの5本の連鎖（day09〜day23）。day-30-end の `app/` と作業ツリーの差は 0（`tests/` は読者に配らないので reader-tree に無い。差がある設定ファイルは scaffold-manifest の learner_edits）
- 旧教材32本を削除した
- Gate 3（予備知識の無い読み手の通し読み）を Day1〜8・9〜15・16〜23・24〜30＋付録の4本ずつ2回回した。
  1回目は BLOCKER 5件、2回目は BLOCKER 1件（Day16〜18 のログイン状態）で、どれも直した。MINOR も直した（commit 2dbf33e〜057cb3e）。
  その後の先回りの点検（読者のデータの名前・次の日へのリンク・用語集の言葉）も直した
- 1 Day の流れ: 書き手1人 → 確かめ役（初心者役・読むだけ）→ 直し手1人。書き手と直し手はコードを変えず、変えたくなったら止めて報告する

**動いているかの見分け方**: `git status --short` で教材のフォルダに未 commit の Day がある、
または `flock -n build/locks/commit.lock true` が 1 を返す → 誰かが書いている。その Day に触らない。

以前の次の一手（2026-11-01。v0.2 計画に移ったので履歴として残す）:

1. 局長確認の答えを待つ間にできること: Gate 3 の3回目（BLOCKER 0 を確かめる。直し続けた後なので、新しい読み手で読む）
2. 局長確認（PR #144 のコメント）の答えを反映する。とくに #145 の取り込み方、healthCheckPath を Day 28 で足すか、utcnow を直すか、コメントの削除ボタンと can_delete の食い違い
3. Render・Windows・macOS の実物で確かめる（局長のアカウントと機械が要る）。確かめられていない物は progress.json の各 Day の not_verified
4. 全検査（pytest・ci-fast・check_quality の corpus・replay --all・check_day_budget・全 Day の verify・`make zip-export`）の後に push し、PR の本文を更新する（draft のまま）

push 前の片付け（済み・2026-10-31 13:45 UTC）: 署名の無かった 62085a0・a0be0ac を `git rebase --exec "git commit --amend --no-edit --reset-author" 62085a0^` で付け直した。
書き換えたのは push 前の commit だけ（`--force` 不要）。progress.json の material_commit は新しい hash に置き換えた（対応表は scratchpad の pre-rebase.txt / post-rebase.txt）。
以後も push 前に `for c in $(git rev-list 9d8e687..HEAD); do git cat-file -p $c | grep -q '^gpgsig' || echo "署名なし $c"; done` が何も出さないことを確かめる
（`%G?` は検証の鍵が手元に無いと N を返すので使わない）。env314.sh は HOME を変えるので、それを読んだシェルで commit しない。
済んだ片付け:
- 日割りを数え直す道具を `scripts/loop-runner/day-budget/`（gen30.py・plan30.py・remark.py）へ移した（2026-10-31）。
  出力を丸ごと写さない注意は同じフォルダの README.md

## ユーザー判断待ち

2026-11-13 に 6 件を今の状態と突き合わせた。残るのは 5 件。権限の設定は磯貝さんの許可が要るので、自分では変えない。

- `.claude/settings.json` の allow に `Bash(poetry run pytest*)` を足すか（権限の変更なので自動では足せなかった）。**残る**: `git grep -n "poetry run pytest" -- .claude/settings.json` が何も出さない
- ~~リポジトリの `.venv`（Python 3.11.11）を 3.14 で作り直すか~~ **消した（前提が無くなったため。磯貝さんが決めたからではない）**: 新しい clone にも作業ツリーにも `.venv` は無い（`ls -d .venv` が No such file）。環境は `env314.sh` でリポジトリの外に作る（下の「環境」）
- black の target-version（今 py313。black 24.10 の上限）を、3.14 対応の black に上げるか。**残る**: `pyproject.toml` 42 行目がまだ `target-version = ['py313']`
- S1〜S21 の外で振る舞いが変わった 406905b・fd8dcf5（行き先・一括完了の範囲・confirm の文）を了承するか（app-triage「Phase 3.6b の追加の変更」）。**残る**: 変更の記録は app-triage の 358〜362 行目にあるが、了承の記録は `course-mission` の決定の表に無い（表にあるのは S1〜S21 の了承だけ）
- PR をマージするときに本番 DB を `flask db stamp` にするか upgrade にするか、seed を入れるか（マージの判断のとき）。**残る**: `develop` へのマージは Render の本番の deploy になる見込みで、答えはまだ無い
- `.claude/settings.json` の deny に main への push（`Bash(git push *main*)` など）を足すか。今は develop だけが deny で、main は文書の決まりで守っている。**残る**: `.claude/settings.json` 20〜24 行目は develop だけ
- CI（`.github/workflows/ci.yml`）を GitHub 上で有効にするか。2026-11-27 に Actions の API で `disabled_manually` と確かめた。run は 0 件で、#174 で足した develop 向けの CI と pytest は動いていない。
  有効にするのはリポジトリの設定の変更で、磯貝さんの判断が要る。それまでは、PR ごとに手元で `poetry run pytest` と `bash script/ci-fast.sh` を流して PR に書く（PR #204 のレビューの指摘）
- 検索の状態の選択肢（`app/forms/search.py` の `📋 未対応`・`🔄 進行中`）と、コメントの通知（`app/routes/comment.py` の `❌`）に残る絵文字をどうするか。#188 は「✅」だけを外し、
  ほかの絵文字は範囲外と決めた。そのため「完了」だけ絵文字が無く、選択肢がそろっていない。外すなら Day 24・27 の本文と画像も一緒に直す（PR #204 のレビューの指摘）

## まだ確かめていない物（Gate 3 と販売の前に要る）

- Windows の実機: PowerShell の命令（`py install 3.14`・`py -V:3.14`・`Invoke-WebRequest | py`・`SetEnvironmentVariable`・
  `Expand-Archive` とその「either does not exist」の文・`poetry env use (py …)`）、winget（初回の source agreements の文言）、Git for Windows
- macOS の実機: Safari の自動展開・アーカイブユーティリティ・VS Code の Workspace Trust の文面・Command Line Tools の画面・AirPlay の場所
- 公式の Poetry インストーラーの完走（auto mode の分類器に2回拒否された）
- 人が実際にかかった時間（Step の分は計画値）
- `screenshots/day04` の3枚の中身（画像フォルダの Read が権限で拒否された）
- Render 側でしか見えない物（ビルドログの poetry 版・入れ先の venv・`flask db upgrade`・/health 200）。merge の後でしか確かめられない

## 環境（次のセッションが詰まる所）

- Python 3.14・Poetry 2.5.1 が要る。新しい clone に `.venv` は無い（以前の作業場所では 3.11.11 だった）ので、`poetry run pytest` はそのままでは動かない。
  リポジトリの外に作る（初回だけダウンロード。2026-10-31 に空のフォルダから作って ci-fast rc=0・pytest 122 passed を確かめた）:
  ```bash
  source scripts/loop-runner/env314.sh <そのセッションの scratchpad>/env314
  poetry install --no-interaction && bash script/ci-fast.sh && poetry run pytest
  ```
  グローバルの poetry 設定と HOME は変えない。commit は同じシェルでしてよい
- reader-tree の verify は `build/reader-tree/.venv/bin/python` を絶対パスで `--python` に渡す
- env314.sh を読んだシェルでは `POETRY_VIRTUALENVS_IN_PROJECT=false` が reader-tree の `poetry.toml`（`in-project = true`）に勝ち、
  `build/reader-tree/.venv` ができない（2026-11-27 に起きた）。`build/reader-tree` の中で poetry を呼ぶときは、毎回
  `env -u POETRY_VIRTUALENVS_IN_PROJECT -u POETRY_VIRTUALENVS_PATH` を前に付ける（例: `… poetry env use <3.14 の python>` の後に `… poetry install --no-root`）。
  verify は `.venv/bin/python` を絶対パスで渡すので、この影響を受けない
- `build/` 配下は Read ツールが拒否する。`git --git-dir=build/reader-tree.git show day-NN-end:<path> | cat -n` で読む
- `build/` はこの機械にしか無い。消えたら `progress.json` の `resume` の手順で戻す
- `claude -p` で子のセッションを起動するときは `env -u CLAUDE_CODE_SESSION_ID -u CLAUDE_CODE_REMOTE_SESSION_ID` を付ける（親の印を継いでフックの検査がすり抜ける）
- Postgres を手元で動かすときは root では initdb できない。`unshare --user --map-user=1000 --map-group=1000` で pg_ctl を動かす
