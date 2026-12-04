---
description: redmine-clone の AI 指示システム（姉妹教材の prompt/ 構成を Flask 向けに移植）
---

# ⚡ redmine-clone AI 指示システム

このファイルは `prompt/` の入口である。教材の仕様（日数・学習者・1日の量・置き場）と Critical Checklist は
`AGENTS.md` が正本で、ここでは繰り返さない。教材の文章の書き方は `.claude/skills/material-writing/SKILL.md` が唯一の権威。

## Instructions一覧

`.agents/instructions/` が正本。Claude Code・Codex などは必要な時にこのディレクトリを直接読む。エージェント定義は `.claude/agents/`、作業モード別の補足は `.claude/contexts/` に置く。

### 常時読み込み（すべての作業で適用）

| ファイル名 | 説明 |
|-----------|------|
| [quality.instructions.md](../.agents/instructions/quality.instructions.md) | 実装ルール、絶対禁止事項、lint（flake8・mypy・black・isort）規約、リポジトリヘルスチェック |
| [code-review.instructions.md](../.agents/instructions/code-review.instructions.md) | コードレビューガイドライン、PRレビューポリシー |
| [no-obvious-comments.md](../.agents/instructions/no-obvious-comments.md) | 自明なコメント禁止 |
| [performance.instructions.md](../.agents/instructions/performance.instructions.md) | コンテキストウィンドウ最適化 |
| [prohibitions.instructions.md](../.agents/instructions/prohibitions.instructions.md) | 絶対禁止事項 |
| [ecc-common-coding-style.md](../.agents/instructions/ecc-common-coding-style.md) | ECC: Common coding style (all languages) |
| [ecc-common-patterns.md](../.agents/instructions/ecc-common-patterns.md) | ECC: Common design patterns |
| [ecc-common-performance.md](../.agents/instructions/ecc-common-performance.md) | ECC: Common performance rules |
| [ecc-common-security.md](../.agents/instructions/ecc-common-security.md) | ECC: Common security rules |
| [ecc-common-testing.md](../.agents/instructions/ecc-common-testing.md) | ECC: Common testing standards |

### 条件付きルール（該当ファイル編集時のみ自動適用）

| ファイル名 | 対象 | 説明 |
|-----------|------|------|
| [python.instructions.md](../.agents/instructions/python.instructions.md) | `**/*.py` | Python 規約（Flask / SQLAlchemy / Flask-Migrate） |
| [testing.instructions.md](../.agents/instructions/testing.instructions.md) | `tests/**/*.py` | TDD、pytest の書き方 |
| [curriculum-quality-gate.instructions.md](../.agents/instructions/curriculum-quality-gate.instructions.md) | `material/**` | 教材品質ゲート |

---

## コマンド & ショートカット

- `/plan`: 詳細作業計画提示
- `/debug`: バグ根本原因分析
- `/issue`: 改善提案・Issue起票（起票は明示の依頼があるときだけ）
- `/spec`: 仕様書作成・更新
- `/cmt`: コード意図説明コメント・ドキュメント追加（日本語）
- `/research`: 作業必要情報収集・理解深化
- `/prompt`: 他AI向けプロンプト作成・ルール言語化
- `good`: 今の良い振る舞いをルール化してプロンプトに追加
- `bad`: 今の悪い振る舞いを禁止事項としてプロンプトに追加

コマンドの本体はユーザー設定のスキルにある。無い環境では、上の意味どおりに手作業で行う。

---

## プロジェクト概要

**redmine-clone** — Flask で作るタスク管理アプリと、それを完全未経験の学習者が30日で写経して作れるようにする教材。

- 完成品は `app/`・`tests/`・`migrations/`。教材は `material/30days-curriculum/`。
- 検査スクリプト（`scripts/curriculum-qa/`）と文章スキルは、同じ題材を TypeScript で作った姉妹教材から移植した。移植の仕分けは `material/_meta/qa-port-triage.md`。

## 技術スタック（版は `poetry.lock` の値）

| 区分 | 使うもの |
|---|---|
| 言語 | Python 3.14（`pyproject.toml` の `python`） |
| Web | Flask 3.1.3、Jinja2 3.1.6、Flask-Login 0.6.3、Flask-WTF 1.3.0 |
| DB | SQLAlchemy 2.0.55、Flask-SQLAlchemy 3.1.1、Flask-Migrate 4.1.0。手元は SQLite、本番は PostgreSQL（psycopg 3.3.6） |
| 本番 | gunicorn 21.2.0（`render.yaml`） |
| 品質 | pytest 8.4.2、black 24.10.0、isort 6.1.0、flake8 7.5.0、mypy 1.20.2（`bash script/ci-fast.sh`） |
| 依存管理 | Poetry 2.5.1（`poetry.toml` で `.venv` をリポジトリ内に作る） |
| 教材の lint | textlint（`package.json`、`npm run lint:text`） |
