<!-- 正本はこのファイル。2026-10-31 にセッションの scratchpad（p4/parallel-protocol.md）から移した。
     <scratchpad> と p4/… はそのセッションの作業用フォルダ（消えてよい物）を指す。 -->
# Day を並行で書く決まり（Phase 4、Day06〜30）

対象: redmine-clone（cwd=/home/user/redmine-clone、ブランチは roadmap.md の「最終更新」の行に書いた作業ブランチ）。書き手は push しない。GitHub に書かない。

## 0. 前提（2026-10-31 に整えたこと）

- reader-tree（build/reader-tree、bare の写し build/reader-tree.git）は Day06〜30 まで出来ている（prebuilt）。
  日割り（material/_meta/day-budget.json）の Step ごとに `day NN step K: 題` の commit、Day の終わりに `day NN end` と tag `day-NN-end`。
  day-30-end の写経のファイルは app/ ほかと一致、各 day-NN-end は日割りの Day のツリーと一致、全 Day の verify は問題 0。
- 教材の Step K の K は**日割りの steps の順番**（commit を作らない Step も数える）。番号を変えると照合（replay）が別の commit を探して落ちる。
- 1つの Workflow で同時に動く書き手は2人まで（CPU 4）。Workflow は2本（Day06〜17・Day18〜30）。

```
統合担当（1人・直列）            書き手 A（Day N）            書き手 B（Day M）
  app/ の変更・fix-step・retag       教材 dayNN_*.md              教材 dayMM_*.md
  prebuild・progress の全体の欄      screenshots/dayNN/           screenshots/dayMM/
                                     progress の Day N の欄       progress の Day M の欄
              └──────── build/locks/commit.lock（flock）で commit を直列に ────────┘
```

## 1. 書き手が触ってよいもの（これ以外は触らない）

| 触ってよい | 書き方 |
|---|---|
| `material/30days-curriculum/dayNN_*.md`（自分の Day の1本だけ） | Write / Edit ツールで書く（Bash の書き込みはフックが deny）。1つの Step のブロックは1回の書き込みでそろえる（Step の途中まで書いた Edit は deny） |
| `material/30days-curriculum/screenshots/dayNN/`（自分の Day のフォルダだけ） | PNG は scratchpad で作り、scratchpad の Python スクリプトで写す（Day05 の copy_shots.py と同じ。Bash の cp は deny） |
| `material/_meta/progress.json` の自分の Day の `steps.NN`・`gates.NN`・`reader_tree.days.NN.material_commit` | `scripts/loop-runner/progress_update.py` だけで書く（§3） |
| `material/_meta/writing-lint-dispositions.json` の自分の Day の行 | **Edit で直さない**。`progress_update.py` の patch の `dispositions` に自分の Day の行を全部入れて渡す（§3。lock の中で自分の Day の行だけを置き換えて commit する）。Edit で直して commit-lock.sh で commit すると、別の書き手の書きかけの行まで自分の commit に入り、同時に Edit すると相手の行を消す |
| scratchpad の `p4/dayNN/`（ノート・採った出力・学習者の写しのツリー） | 自由。他の Day のフォルダには書かない |

触ってはいけないもの:

- `app/`・`tests/`・`migrations/`・`config.py` ほか読者のツリーのコード、`day-budget.json`、`fence-spec.md`、`scripts/`、`.claude/`
- `build/reader-tree` と `build/reader-tree.git`（step・snapshot・fix-step・retag・prebuild は統合担当だけ）
- 他の Day の教材・画像、progress.json の phase・next・decision・prebuilt など全体の欄
- `git add -A`・`git add .`・`git commit -a`・`git stash`・`git checkout -- …`・`git reset`（他の書き手の作業を巻き込む・消す）

## 2. コードを変えたくなったら（止めて報告）

教材を書いていて「コードがこのままでは教えられない」「日割りの Step の分け方が合わない」と分かったら、**その場で止めて統合担当に報告**する。
自分で app/ や reader-tree を直さない。app/ を並行で直すと、後の Day の prebuilt の commit と食い違い、別の書き手の照合が黙って変わる。

報告に書くこと: Day と Step の番号・今のコード（`git --git-dir=build/reader-tree.git show day-NN-end:<path> | cat -n` の行番号つき）・
直したい形と理由・それで変わる後の Day（`grep` で同じ名前を使う Day を探した結果）。

