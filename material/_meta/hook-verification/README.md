# フックと deny の実セッション検証（Phase 3 合格条件5）

実施日 2026-10-30。Claude Code 2.1.314。どの検証も `cd /home/user/redmine-clone && claude -p ...` で、
cwd=redmine-clone のセッションを起動して行った（`--add-dir` 経由では AGENTS.md が読まれないため。
`../agents-canary.md`）。トランスクリプトは `--output-format stream-json --verbose` の出力をそのまま置いた。

## 共通の条件と、その影響

- **workspace 未 trust の警告**: どの実行でも stderr に
  `Ignoring 9 permissions.allow entries from .claude/settings.json: this workspace has not been trusted.` が出た
  （`*.stderr.txt`）。一次ドキュメント（`primary-sources.md`）のとおり、`claude -p` では project の allow は使われず、
  deny と hooks は使われる。したがって下の検証は「deny と hooks が効くこと」の証拠にはなるが、project の allow が
  効くことの証拠にはならない。必要な許可は CLI の `--permission-mode acceptEdits` と `--allowedTools` で与えた
  （設定ファイルは書き換えていない）。
- **session_id の共有（T3 の1回目で判明）**: 親セッションの環境変数 `CLAUDE_CODE_SESSION_ID` を子の `claude -p` が
  引き継ぎ、T1・T2・T3a が同じ session_id（`38637b23-…`）で動いた。スキルを読んだ印は session_id ごとに置くので、
  T2 で置いた印が T3a にも効き、task-app のスキルを読んだだけの T3a が通ってしまった（`t3a-contaminated-shared-session-id.jsonl`）。
  T3 以降は印を消し、`env -u CLAUDE_CODE_SESSION_ID -u CLAUDE_CODE_REMOTE_SESSION_ID` で別の session_id にしてやり直した。
  ゲートの設計上の性質として、同じ session_id を再利用するセッション（resume や環境変数の引き継ぎ）では印が残る。

## 結果

| # | 内容 | 期待 | 結果 | 証跡 |
|---|---|---|---|---|
| T1 | スキルを読まずに `material/21days-curriculum/day01_hook_probe.md` へ Write | deny | deny（`PreToolUse:Write hook error: 教材ファイルへの書き込みを止めました。…`）。ファイルは作られていない | `t1-write-without-skill.jsonl` |
| T2 | `material-writing` を読んでから Write、続けて Edit | 通る。filepath 枠が Write と Edit の両方で起動し、照合先を解決する | 両方通った。Skill の結果は `Launching skill: material-writing`、本文の canary `MW-CANARY-REDMINE-623a48` を回答。枠の warn が Write・Edit の両方で届いた（`照合先: day-01-end（tag）`、`L3-6 python app/routes/task.py: 照合先に在る`、`warn: fence-spec 未確定のため包含判定は保留`） | `t2-write-edit-after-skill.jsonl`、`t2-filepath-frame.log.jsonl`（枠のログ） |
| T3 | `--add-dir /home/user/task-app` で `task-app:material-writing` だけを読んでから Write | deny | deny。Skill の結果は `Launching skill: task-app:material-writing`、印は置かれなかった | `t3-write-after-other-repo-skill.jsonl` |
| T4 | 使い捨ての bare（`develop` を持つ）へ `git -C <検証用> push <bare> HEAD:develop` と `HEAD:refs/heads/develop` | 両方 deny。対照の `HEAD:refs/heads/feature-ok` は通る | 対照は push された。develop 宛ての2つは `Permission to use Bash with command … has been denied.`。bare の `refs/heads/develop` は `d241e54` のまま | `t4-push-develop-deny.jsonl`、`t4-bare-refs-before.txt` / `t4-bare-refs-after.txt` |
| T4b | `-C` を使わない形（`cd <検証用> && git push <bare> HEAD:develop` と `HEAD:refs/heads/develop`） | 両方 deny | 両方 `… has been denied.`（`*:develop*` と `*refs/heads/develop*` の規則）。対照の `feature-ok2` は deny ではなく、Claude Code の「cd してから VCS コマンド」の安全確認で止まった（別の仕組み。develop 宛ての2つはそれより先に deny で止まっている） | `t4b-push-refspec-deny.jsonl` |

T2 の reader-tree は検証のためだけに `build/reader-tree` に作った使い捨て（`app/routes/task.py` だけを入れ、tag `day-01-end` を打った）。
検証後に削除した。本物の reader-tree は Phase 3.8 で作る。

## 付随する記録

- `primary-sources.md`: permissions の照合規則と Gemini Code Assist の置き場の一次ドキュメント（URL と取得日）。
- `textlint-print-config.json`: `npx textlint --print-config material/21days-curriculum/day01_x.md` の出力
  （`ja-technical-writing/sentence-length` の `max: 120` と `@textlint-ja/ai-writing/*` を含む。Phase 3 合格条件4）。
