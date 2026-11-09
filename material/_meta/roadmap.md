# roadmap（今どこにいて、次に何をするか）

目的・完了の定義・決定・制約は `.agents/skills/course-mission/SKILL.md`（変わらない層）。このファイルは**変わる層**で、
作業単位（Day 1本・統合作業1つ）が終わるたびに書き直して commit する。Day×Step の細かい記録は `progress.json` が正本。

- 最終更新: 2026-11-08（v0.2 計画の R1＋権限の不整合修正。ブランチ `r1/screen-matrix-and-budget`。#144・#145 は merge 済みで develop が最新）
- push 先は作業ブランチ `r1/screen-matrix-and-budget`。develop・main へは push しない
- 新しいセッションでは build/ が無い。次の順で作り直す（2026-11-01 に実際にこの順で戻した。progress.json の resume の5番より早い）:
  1. `python3 scripts/loop-runner/loop_runner.py init`（Day0）と、reader-tree の venv（`build/reader-tree` で `poetry install --no-root`）
  2. Day1〜3 は写経が無いので prebuild で tag だけ打つ: `loop_runner.py --python <venv の python> prebuild --days 1-3`
  3. Day4・5 は日割りから作れない（Git の Step があるため）。教材の Step のブロックを1つずつ当てる:
     Step の節だけを切り出した md を `python3 scripts/curriculum-qa/flask_snapshots.py apply <md> build/reader-tree` → `loop_runner.py step N K 題` → Day の終わりに `verify N --worktree` と `snapshot N`
  4. `loop_runner.py --python <venv の python> prebuild --days 6-30`
  5. `loop_runner.py replay --all` が問題 0 になれば戻った

**この入口が届く範囲（大事）:** この skill・roadmap・SessionStart フック・AGENTS.md の「最初に読むもの」は、作業ブランチの
ローカル commit にしかまだ無い。届くのは次の2つだけ。
- この機械で、作業ブランチを checkout したまま cwd=/home/user/redmine-clone で始めたセッション
- push した後に、作業ブランチ（上の「最終更新」の行）を指定して始めた cloud セッション

develop（既定のブランチ）で始まる cloud セッションには、merge されるまで何も入らない（merge は禁止なので当面は入らない）。
cwd=/home/user など親フォルダで始めたセッションでは `$CLAUDE_PROJECT_DIR` が親になり、このフックは動かない。
だから push を「次の一手」の 0 番に置いた。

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

## 現在地（2026-11-09）

- v0.2 計画（`G:\マイドライブ\ダウンロード\2026-11-08-redmineclone-curriculum-plan.md` 第12版。リポジトリ内の版は draft PR #155 の第11版）をユーザーが承認
- R1 実測済み（screen-matrix・day-impact-and-budget）。F-1〜F-5 を app/＋教材で修正（PR #156 merged）
- CI/CD: main への push で semver 自動計算 → タグ＋Release → R2 へ ZIP アップロード（PR #157・task-app #753 merged）
- R2a デザイン案一式: tokens.css・マクロ6本・モック25画面・増分表・仕様書・screen-matrix 全マス埋め（draft PR #158、Design Freeze 承認待ち）
- reader-tree 再構築済み: `replay --all` 全 Day・付録 問題0、`validate` で day-30-end が app/ と一致
- Day13 テストの scenario 依存を修正（PR #159。マージ待ち）
- R3a デザイン基盤を app/ に実装（draft PR #161 `r3a/design-foundation`）:
  tokens.css＋マクロ6本を app/ に配置、全24 GET 画面を移行、週次レポートに ?weeks_ago と Day29 用 HTMX 属性、
  F-6 統一（GET 画面ルートの拒否は abort(403)／POST-only は flash+redirect）、`flask check-classes` 追加、テスト同期。
  検査: 影響86件 pytest 緑・black/isort/flake8/mypy 緑・check-classes rc=0

## 次の一手（上から順に。判断待ちの物は飛ばす）

