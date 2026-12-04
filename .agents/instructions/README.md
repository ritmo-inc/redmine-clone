# `.agents/instructions` の対応表

Copilot 用の写しを廃止し、AI が読む決まりの正本をこのディレクトリへ寄せた。2026-11-27 時点で `prompt/instructions/` にあった各ファイルは、内容を変えずに次の対応で残っている。

| 旧 `prompt/instructions/` | 現在の正本 | 旧 `.github/instructions/` の写し |
|---|---|---|
| `code-review.instructions.md` | `.agents/instructions/code-review.instructions.md` | `code-review.instructions.md`（symlink・廃止） |
| `curriculum-quality-gate.instructions.md` | `.agents/instructions/curriculum-quality-gate.instructions.md` | `curriculum-quality-gate.instructions.md`（symlink・廃止） |
| `ecc-common-coding-style.md` | `.agents/instructions/ecc-common-coding-style.md` | `ecc-common-coding-style.instructions.md`（symlink・廃止） |
| `ecc-common-patterns.md` | `.agents/instructions/ecc-common-patterns.md` | `ecc-common-patterns.instructions.md`（symlink・廃止） |
| `ecc-common-performance.md` | `.agents/instructions/ecc-common-performance.md` | `ecc-common-performance.instructions.md`（symlink・廃止） |
| `ecc-common-security.md` | `.agents/instructions/ecc-common-security.md` | `ecc-common-security.instructions.md`（symlink・廃止） |
| `ecc-common-testing.md` | `.agents/instructions/ecc-common-testing.md` | `ecc-common-testing.instructions.md`（symlink・廃止） |
| `no-obvious-comments.md` | `.agents/instructions/no-obvious-comments.md` | `no-obvious-comments.instructions.md`（symlink・廃止） |
| `performance.instructions.md` | `.agents/instructions/performance.instructions.md` | `performance.instructions.md`（symlink・廃止） |
| `prohibitions.instructions.md` | `.agents/instructions/prohibitions.instructions.md` | `prohibitions.instructions.md`（symlink・廃止） |
| `python.instructions.md` | `.agents/instructions/python.instructions.md` | `python.instructions.md`（symlink・廃止） |
| `quality.instructions.md` | `.agents/instructions/quality.instructions.md` | `quality.instructions.md`（symlink・廃止） |
| `testing.instructions.md` | `.agents/instructions/testing.instructions.md` | `testing.instructions.md`（symlink・廃止） |

`.github/copilot-instructions.md` は AGENTS.md の写しだったため廃止した。Gemini 用の `.gemini/styleguide.md` はレビュー bot が読む生成物なので残す。
