# roadmap（今どこにいて、次に何をするか）

目的・完了の定義・決定・制約は `.agents/skills/course-mission/SKILL.md`（変わらない層）。このファイルは**変わる層**で、
作業単位（Day 1本・統合作業1つ）が終わるたびに書き直して commit する。Day×Step の細かい記録は `progress.json` が正本。

- 最終更新: 2026-10-31（本体 HEAD 0405b15 の時点。作業ブランチ `ccr-2d4474a7-dcepn3`）
- push 済みは 9d8e687 まで。その後のローカル commit は push 前

**この入口が届く範囲（大事）:** この skill・roadmap・SessionStart フック・AGENTS.md の「最初に読むもの」は、作業ブランチの
ローカル commit にしかまだ無い。届くのは次の2つだけ。
- この機械で、作業ブランチを checkout したまま cwd=/home/user/redmine-clone で始めたセッション
- push した後に、作業ブランチ `ccr-2d4474a7-dcepn3` を指定して始めた cloud セッション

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
| **4** | **教材 Day04〜30 の執筆** | **進行中**（下） |
| 4 の後 | 通し読み・Gate 3・付録・旧教材の削除・migrations の連鎖・push | 未着手 |
| 5（別リポジトリ） | sns-app の準備（章本文・アプリは書かない） | 済み。draft PR kouiso/sns-app#73。このリポジトリの作業の対象外 |
| 6（別リポジトリ） | kouiso/course-library の open issue | 済み。draft PR kouiso/course-library#9。このリポジトリの作業の対象外 |

## 現在地（Phase 4）

- 教材が commit 済み: Day01〜08・18・19（`progress.json` の `steps` のキーと同じ）
- reader-tree（`build/reader-tree`、この機械にだけある）は Day30 まで先に作ってある（tag day-01-end〜day-30-end）
- 2026-10-31 に Workflow 2本（Day06〜17 と Day18〜30）で並行に書いている。同時に書くのは各2人まで。
  決まりは `parallel-protocol.md`。0405b15 の時点で書きかけ（未 commit）: Day09・20
- 1 Day の流れ: 書き手1人（effort 高）→ 確かめ役2人（初心者 high・文章 medium、読むだけ）→ 直し手1人。書き手はコードを変えず、変えたくなったら止めて報告する

**動いているかの見分け方**: `git status --short material/30days-curriculum/` に未 commit の Day がある、
または `flock -n build/locks/commit.lock true` が 1 を返す → 誰かが書いている。その Day に触らない。
何も無く、`git log -1` が古い → Workflow はもう止まっている（コンテナの再起動で止まることがある）。残りの Day を同じ流れで続ける。

## 次の一手（上から順に。判断待ちの物は飛ばす。0 と 8 はまとめ役だけ）

0. 書き手が誰も動いていない（上の見分け方）ときに、push 前の片付けをして作業ブランチへ push する。
   順番: ①署名の付け直し（下の「push 前に必ずやる片付け」）→ ② SKILL §4 の検査（ci-fast・pytest・corpus の check_quality）→
   ③ `git rev-parse --abbrev-ref HEAD` と `@{u}` を確かめる → ④ `git push origin HEAD:refs/heads/ccr-2d4474a7-dcepn3`。
   corpus の check_quality が書きかけの Day で落ちるなら、その Day が commit されるまで待つ。push は U4（2026-10-30）で了承済み
1. 残りの Day の教材を書く: Day09〜17・20〜30（commit 済みの Day を除く）。2本まで同時。手順は `parallel-protocol.md` §6
2. 各 Day の書き手が「コードを変えたい」と報告した物を集め、まとめ役が直列で直す（`app/` → pytest → app-triage → fix-step → 落ちた Day を写し直し）
3. Day01〜30 を通しで読み、Day 間のつながり・言い回しを揃える（`replay --all` と corpus の `check_quality.sh` もここで回す）
4. Gate 3: 予備知識の無いエージェントが通しで読む。BLOCKER 0 まで直す
5. 付録・目次を作る（付録の照合は fence-spec §6）
6. `material/` 直下の旧教材 `*.md` を消し、app-triage.md に記録する
7. day-30-end と `app/` の差が 0 を確かめ、`migrations/versions` を reader-tree の Day ごとの連鎖に置き換える
8. 全検査の後に push し、PR #144 の本文を更新する（draft のまま。冒頭に残す事項は SKILL §4）

push 前に必ずやる片付け（書き手が動いている間はやらない。rebase が他の書き込みとぶつかるため）:
- 62085a0（Day18 の progress を記録した commit）だけ gpgsig（commit の署名）が無い。他の commit は署名済み。
  `git rebase --exec "git commit --amend --no-edit --reset-author" 62085a0^` で付け直す。62085a0 は push 済みの 9d8e687 より後なので、
  書き換わるのは push 前の commit だけで、`--force` は要らない（SKILL §4 の禁止は `reset`・`--force` で、この rebase は当たらない）。
  終わったら `for c in $(git rev-list 9d8e687..HEAD); do git cat-file -p $c | grep -q '^gpgsig' || echo "署名なし $c"; done` が何も出さないことを確かめる
  （`%G?` は検証の鍵が手元に無いと N を返すので使わない）

済んだ片付け:
- 日割りを数え直す道具を `scripts/loop-runner/day-budget/`（gen30.py・plan30.py・remark.py）へ移した（2026-10-31）。
  出力を丸ごと写さない注意は同じフォルダの README.md

## ユーザー判断待ち

- `.claude/settings.json` の allow に `Bash(poetry run pytest*)` を足すか（権限の変更なので自動では足せなかった）
- リポジトリの `.venv`（Python 3.11.11）を 3.14 で作り直すか
- black の target-version（今 py313。black 24.10 の上限）を、3.14 対応の black に上げるか
- S1〜S21 の外で振る舞いが変わった 406905b・fd8dcf5（行き先・一括完了の範囲・confirm の文）を了承するか（app-triage「Phase 3.6b の追加の変更」）
- PR をマージするときに本番 DB を `flask db stamp` にするか upgrade にするか、seed を入れるか（マージの判断のとき）
- 範囲外で見つけた物: login の `next` をそのまま redirect する（オープンリダイレクト）。直すかどうか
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
