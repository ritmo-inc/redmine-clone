---
applyTo: "material/**"
---

# Curriculum Quality Gate (教材品質ゲート)

## Absolute Rule
<!-- 絶対ルール -->

**Before writing any curriculum content, read `.claude/skills/material-writing/SKILL.md` and complete the 6-step thinking process (guide 04: 偏愛語スキャン → 実体判定 → 具体化 → 構文修正 → 語選択修正 → 重言除去).**

**NEVER report curriculum work as "complete" or "done" without running ALL quality check scripts and achieving ZERO failures.**
<!-- 品質チェックスクリプトを全て実行し、失敗ゼロを達成するまで、教材作業を「完了」「完成」と報告することは絶対禁止 -->

## Required Check Commands
<!-- 必須チェックコマンド -->

Before declaring any curriculum task complete, run ALL three gates in order:
<!-- 教材タスク完了報告の前に、以下の3ゲートを順番に実行すること -->

```bash
# Gate 1: 文章衛生チェック（textlint — AI臭・文体ブレ・誇張表現）
npm run lint:text                       # 対象は material/30days-curriculum/**/*.md だけ
# 自動修正: npm exec -- textlint --fix material/30days-curriculum/dayXX_xxx.md

# Gate 2: 統合品質チェック（単一ファイルまたはディレクトリ両対応）
bash scripts/curriculum-qa/check_quality.sh material/30days-curriculum/dayXX_xxx.md
bash scripts/curriculum-qa/check_quality.sh material/30days-curriculum/   # ディレクトリ指定も可

# 個別チェック（デバッグ用）
python3 scripts/curriculum-qa/check_visualization.py <day_file>     # テーブル≥4、スクショ≥3、Mermaid
python3 scripts/curriculum-qa/check_no_skip.py <day_file>           # 各Stepに確認ポイント(✅)とコードブロック
python3 scripts/curriculum-qa/check_step_length.py <day_file>       # 原則25行以下。理由付きの完全コピー単位例外はSKILL.mdに従う
python3 scripts/curriculum-qa/check_code_completeness.py <day_file> # # filepath: / {# filepath: #} / <!-- filepath: --> 必須
python3 scripts/curriculum-qa/check_tech_stack.py <day_file>        # 他フレームワークの import・# type: ignore・# noqa・範囲外の JS の禁止
python3 scripts/curriculum-qa/check_tone.py <day_file>              # 敬体一貫・AI構文ゼロ・関西弁混入ゼロ
python3 scripts/curriculum-qa/check_comprehension.py <day_file>     # 注釈なし専門用語・禁止表現・確認ポイント
```

## Pass Criteria
<!-- 合格基準 -->

| Check Script | Required Result |
|---|---|
| check_visualization.py | Tables ≥ 4, Screenshots ≥ 3, Mermaid ≥ 1 (if applicable) |
| check_no_skip.py | Every Step has: code block + ✅ confirmation point + filepath comment |
| check_step_length.py | At most 25 lines, except complete-copy units with the explicit marker and rationale required by material-writing |
| check_code_completeness.py | Code blocks identify their destination with a syntactically valid `filepath:` marker; Jinja templates use `{# filepath: ... #}` |
| check_tech_stack.py | Zero Django/FastAPI/Bottle/Tornado/Pyramid imports, zero `# type: ignore` / `# noqa`, zero jQuery/Chart.js/D3.js `<script>` tags |
| check_tone.py | 敬体一貫・AI構文ゼロ・関西弁混入ゼロ・英語直訳調ゼロ |

## Independent Reader Review

After the two automated gates, use a separate reviewer to read every section and report concrete observations under material-writing Gate 3. Zero findings is valid when coverage is evidenced; there is no minimum finding quota. Source review does not prove PDF readability or successful learner execution.

## Code-Curriculum Consistency Check (実コード照合)
<!-- コードと教材の一致確認 -->

After running automated checks, manually verify:
<!-- 自動チェック後、以下を手動確認 -->

1. **Import paths**: All `from app....` imports in tutorial code exist in `app/`
2. **Function signatures**: All function names and parameters match actual source code
3. **Endpoints**: All `url_for('blueprint.view')` calls match routes listed by `flask routes`
4. **Template variables**: All variables a template uses are passed by the view's `render_template()`

## Prohibited Behaviors
<!-- 禁止行為 -->

- ❌ Reporting "教材完成" without running `check_quality.sh`
- ❌ Running checks but ignoring failures ("残りは後で直します")
- ❌ Modifying check scripts to make them pass instead of fixing the curriculum
- ❌ Claiming "フォーマットは整った" without verifying code accuracy against `app/`