統合担当がすること（直列）: app/ を直して pytest → day-budget を `scripts/loop-runner/day-budget/gen30.py` で数え直し（出力を丸ごと写さない。checks と approved が落ちる。
行数と range の差だけを写す。同じフォルダの README.md）→ `commit-lock.sh run python3 scripts/loop-runner/loop_runner.py fix-step N K --begin` → reader-tree を直す →
`… fix-step N K --finish`（後の Day の commit を全部 rebase、retag、bare へ --force-with-lease、progress の reader_commit を更新）→
`replay --all` で落ちた Day の書き手に「新しい day-NN-end から写し直す」と知らせる。

## 3. commit のしかた

本体の index は書き手どうしで共有している。commit は必ず `commit-lock.sh` を通し、自分のファイルだけを名指しする。

```bash
cd /home/user/redmine-clone
# メッセージは scratchpad に書く（Conventional Commits・日本語・最後に2行の trailer）
bash scripts/loop-runner/commit-lock.sh commit /home/user/redmine-clone \
  <scratchpad>/p4/dayNN/msg.txt \
  "material/30days-curriculum/dayNN_….md" material/30days-curriculum/screenshots/dayNN
```

- lock は `build/locks/commit.lock`（flock）。待つのは最大 900 秒（`COMMIT_LOCK_WAIT`）。取れなければ rc=75 で止まる。そのときは
  `flock -n build/locks/commit.lock true` が 1 を返すか（誰かが持っている）を見て、統合担当に報告する。lock ファイルは消さない。
- 「.」や `-A` のような全体の指定は commit-lock.sh が断る（rc=2）。
- progress.json は同じ lock の中で書いて commit まで済ませる:

```bash
python3 scripts/loop-runner/progress_update.py --day NN --patch p4/dayNN/progress-patch.json --commit-msg-file p4/dayNN/msg-progress.txt
```

  patch は `{"steps": [...], "gates": {...}, "material_commit": "<教材の commit>", "dispositions": [...]}`（どれも省ける）。
  dispositions は `python3 scripts/curriculum-qa/run_writing_lint.py --emit-pending <出力.json> "$F"` が出す行に `action`（keep）と
  `reason`（残す理由）を足したもの（直した記録なら action は fixed）。--emit-pending はまだ処置の無い行しか出さないので、dispositions.json に既にある
  自分の Day の行も合わせて、毎回全部渡す（file が `dayNN_` で始まる行が丸ごと置き換わる。他の Day の行は断る）。steps は Day05 の形
  （step・title・minutes・reader_commit か why_no_commit）。gates はキーごとに混ぜる（入れ子の dict も混ぜ、list は置き換え）。
  それ以外のキーは断る。6 プロセスが同時に 15 回ずつ書いても消えないことを自己テストで確かめてある。
- メッセージの例: `docs(curriculum): Day NN を書く（…）`、`chore(_meta): progress.json に Day NN の教材の commit を記録する`。
  最後の2行（`Co-Authored-By: …` と `Claude-Session: …`）は、**そのセッションのシステムが指定する文面をそのまま写す**。
  セッションの URL はセッションごとに違うので、前の commit やこのファイルから写さない。

## 4. 確かめ方（Day N の合格条件）

venv: Python 3.14・Poetry 2.5.1 の環境（作り方は material/_meta/roadmap.md の「環境」。リポジトリの .venv は 3.11 のままで使えない）。
reader-tree の python: `/home/user/redmine-clone/build/reader-tree/.venv/bin/python`（絶対パスで渡す）。

```bash
F="material/30days-curriculum/dayNN_….md"
P=/home/user/redmine-clone/build/reader-tree/.venv/bin/python
npm run lint:text                                           # 0（全 Day を見る。他の Day の書きかけで落ちたら、その Day の書き手の問題として自分の判定から外す）
bash scripts/curriculum-qa/check_quality.sh "$F"            # ALL CHECKS PASS
python3 scripts/curriculum-qa/run_writing_lint.py material/30days-curriculum/   # FATAL 0 / DENSITY 未処置 0 / stale 0
python3 scripts/curriculum-qa/check_tone.py "$F"
python3 scripts/curriculum-qa/check_day_budget.py           # rc=0
python3 scripts/loop-runner/loop_runner.py --python $P verify NN    # 問題 0（毎回別の作業フォルダと空いているポート）
python3 scripts/loop-runner/loop_runner.py replay NN        # 自分の Day が問題 0
bash script/ci-fast.sh                                      # rc=0
```

- corpus の検査（`check_quality.sh material/30days-curriculum/`・`replay --all`）は他の書き手の書きかけも読む。並行の間は自分の Day の
  単体の結果で判定し、corpus は統合担当が全 Day の後に回す。
