# prompt/ 移植の仕分け（task-app → redmine-clone）

Phase 3 の指示体系の移植で、task-app の `prompt/` 配下を3群に分けた記録。移植元は task-app の作業ブランチ（commit `82ea7ed`）。

- **A 群**: そのままコピー（`applyTo` だけ変えたものを含む）
- **B 群**: Next.js / TypeScript / Prisma / tRPC / Biome / Vitest / npm / 3000 の記述を、Flask / Python / SQLAlchemy＋Flask-Migrate / flake8＋mypy / pytest / poetry / `flask run` に置き換えた
- **C 群**: 移さない

symlink は task-app と同じ形で作り直した: `.github/instructions/*.instructions.md` → `prompt/instructions/`、`.claude/agents/*.md` → `prompt/agents/`、`.claude/contexts/*.md` → `prompt/contexts/`。

## A 群・B 群

| ファイル | 群 | 内容 |
|---|---|---|
| `agents/architect.md` | B | 構成例を Flask + Jinja + SQLAlchemy/Flask-Migrate（Render）に置き換え |
| `agents/chief-of-staff.md` | A | そのままコピー |
| `agents/code-reviewer.md` | B | TS/React の例と観点を Python・Jinja・Flask・SQLAlchemy の観点に置き換え |
| `agents/database-reviewer.md` | A | そのままコピー |
| `agents/doc-updater.md` | B | 解析コマンドを `flask routes`・`rg`・`ast` に置き換え |
| `agents/harness-optimizer.md` | A | そのままコピー |
| `agents/loop-operator.md` | A | そのままコピー |
| `agents/planner.md` | B | 例のファイルパスを `app/routes/*.py`・`app/templates/` に置き換え |
| `agents/python-reviewer.md` | A | そのままコピー |
| `agents/refactor-cleaner.md` | B | 検出コマンドを flake8（F401 ほか）・mypy・`flask routes` に置き換え |
| `agents/security-reviewer.md` | B | npm audit / eslint を poetry・rg・semgrep に置き換え |
| `agents/tdd-guide.md` | B | テストコマンドを `poetry run pytest`（--cov）に置き換え |
| `commands/codex-exec.md` | A | そのままコピー |
| `contexts/dev.md` | A | そのままコピー |
| `contexts/research.md` | A | そのままコピー |
| `contexts/review.md` | A | そのままコピー |
| `instructions/autonomous-execution.instructions.md` | B | 設定ファイル・テスト・lint のコマンドを Poetry 系に置き換え、`/multi-review` が無い環境の代替を追記 |
| `instructions/code-review.instructions.md` | B | TS 型安全チェックを Python（type: ignore・noqa・except）に、React の設計観点を Flask の観点に置き換え。存在しない参照（review-perspectives.md・code-review-templates.md）を agents/code-reviewer.md に付け替え |
| `instructions/core-mission.instructions.md` | B | 類似ファイルの例を pyproject/poetry.lock/config.py に置き換え。存在しない trial-and-error.instructions.md への参照を付け替え |
| `instructions/curriculum-quality-gate.instructions.md` | B | 30日（当初は21日）・material/30days-curriculum・Flask の照合項目（import・url_for・テンプレ変数）に置き換え |
| `instructions/data-driven-execution.instructions.md` | B | 証拠の例を app/routes の Python ファイルに置き換え |
| `instructions/ecc-common-agents.md` | A | 本文はそのまま。`applyTo` だけ `**/*.py,**/*.html` に変更 |
| `instructions/ecc-common-coding-style.md` | A | 本文はそのまま。`applyTo` だけ `**/*.py,**/*.html` に変更 |
| `instructions/ecc-common-development-workflow.md` | B | 壊れた相対リンク（./git-workflow.md）を ecc-common-git-workflow.md に修正 |
| `instructions/ecc-common-git-workflow.md` | B | 壊れた相対リンク（./development-workflow.md）を修正 |
| `instructions/ecc-common-hooks.md` | A | 本文はそのまま。`applyTo` だけ `**/*.py,**/*.html` に変更 |
| `instructions/ecc-common-patterns.md` | A | 本文はそのまま。`applyTo` だけ `**/*.py,**/*.html` に変更 |
| `instructions/ecc-common-performance.md` | A | 本文はそのまま。`applyTo` だけ `**/*.py,**/*.html` に変更 |
| `instructions/ecc-common-security.md` | A | 本文はそのまま。`applyTo` だけ `**/*.py,**/*.html` に変更 |
| `instructions/ecc-common-testing.md` | A | 本文はそのまま。`applyTo` だけ `**/*.py,**/*.html` に変更 |
| `instructions/github-project.instructions.md` | A | 本文はそのまま。`applyTo` だけ `**/*.py,**/*.html` に変更 |
| `instructions/intentional-execution.instructions.md` | A | 本文はそのまま。`applyTo` だけ `**/*.py,**/*.html` に変更 |
| `instructions/no-obvious-comments.md` | B | 例を Python と Jinja に置き換え（「退会猶予30日」は仕様例として残す。stale-allowlist に記録） |
| `instructions/performance.instructions.md` | B | 疑似コードのパス・テストコマンドを Python 向けに置き換え、壊れた参照を修正 |
| `instructions/persona.instructions.md` | A | そのままコピー |
| `instructions/planning-dual-proposal.instructions.md` | B | React.cache / zod の例を Flask-Caching / WTForms の例に置き換え |
| `instructions/pre-mortem.instructions.md` | B | プロジェクト例を redmine-clone に、CLAUDE.md を AGENTS.md に置き換え |
| `instructions/prohibitions.instructions.md` | B | 教材パスを 30days-curriculum に、検証コマンドを ci-fast + pytest に置き換え |
| `instructions/python.instructions.md` | B | edu-creator 専用の規約を redmine-clone の Python 規約に（Pydantic → WTForms / SQLAlchemy / Flask-Migrate） |
| `instructions/quality.instructions.md` | B | ヘルスチェックを `poetry install && bash script/ci-fast.sh && poetry run pytest`（pytest は conftest 修正後）に、Biome 規約を flake8・mypy・black・isort に置き換え。Taskfile の記述は Phase 3.5 の仕分けまで移さない |
| `instructions/session-resilience.instructions.md` | B | `doc/plans/` を `material/_meta/plans/` に置き換え |
| `instructions/testing.instructions.md` | B | applyTo を `tests/**/*.py` に、例を pytest に置き換え |
| `instructions/workflow.instructions.md` | B | 設定ファイル・テスト・MCP 確認の記述を Python 向けに。React Native の行を削除 |
| `prompt.md` | B | task-app の入口の構成（Instructions 一覧・コマンド・概要・技術スタック）に揃えて書き直した。一覧から存在しないファイル（git / trial-and-error / essential-thinking / verification-mandate）を外し、壊れた相対パス（`prompt/instructions/ecc-*`）を直した。旧 redmine の prompt.md の教材仕様は AGENTS.md の「教材の仕様」節へ統合した |

