# ROLLBACK: material-writing-gate

教材ファイルへの書き込みが止まって進めなくなったときの戻し方。上から順に、
軽いものから並べてある。

## 1. その場で1回だけ通したい

Skill ツールで `material-writing` を読み込む。これが本来の逃げ道で、
読み込んだセッションでは以後の教材編集が通る。

## 2. このチェックアウトで、ゲートごと切りたい

リポジトリ直下に空ファイルを置く。

```bash
touch .claude/disable-material-writing-gate
```

置いてある間、ゲートは何も判定せずに通す。消せば元に戻る。
このファイルは `.gitignore` に入れてあるのでコミットされない。

**これはセッション単位ではなくチェックアウト単位で効く。** 同じチェックアウトで
動いている他のセッションや、あとから始まるセッションも一緒に素通りする。
用が済んだらすぐ消すこと。1セッションだけ通したいなら手段1を使う。

## 3. ゲート自体を外したい

`.claude/settings.json` の `hooks.PreToolUse` から、`matcher` が `Write|Edit|MultiEdit` と `Bash` の
それぞれについて、次の1行を含む要素を消す。`Bash` は要素ごと消してよい。

```json
{"type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/material-writing-gate.sh"}
```

同じファイルの `hooks.PostToolUse` から、`matcher` が `Skill` のブロックごと消す。

```json
{"matcher": "Skill", "hooks": [{"type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/material-writing-skill-marker.sh"}]}
```

Claude Code を再起動する。

## 4. スクリプトも消したい

```bash
rm .claude/hooks/material-writing-gate.sh .claude/hooks/material-writing-skill-marker.sh .claude/hooks/material_filepath_frame.py
```

同じディレクトリの `material-writing-reminder.sh` は別物なので残してよい。
あちらは書いたあとに手順を注入する安全網で、書き込みを止めない。

## 何が起きるとゲートが発動するか

3つが同時に成り立ったときだけ拒否する。

1. 書き込み先がこのリポジトリの `material/` 配下の `.md`
   （`Write` / `Edit` / `MultiEdit` のパス、または `Bash` の書き込みコマンドの中に現れるパス）
   ここでの「このリポジトリ」は `material/30days-curriculum` を持つ `$CLAUDE_PROJECT_DIR`
2. そのセッションで `material-writing` を一度も読み込んでいない
3. `.claude/disable-material-writing-gate` が置かれていない

1つでも外れれば素通りする。判定に必要な材料が取れないとき
（`jq` が無い、payload が壊れている、セッションIDが取れない）も素通りする。
復旧手段まで塞がないためである。

## 印の置き場所

`${TMPDIR:-/tmp}/redmine-clone-material-writing-loaded-<uid>/<セッションID>` に空ファイルを置く。
`<uid>` は `id -u` の値で、共有ホストで他の利用者と衝突しないよう分けてある。
リポジトリの中には何も書かない。手で印を置いてゲートを通すこともできる。

```bash
mkdir -p "${TMPDIR:-/tmp}/redmine-clone-material-writing-loaded-$(id -u)"
touch "${TMPDIR:-/tmp}/redmine-clone-material-writing-loaded-$(id -u)/<セッションID>"
```

## filepath 一致検査（material_filepath_frame.py）

ゲートが印を確かめて通した Write / Edit / MultiEdit のうち、書き込み先が
`material/30days-curriculum/dayNN_*.md` のものだけ、`material_filepath_frame.py` を起動する。
規則は `material/_meta/fence-spec.md` の §6 で、判定の実装は `scripts/curriculum-qa/flask_snapshots.py` を呼ぶ。

1. 入力の解析（Write は `content` 全体、Edit / MultiEdit は現ファイルに置換を当てて適用後の内容を組み立て直す）
2. 対象 Day の特定（ファイル名の `dayNN_`。下のフォルダの Day ファイルは deny）
3. 見る Step の決定（Write は全 Step、Edit / MultiEdit は変わった行に触れるブロックの Step）
4. Step K のブロックを、`build/reader-tree` の `day NN step K:` の commit（`day-(NN-1)-end` から `day-NN-end`、無ければ HEAD までの範囲）の親に当て、
   当てた結果をその commit のファイルと比べる（印の単位の取り違え・行の欠け・二重の追加も落ちる）

一致しないブロックが1つでもあれば deny する（Phase 3.8 で warn から切り替えた）。スキルを読んだセッションでも、
`material/30days-curriculum` へのシェル経由の書き込みはゲートが deny する（この検査を通らないため。読むだけのコマンドと検査コマンドは通す）。検査が例外で止まったときも deny する。
結果は `${TMPDIR:-/tmp}/redmine-clone-filepath-frame-<uid>.log`（JSON Lines）にも残る。自己テストは
`scripts/curriculum-qa/test_material_filepath_frame.py`（check_quality.sh の SELF_TESTS）。

検査だけを外すには `material_filepath_frame.py` を消す。ゲートはファイルが無ければ呼ばない。