- verify N は tag `day-NN-end` の中身を取り出して見る（出力の1行目「見るツリー: day-NN-end を取り出したもの」）。reader-tree の作業ツリーは
  day-30-end にあるので、作業ツリーのままだと Day 30 のコードを見てしまう。`--worktree` は統合担当が fix-step の途中で使うものなので、書き手は付けない。
- verify は並行で回してよい（Day06〜29 を2本ずつ同時に回して全部問題 0、ログ p4/verify-prep/tags/）。
- 出力を採るために自分で `flask run` するときは、5000 を取り合わないよう
  `PORT=$(python3 scripts/loop-runner/loop_runner.py free-port)` → `flask run --port $PORT`。教材に載せる出力の
  `Running on http://127.0.0.1:5000` は読者の画面なので 5000 のまま書き、採った番号との違いは scratchpad のノートに残す。
  画像も 5000 の画面にしたいときは `flock build/locks/port5000.lock <撮るコマンド>` で 5000 を1人ずつ使う。
- 学習者の写し（本文どおりに打つ検証）は scratchpad の `p4/dayNN/` に `git clone build/reader-tree.git` か
  `git --git-dir=build/reader-tree.git archive day-(NN-1)-end | tar -x -C …` で作る。reader-tree そのものでは試さない。

## 5. 前の Day の本文がまだ無いときに、前の Day で教えたことを知る方法

```bash
python3 scripts/loop-runner/loop_runner.py context NN
```

前の全 Day の題・概念（day-budget の concepts の名前）・Step の題・ファイルと、Day NN の Step と reader-tree の commit の対応が出る。
「前の Day で説明済み」と書いてよいのは、この一覧の概念と、本文がある Day（Day01〜05 と、書き終わった Day）で注釈した語だけ。

- 前の Day のコードは `git --git-dir=build/reader-tree.git show day-(NN-1)-end:<path> | cat -n` で読む（build/ は Read ツールが拒否する）。
- 前の Day の Step の差分は `git -C build/reader-tree show <commit>`。
- 前の Day の本文が無い語（概念の一覧にはあるが、どう説明されるか分からない語）は、使う箇所で1文の言い直しを添える
  （例:「Blueprint（Day 6 で作ったルートのまとまり）」）。前の Day の本文の言い回しに依存しない。
- 前の Day の本文が後から書かれて食い違ったら、最後の通し読み（統合担当）で合わせる。書き手どうしで相手の Day を直さない。
- check_crossref は「Day N で〜`token`」の文を拾う。前の Day の本文がまだ無いと証拠に数えられず落ちることがある。その場合は
  「Day N で」を書かずに説明を足すか、統合担当に報告する（処置を勝手に足さない）。

## 6. 書く手順（1 Day）

教材のファイル名は `material/30days-curriculum/dayNN_<日割りの title を短くした日本語>.md`（例: Day05 は title「設定を config.py と .env に分ける」→
`day05_設定をconfig.pyとenvファイルに分ける.md`）。空白は詰め、`.env` のように .gitignore に当たる語は書き換える。作ったら
`git check-ignore -v "$F"` が何も出さないこと（出たら記録に入らない）と、`ls material/30days-curriculum/dayNN_*.md` が1本だけであることを確かめる
（2本あると loop_runner がエラーにする）。


1. AGENTS.md と `.claude/skills/material-writing/SKILL.md` を読み、canary（MW-CANARY-REDMINE-623a48）を `p4/canary-dayNN.txt` に書く。
2. `loop_runner.py context NN` と Day05 の教材（形の見本）を読む。
3. Step ごとに: reader-tree の Step K の commit の差分を読む → 学習者の写しに当てて動かし、出力を採る → 実ファイルから写して
   「### Step K: …（N分）」を書く（コードは reader-tree の commit から写す。手で打ち直さない）。
4. §4 を全部通す → §3 で commit（教材と画像）→ progress_update で記録して commit。
5. ノート `p4/dayNN/notes.md` に、次の Day が知ること・未確認のこと・統合担当に渡すことを書く。

## 7. 止まる条件（自分で回避しない）

- コード・日割り・reader-tree を変えたい（§2）
- commit-lock が rc=75、replay が自分の Day 以外の理由で落ちる、reader-tree の tag が動いた（`git --git-dir=build/reader-tree.git rev-parse day-NN-end` が書き始めと違う）
- 他の書き手のファイルが作業ツリーで壊れて見える（触らずに報告）
