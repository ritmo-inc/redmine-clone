#!/usr/bin/env python3
"""技術スタックチェックスクリプト（Flask 版）

教材のコードが、AGENTS.md「教材の仕様」節の技術の範囲から外れていないかを見る。

- 別の Web フレームワーク（Django・FastAPI・Bottle・Tornado・Pyramid）の import は禁止。
  読者は Flask の書き方しか習っていないので、混ざると写経しても動かず、直し方も分からない。
- `# type: ignore` と `# noqa` は禁止。型や lint のエラーを黙らせる書き方を初心者に教えると、
  エラーを読む習慣が育たない（プラン §12 #24）。
- 範囲外の JavaScript（jQuery・Chart.js・D3.js）の読み込みは禁止。
- Flask の import が1つも無い日は警告だけ出す。環境構築や Python 入門の日は Flask を使わない。

移植元（姉妹教材）の同名検査は、指定の UI 部品ライブラリが必須で別のライブラリは禁止、を見ていた。考え方（禁止パターンを
1か所に並べ、自己テストが全件に検出例を持つ）はそのまま、中身を Flask の範囲に置き換えた。
"""

import re
import sys

# 検査しない言語。端末で打つコマンドと図は教材のコードではない。
SKIPPED_LANGS = ('mermaid', 'bash', 'shell', 'sh', 'text', 'console')


def check_tech_stack(filepath: str) -> bool:
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    errors = []
    warnings = []

    # コードブロックを抽出
    code_block_pattern = r'```(\w+)?[^\n]*\n(.*?)```'
    code_blocks = re.findall(code_block_pattern, content, re.DOTALL)

    # 禁止パターン（正規表現, 表示名）
    forbidden_patterns = [
        (r"^\s*(?:from|import)\s+django\b", "Django"),
        (r"^\s*(?:from|import)\s+fastapi\b", "FastAPI"),
        (r"^\s*(?:from|import)\s+bottle\b", "Bottle"),
        (r"^\s*(?:from|import)\s+tornado\b", "Tornado"),
        (r"^\s*(?:from|import)\s+pyramid\b", "Pyramid"),
        (r"#\s*type:\s*ignore", "# type: ignore"),
        (r"#\s*noqa\b", "# noqa"),
        (r"<script[^>]+jquery", "jQuery"),
        (r"<script[^>]+chart(?:\.umd)?(?:\.min)?\.js|<script[^>]+/chart\.js", "Chart.js"),
        (r"<script[^>]+\bd3(?:\.v\d+)?(?:\.min)?\.js", "D3.js"),
    ]

    # Flask を使っていると分かる書き方
    flask_patterns = [
        r"^\s*from\s+flask(?:_[a-z]+)?\b",
        r"^\s*import\s+flask\b",
        r"\{%\s*(?:extends|block|for|if)\b",
    ]

    found = []
    flask_found = False

    for lang, code in code_blocks:
        if lang and lang.lower() in SKIPPED_LANGS:
            continue

        for pattern, name in forbidden_patterns:
            if re.search(pattern, code, re.IGNORECASE | re.MULTILINE):
                found.append(name)

        for pattern in flask_patterns:
            if re.search(pattern, code, re.MULTILINE):
                flask_found = True
                break

    for name in sorted(set(found)):
        errors.append(f"❌ 技術の範囲外: {name}")

    if flask_found:
        print("✅ Flask パターン検出")
    elif code_blocks:
        warnings.append("⚠️ Flask パターンが検出されませんでした")

    for warning in warnings:
        print(warning)

    for error in errors:
        print(error)

    if errors:
        print("❌ 技術スタックチェックFAIL")
        return False

    print("✅ 技術スタックチェックPASS")
    return True


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("使用法: python check_tech_stack.py <filepath>")
        sys.exit(1)

    success = check_tech_stack(sys.argv[1])
    sys.exit(0 if success else 1)
