# AGENTS.md が読まれる経路のカナリア確認（2026-10-30）

Claude Code 2.1.314 で、指示ファイルに一時的な canary 行を足し（commit しない）、
`claude -p "…CANARY: で始まる行を、ツールを使わず文脈にあるものだけで答えて" --max-turns 1` で確かめた。

| 起動のしかた | CLAUDE.md だけがある場合（対照） | AGENTS.md だけがある場合（redmine-clone） |
|---|---|---|
| cwd=リポジトリ | — | 読まれた（`RC-AGENTS-4482` を回答） |
| cwd=親ディレクトリ（/home/user） | 読まれない（NONE） | 読まれない |
| `--add-dir <repo>` | — | 読まれない |
| `--add-dir <repo>` + `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1` | 読まれた（`CTL-CLAUDE-1190`） | 読まれない |

一次ドキュメント: https://code.claude.com/docs/en/memory （2026-10-30 取得）。CLAUDE.md が無ければ AGENTS.md を読むが、
`--add-dir` と `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD` の組み合わせでは読まない、という注記と一致した。

## 結論

- 親ディレクトリから起動すると、CLAUDE.md でも AGENTS.md でも最初は読まれない。AGENTS.md へ移したことで悪くなる経路ではない。
- `--add-dir` で足したリポジトリでは、CLAUDE.md は読まれ、AGENTS.md は読まれない。ここが移行で失う経路。
- redmine-clone は #118 で互換 shim を残さないと決めているので、shim は置かない。代わりに AGENTS.md の冒頭と
  教材執筆の Workflow の起動条件で「redmine-clone の作業は cwd=/home/user/redmine-clone のセッションで行う」と決める。
- task-app は #118 の制約が無いので、CLAUDE.md を `@AGENTS.md` の1行だけの shim にして残す。

## 追記: task-app の shim（`CLAUDE.md` = `@AGENTS.md` の1行）

| 起動のしかた | 結果 |
|---|---|
| cwd=/home/user/task-app | AGENTS.md の canary（`TA-SHIM-5520`）を回答。shim の取り込みが効いた |
| `--add-dir /home/user/task-app` + `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1` | NONE。CLAUDE.md は読まれたが `@AGENTS.md` は展開されなかった |

shim は cwd=リポジトリの経路を守るが、`--add-dir` の経路は守れない。task-app の AGENTS.md にも、cwd=リポジトリで起動する前提を書いた。