## C 群（移さない）

| ファイル | 理由 |
|---|---|
| `agents/typescript-reviewer.md` | TypeScript 専用 |
| `agents/build-error-resolver.md` | tsc・Next.js のビルドエラー専用。Python に該当するビルド工程が無い |
| `agents/e2e-runner.md` | Playwright の TS テストを生成する前提。redmine-clone の E2E は selenium（dev 依存）で、別の書き方になる |
| `instructions/typescript.instructions.md` | TypeScript 専用 |
| `instructions/prisma.instructions.md` | Prisma 専用 |
| `instructions/ecc-ts-*.md`（5本） | TypeScript/JS 専用 |
| `instructions/edu-creator.instructions.md` | task-app 内の別ツール（edu-creator）の開発ガイド。redmine-clone に該当ディレクトリが無い |
| `templates/pro-pattern-template.md` | task-app の決定（Q3）と Prisma の例に依存する。redmine-clone では採否を決めていない |
| `prompt.md` の context-mode 節 | このリポジトリに設定の無い MCP（ctx_*）を前提にした経路規則 |
| `prompt.md` の a2z 追加ルール節 | AGENTS.md の Critical Checklist と重複する |

## 旧 redmine の指示ファイルの行き先

| 旧ファイル | 行き先 |
|---|---|
| `prompt/prompt.md`（旧版、1,399行） | 教材仕様 → AGENTS.md「教材の仕様」節（30日→21日→30日。2026-10-30 のユーザー決定で30日に戻した、学習者は完全未経験で Python 未インストール、Workdock は歴史的経緯の1段落）。人格 → `prompt/instructions/persona.instructions.md`。Taskfile を主な入口とする記述（旧 :218,:285）は Phase 3.5 の Taskfile.yml の仕分けまで移さない |
| `.claude/instructions.md` | AGENTS.md「教材の仕様」節へ統合して削除。30行ルールは25行に揃えた |
| `.github/gemini/`（config.yaml・styleguide.md） | `.gemini/` へ移し `scripts/sync-ai-rules.sh` の生成物にした（置き場の根拠は `hook-verification/primary-sources.md`） |
