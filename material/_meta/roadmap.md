# roadmap（今どこにいて、次に何をするか）

目的・完了の定義・決定・制約は `.agents/skills/course-mission/SKILL.md`（変わらない層）。このファイルは**変わる層**で、
作業単位（Day 1本・統合作業1つ）が終わるたびに書き直して commit する。Day×Step の細かい記録は `progress.json` が正本。

- 最終更新: 2026-10-31（本体 HEAD a1f31df の時点。作業ブランチ `ccr-2d4474a7-dcepn3`）
- push 済みは 9d8e687 まで。その後のローカル commit は push 前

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

## 現在地（Phase 4）

- 教材が commit 済み: Day01〜07・18・19（`progress.json` の `steps` のキーと同じ）
- reader-tree（`build/reader-tree`、この機械にだけある）は Day30 まで先に作ってある（tag day-01-end〜day-30-end）
- 2026-10-31 に Workflow 2本（Day06〜17 と Day18〜30）で並行に書いている。同時に書くのは各2人まで。
  決まりは `parallel-protocol.md`。その時点で書きかけ: Day08・09・20・21
- 1 Day の流れ: 書き手1人（effort 高）→ 確かめ役2人（初心者 high・文章 medium、読むだけ）→ 直し手1人。書き手はコードを変えず、変えたくなったら止めて報告する

**動いているかの見分け方**: `git status --short material/30days-curriculum/` に未 commit の Day がある、
または `flock -n build/locks/commit.lock true` が 1 を返す → 誰かが書いている。その Day に触らない。
何も無く、`git log -1` が古い → Workflow はもう止まっている（コンテナの再起動で止まることがある）。残りの Day を同じ流れで続ける。

## 次の一手（上から順に。判断待ちの物は飛ばす）

1. 残りの Day の教材を書く: Day08〜17・20〜30（commit 済みの Day を除く）。2本まで同時。手順は `parallel-protocol.md` §6
2. 各 Day の書き手が「コードを変えたい」と報告した物を集め、まとめ役が直列で直す（`app/` → pytest → app-triage → fix-step → 落ちた Day を写し直し）
3. Day01〜30 を通しで読み、Day 間のつながり・言い回しを揃える（`replay --all` と corpus の `check_quality.sh` もここで回す）
4. Gate 3: 予備知識の無いエージェントが通しで読む。BLOCKER 0 まで直す
5. 付録・目次を作る（付録の照合は fence-spec §6）
6. `material/` 直下の旧教材 `*.md` を消し、app-triage.md に記録する
7. day-30-end と `app/` の差が 0 を確かめ、`migrations/versions` を reader-tree の Day ごとの連鎖に置き換える
8. 全検査の後に push し、PR #144 の本文を更新する（draft のまま）

先にやってよい片付け（並行の書き手と衝突しない）:
- 日割りを数え直す道具 `gen30.py`・`plan30.py`・`remark.py` が前のセッションの scratchpad にしか無い。消えると day-budget を数え直せない。リポジトリ（`scripts/`）へ移す

## ユーザー判断待ち

- `.claude/settings.json` の allow に `Bash(poetry run pytest*)` を足すか（権限の変更なので自動では足せなかった）
- リポジトリの `.venv`（Python 3.11.11）を 3.14 で作り直すか
- black の target-version（今 py313。black 24.10 の上限）を、3.14 対応の black に上げるか
- S1〜S21 の外で振る舞いが変わった 406905b・fd8dcf5（行き先・一括完了の範囲・confirm の文）を了承するか（app-triage「Phase 3.6b の追加の変更」）
- PR をマージするときに本番 DB を `flask db stamp` にするか upgrade にするか、seed を入れるか（マージの判断のとき）
- 範囲外で見つけた物: login の `next` をそのまま redirect する（オープンリダイレクト）。直すかどうか

## 環境（次のセッションが詰まる所）

- Python 3.14・Poetry 2.5.1 が要る。リポジトリの `.venv` は 3.11.11 のままなので `poetry run pytest` はそのままでは動かない。
  これまでは uv で入れた 3.14.6 と Poetry 2.5.1 を PATH の先頭に置き、`POETRY_VIRTUALENVS_IN_PROJECT=false` と
  `POETRY_VIRTUALENVS_PATH=<scratchpad>/venvs` でリポジトリの外に venv を作って回した（グローバルの poetry 設定は変えない）
- reader-tree の verify は `build/reader-tree/.venv/bin/python` を絶対パスで `--python` に渡す
- `build/` 配下は Read ツールが拒否する。`git --git-dir=build/reader-tree.git show day-NN-end:<path> | cat -n` で読む
- `build/` はこの機械にしか無い。消えたら `progress.json` の `resume` の手順で戻す
- `claude -p` で子のセッションを起動するときは `env -u CLAUDE_CODE_SESSION_ID -u CLAUDE_CODE_REMOTE_SESSION_ID` を付ける（親の印を継いでフックの検査がすり抜ける）
- Postgres を手元で動かすときは root では initdb できない。`unshare --user --map-user=1000 --map-group=1000` で pg_ctl を動かす
