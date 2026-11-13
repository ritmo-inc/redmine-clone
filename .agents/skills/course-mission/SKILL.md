---
name: course-mission
description: redmine-clone で何のために何をしているか・どこまでやれば終わりか・ユーザーが決めたこと・破ってはいけない制約・次の一手の選び方をまとめた入口。セッションの始め、「続けて」「次なにやる」「進めて」だけの指示、指示が何も無いとき、教材（material/30days-curriculum）や app/・reader-tree・日割り・ZIP・PR に手を付ける前に必ず読む。今どこまで進んだかは material/_meta/roadmap.md にある。
---

# course-mission（redmine-clone の目的と進め方）

このファイルは**変わらない層**（目的・完了の定義・決定・制約・次の一手の選び方）。
**今どこにいるか・次に何をするか**は [material/_meta/roadmap.md](../../../material/_meta/roadmap.md) に1本でまとめてある。
読む順番: このファイル → roadmap.md → 実際の状態（git・ファイル）で roadmap が合っているか確かめる。

## 1. 目的

- プログラミング完全未経験の人向けの**有料の写経教材**を作って売る。redmine-clone は Flask/Python 版で、30日で1つのタスク管理アプリ（Redmine 風）を作る。
- 姉妹教材は Next.js 版の task-app（`/home/user/task-app`）。教材の書き方・検査の道具はそこから移した。品質の基準も task-app と同じ。
- 検査に通すことは手段で、目的ではない。「読者が詰まらずに最後まで作れるか」で判断する。

## 2. 完了の定義

完全未経験の学習者が、販売 ZIP（配布物 = Day0 のツリー）を受け取り、教材だけを読んで30日（1日おおむね2時間）写経すると、
作業ツリーの `app/` と同じアプリが手元で動く。これを次の全部で示す。

1. Day01〜30 の教材が全部あり、Day ごとに: textlint 0・`check_quality.sh` 緑・writing-lint FATAL 0/未処置 0・`check_day_budget` 緑・`loop_runner.py verify N` と `replay N` 問題 0・
   予備知識の無い初心者役のエージェントがその Day を読んで BLOCKER 0（報告に Step の見積もり分の合計を書く。120分超は §3 で了承した14日だけ）。
2. `replay --all` が全 Day で問題 0、day-30-end のツリーと `app/` の差が 0（差してよい物は理由付きで記録）。
3. `poetry run pytest` 全件・`bash script/ci-fast.sh` rc=0。
4. 予備知識の無いエージェントが通しで読み（Gate 3）、詰まり（BLOCKER）が 0。
5. 付録・目次がある。旧教材（`material/` 直下の古い `*.md`）を消して、`app-triage.md` に記録した。
6. migrations を reader-tree の Day ごとの連鎖に置き換えた。

## 3. ユーザーの決定（蒸し返さない）

日付は UTC。原文があるものは「」で残す。技術の細かい決定（Python 3.14・Poetry 2.5.1・psycopg など）の正本は
[material/_meta/app-triage.md](../../../material/_meta/app-triage.md)。

| 日付 | 決定 |
|---|---|
| 2026-10-30 | 学習者はプログラミング完全未経験。Python のインストールから Day1 で行う |
| 2026-10-30 | `app/` の壊れは本質的に全部直す。意味のある機能は生かし、残骸は消す。どちらにしたかは app-triage に残す |
| 2026-10-30 | 恒久ルール: 教材は実コードを編集しながら、その場で書く（AGENTS.md の教材節） |
| 2026-10-30 | Claude 向けの指示ファイルは置かず AGENTS.md に一本化（#118）。作業は cwd=/home/user/redmine-clone のセッションで行う |
| 2026-10-30 | 作業ブランチ `ccr-2d4474a7-dcepn3` へ push して develop 宛ての draft PR を作ってよい（確認不要）。ただし push の前に deploy が走らないことを確かめる。PR は #144 |
| 2026-10-30 | 日数を21日から**30日**に変える。**機能は全部残す**。1日 200 行・2時間の上限は維持。Day1〜29 で機能、Day30 は祝賀で新機能なし |
| 2026-10-30 | 簡素化 S1〜S21 は**全部 app/ に入れる**（S3・S9・S18 で振る舞いが変わることも了承） |
| 2026-10-30 | 学習者向けの render.yaml は **branch: main**。本体の render.yaml は develop のまま |
| 2026-10-31 | 「いや2時間になってもいいから30日に収めよう。」→ 120分を超える14日を受け入れる（day-budget の approved: true） |
| 2026-10-31 | 「はいそれでいいです」→ ZIP を展開した直後の案内は Day1〜3 の本文に書く（Day3 Step1）。README は ZIP に入れない |
| 2026-10-31 | ULTRACODE の運用文書（下の §4 の末尾に要点） |
| 2026-10-31 | 「もっとどうじへいこうで出来ませんか？」→ Day06〜30 を並行で書く。決まりは [parallel-protocol.md](../../../material/_meta/parallel-protocol.md) |
| 2026-10-31 | 「.claudeや.agentsにAIが言わなくても進めてくれる状態を実現したい」→ このスキルと roadmap.md を作った |

## 4. 制約（破らない）