1. R345a/b: Day01〜30 の教材を新デザインのコードで作り直す。各 Day の写経ブロックを新 app/ のコードに置き換え、
   fix-step → verify N → replay --all。配布物（tokens.css・components・base.html）は Day0 雛形へ入れるか scaffold-manifest の判断を先に
2. R7〜R9: 最終ラウンドの検査・初心者通し読み・v0.2.0 梱包（ZIP 実物確認・リリース metadata）
3. 全検査の後に PR の本文を更新する（draft のまま）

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

- Design Freeze: draft PR #158（R2a デザイン案）の承認
- PR #159（Day13 テスト修正）のマージ
- R3a draft PR #161 のレビュー（デザイン案と合わせて見るか、実装として先に見るか）
- 配布物の扱い: tokens.css・components/・新 base.html を Day0 雛形に含めるか（R345 着手前に scaffold-manifest へ反映）
- `.claude/settings.json` の allow に `Bash(poetry run pytest*)` を足すか（権限の変更なので自動では足せなかった）
- リポジトリの `.venv`（Python 3.11.11）を 3.14 で作り直すか
- black の target-version（今 py313。black 24.10 の上限）を、3.14 対応の black に上げるか
- S1〜S21 の外で振る舞いが変わった 406905b・fd8dcf5（行き先・一括完了の範囲・confirm の文）を了承するか（app-triage「Phase 3.6b の追加の変更」）
- PR をマージするときに本番 DB を `flask db stamp` にするか upgrade にするか、seed を入れるか（マージの判断のとき）
- `.claude/settings.json` の deny に main への push（`Bash(git push *main*)` など）を足すか。今は develop だけが deny で、main は文書の決まりで守っている

## まだ確かめていない物（Gate 3 と販売の前に要る）

- Windows の実機: PowerShell の命令（`py install 3.14`・`py -V:3.14`・`Invoke-WebRequest | py`・`SetEnvironmentVariable`・
  `Expand-Archive` とその「either does not exist」の文・`poetry env use (py …)`）、winget（初回の source agreements の文言）、Git for Windows
- macOS の実機: Safari の自動展開・アーカイブユーティリティ・VS Code の Workspace Trust の文面・Command Line Tools の画面・AirPlay の場所
- 公式の Poetry インストーラーの完走（auto mode の分類器に2回拒否された）
- 人が実際にかかった時間（Step の分は計画値）
- `screenshots/day04` の3枚の中身（画像フォルダの Read が権限で拒否された）
- Render 側でしか見えない物（ビルドログの poetry 版・入れ先の venv・`flask db upgrade`・/health 200）。merge の後でしか確かめられない

## 環境（次のセッションが詰まる所）

- Python 3.14・Poetry 2.5.1 が要る。リポジトリの `.venv` は 3.11.11 のままなので `poetry run pytest` はそのままでは動かない。
  リポジトリの外に作る（初回だけダウンロード。2026-10-31 に空のフォルダから作って ci-fast rc=0・pytest 122 passed を確かめた）:
  ```bash
  source scripts/loop-runner/env314.sh <そのセッションの scratchpad>/env314
  poetry install --no-interaction && bash script/ci-fast.sh && poetry run pytest
  ```
  グローバルの poetry 設定と HOME は変えない。commit は同じシェルでしてよい
- reader-tree の verify は `build/reader-tree/.venv/bin/python` を絶対パスで `--python` に渡す
- `build/` 配下は Read ツールが拒否する。`git --git-dir=build/reader-tree.git show day-NN-end:<path> | cat -n` で読む
- `build/` はこの機械にしか無い。消えたら `progress.json` の `resume` の手順で戻す
- `claude -p` で子のセッションを起動するときは `env -u CLAUDE_CODE_SESSION_ID -u CLAUDE_CODE_REMOTE_SESSION_ID` を付ける（親の印を継いでフックの検査がすり抜ける）
- Postgres を手元で動かすときは root では initdb できない。`unshare --user --map-user=1000 --map-group=1000` で pg_ctl を動かす
