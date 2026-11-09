# 一次ドキュメントの確認記録（Phase 3）

## Claude Code の permissions（取得日 2026-10-30）

URL: https://code.claude.com/docs/en/permissions

settings.json の deny を決めるときに確かめた点（原文の要旨と引用）:

| 論点 | ドキュメントの記述 | settings.json への反映 |
|---|---|---|
| `*` の意味 | "A `*` in a Bash rule matches any text, including spaces" | `Bash(git push *:develop*)` は `git push <remote> HEAD:develop` の `:develop` 以降まで覆う |
| 末尾 `*` と空白 | "A `*` at the end, with a space before it, also matches the bare command" / "The space before a trailing `*` is part of the rule" | `Bash(flask db downgrade*)` は空白なしで書き、引数の有無どちらも止める |
| `:` を含む場合 | "The `:*` suffix is an equivalent way to write a trailing wildcard ... The `:*` form is only recognized at the end of a pattern. In a pattern like `Bash(git:* push)`, the colon is treated as a literal character" | `*:develop*` の `:` は途中にあるので文字どおりの `:` として照合される（refspec の `HEAD:develop` に当たる） |
| `git -C` の前置 | "A push written another way, such as `git -C . push`, isn't matched" / 表: `Bash(git push *)` は `git -C . push origin main` を止めない | `Bash(git -C * push *develop*)` を別に置く |
| 複合コマンド | "Deny and ask rules apply when any subcommand matches them, including a command nested inside a subshell, a command substitution, or a control-flow body" | `cd x && git push ...` も deny が効く |
| 先頭の環境変数 | "A deny or ask rule matches past any leading assignment" | `FOO=1 git push ...` も止まる |
| 限界 | "a deny or ask rule covers the invocation Claude usually produces and isn't a security boundary around the program" / `git -c push.default=current push`、`git 'push'` は止まらない | deny は誤操作の防止として使う。develop への push を防ぐ最後の壁は、push を `git push origin HEAD:refs/heads/ccr-...` の形だけにする運用（プラン §10） |
| 優先順位 | "If a tool is denied at any level, no other level can allow it" / "deny rules from any scope are evaluated before allow rules" | allow に `git push *` を入れなくても、ユーザー設定の allow が deny を上書きすることは無い |
| workspace trust | "`permissions.allow` rules ... apply them only after you accept the workspace trust dialog ... `deny` and `ask` rules aren't affected" / "A `claude -p` run or an SDK session never shows it" / `claude -p` で未 trust のときは allow が "Not used" で、hooks は "Used" | `claude -p` の検証では project の allow は無視され、deny と hooks は効く。トランスクリプトの警告もこの挙動 |
| defaultMode の値 | `default`（`manual` は別名）・`acceptEdits`・`plan`・`auto`・`dontAsk`・`bypassPermissions` | 旧設定 `"default": "bypassPermission"` はキー名も値も誤り。`"defaultMode": "default"` にした |

## Gemini Code Assist の設定ファイルの置き場（取得日 2026-10-30）

- https://docs.cloud.google.com/gemini/docs/code-review/customize-repo-review
  （旧 URL https://developers.google.com/gemini-code-assist/docs/customize-gemini-behavior-github から 301）
  — "adding a `config.yaml` file to a `.gemini/` folder located in the root of each of your repositories"。
  config.yaml のキー: `have_fun`・`ignore_patterns`・`memory_config.disabled`・`code_review.disable`・
  `code_review.comment_severity_threshold`・`code_review.max_review_comments`・
  `code_review.pull_request_opened.{help,summary,code_review,include_drafts}`。styleguide のパスを変えるキーは無い。
- https://docs.cloud.google.com/gemini/docs/code-review/style-guide
  — "by adding a `styleguide.md` Markdown file to the `.gemini/` root folder of your repository"。

結論: 置き場は `.gemini/` の1か所。`.github/gemini/`（`styleguide.path` キーを使っていた）は文書化された置き場ではないので削除し、
`scripts/sync-ai-rules.sh` が `.gemini/config.yaml` と `.gemini/styleguide.md` を AGENTS.md から生成する。