- **本番に触らない。** Render・本番 DB・secrets・deploy の操作はしない。develop と main へ push しない（settings.json の deny が止めるのは develop だけ。main は deny に無いので自分で守る）。PR を merge しない。
- push は作業ブランチだけ。作業ブランチは `develop` から切り、1本ずつ別の作業ツリーに作る（`git worktree add -b <ブランチ> <置き場> origin/develop`）。PR #144・#145 は 2 本とも MERGED（`gh pr view 144 -R ritmo-inc/redmine-clone --json state` が `MERGED`。145 も同じ）で、
  「#144・#145 をマージするな」「#144 の branch へ直接 push するな」の禁止は済んだ。**ただし理由の「`develop` へのマージは Render 本番の deploy になる」は今も効く**ので、`develop` へのマージはユーザーの許可が先。
  push の直前に `git rev-parse --abbrev-ref HEAD` と `git rev-parse --abbrev-ref @{u}` が作業ブランチを指すことを確かめる。
  push の前に `bash script/ci-fast.sh`・`poetry run pytest`・`bash scripts/curriculum-qa/check_quality.sh material/30days-curriculum/` を通す（環境は roadmap.md の「環境」）。並行の書き手は push しない（まとめ役だけ）。
  merge_pull_request・update_pull_request_branch・automerge ラベルは使わない。
- PR #144 の本文の冒頭に必ず残す事項: この PR 全体を develop へマージすると Render 本番へのデプロイになるのでマージ禁止、#118 だけ取り込むなら C-118 の commit を develop 向けの別 PR に `git cherry-pick` する手順（別 PR はレビューする側が作る）、draft を外すと有料の claude-code-review が動くこと、`Refs #118`（`Closes` は使わない）。本文を書き直すときもこれを消さない。
- PR #144・#145 はマージ済み（上）。これから出す PR も、ユーザーの許可が出るまで **draft のまま**にする。draft を外すと有料の自動レビューが動く。PR 本文・commit に `@claude` などのボットを呼ぶ語を書かない。
- Issue の起票・Project 盤の操作・コメントは、ユーザーに頼まれたときだけ。盤を読むのは構わない。
- commit: Conventional Commits・日本語・最後にそのセッションのシステムが指定する trailer（Co-Authored-By と Claude-Session）。
  パスを名指しする。`git add -A`・`git add .`・`git commit -a`・`git stash`・`git reset`・`--no-verify`・`--force` は使わない
  （reader-tree の bare へ `loop_runner.py` が送る `--force-with-lease` だけは例外）。並行の書き手がいる間は `scripts/loop-runner/commit-lock.sh` を通す。
- `app/`（と tests・migrations・config.py）を変えるのはまとめ役だけ、直列で。順番は「app/ を直す → pytest → app-triage に記録 → fix-step で reader-tree → 教材」。逆にしない。
- 教材は `.claude/skills/material-writing/SKILL.md` を読んでから書く（フックが止める）。コードは reader-tree の commit から写し、手で打たない。
- `.claude/settings.json` の権限（allow/deny）を変えるのはユーザーの許可が要る。
- ULTRACODE の要点: 作業の難しさで effort を選ぶ（機械的な作業は軽いモデルへ）・定型の流れは Workflow にまとめる・1か所で詰まっても全体を止めない・証拠の無い「確認しました」は書かない・報告は短く結論から・CI が動かないならローカルで同じ検査をする・後片付けをする。

## 5. 次の一手の選び方

```
roadmap.md の「次の一手」を読む
   ↓
実際の状態と照らす（git log -15・git status・ls material/30days-curriculum・progress.json の steps のキー）
   ↓ 食い違えば実際の状態が正しい。roadmap を直す
他のエージェントが動いていないか見る（未 commit の dayNN ファイル・`flock -n build/locks/commit.lock true` が 1）
   ↓ 動いていればその Day とファイルに触らない
「次の一手」の上から、ユーザー判断待ちでない物を1つ取る
   ↓
種類ごとの手順で実行する → 検査 → commit → roadmap を更新して commit
```

- 「続けて」「次なにやる」だけなら、上の手順で選んだ物をそのまま始める。聞き返さない。
- **自分の役の決め方:** 起動のプロンプトで「Day NN を書く」のように1つの Day（か1つの確かめ）を割り当てられたなら**書き手**で、
  parallel-protocol.md の §1 の範囲だけを触る。それ以外（ユーザーが直接始めたセッション・「続けて」・指示なし）は**まとめ役**で、
  書き手を起動してよく、`app/`・reader-tree・push・progress.json の全体の欄・roadmap.md を触ってよいのはまとめ役だけ。
  まとめ役が同時に2つ動かないよう、別のまとめ役が動いている印（roadmap.md の「現在地」に書かれた動いている Workflow と、未 commit の変更）があれば、その作業には触らず報告する。
- 種類ごとの手順の正本:
  - Day の教材を書く → [parallel-protocol.md](../../../material/_meta/parallel-protocol.md) と material-writing の SKILL.md
  - 写経の差し込み・照合・過去の Day の修正 → [fence-spec.md](../../../material/_meta/fence-spec.md)
  - 日割り（Day ごとの Step・ファイル・行数）→ `material/_meta/day-budget.json`、`python3 scripts/loop-runner/loop_runner.py context N`
  - Day×Step の記録・再開の手順 → `material/_meta/progress.json`（冒頭の `resume`）
  - 配布物と ZIP → `material/_meta/scaffold-manifest.json`
  - app/ の決定と仕分け → app-triage.md、検査道具の移植 → qa-port-triage.md
- 1つの作業単位（Day 1本、統合作業1つ）が終わったら、roadmap.md の「現在地」「次の一手」「判断待ち」を直して commit する。次のセッションはそこから始まる。

## 6. 止まって聞くとき

自分で決めない。roadmap.md の「ユーザー判断待ち」に1行足し、判断が要らない次の物へ進む。全部止まるときだけ報告して終わる。

- 機能を落とす・日数や1日の上限を変える・学習者の前提を変える（§3 の決定を変える物）
- S1〜S21 の外で `app/` の振る舞いが変わる
- 本番・Render・secrets・権限設定・GitHub への書き込み（push と draft PR #144・#145 の本文更新を除く）
- 消すと戻せない操作（作業ツリーの未 commit の変更・reader-tree の作り直し）
