#!/usr/bin/env python3
"""貼り先の目印を、どの書き方でも読み取れることの退行テスト。

教材は貼り先を filepath の目印で示す。書き方はファイルの種類で変わる。

- Python・TOML・INI: `# filepath: app/...`
- Jinja テンプレート: `{# filepath: app/templates/... #}`。`#` だけの行は Jinja では
  地の文になり、画面にそのまま文字として出てしまう
- 素の HTML: `<!-- filepath: ... -->`

検査側がどれか1つしか読めないと、ブロックと貼り先の対応が切れて、
書き込み先ごとの連結（concat_by_file）や実在検査が黙って素通りする。
全部の書き方を置いて、値が同じに取れることと、連結に入ることを確かめる。
"""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from curriculum_blocks import (  # noqa: E402
    FILEPATH,
    concat_by_file,
    filepath_value,
    has_filepath_marker,
    iter_blocks,
)


CASES = [
    ("# filepath: app/routes/task.py", "app/routes/task.py"),
    ("    {# filepath: app/templates/task/list.html #}", "app/templates/task/list.html"),
    ("<!-- filepath: app/templates/base.html -->", "app/templates/base.html"),
    (
        "{# filepath: app/templates/task/list.html（同じファイルの続き） #}",
        "app/templates/task/list.html（同じファイルの続き）",
    ),
    ("# filepath: migrations/env.py", "migrations/env.py"),
    # 移植元の書き方も読む。読めないと、説明用に残した断片が「目印なし」と数えられる。
    ("// filepath: static/app.js", "static/app.js"),
]

NOT_MARKERS = [
    "filepath = 'app/routes/task.py'",
    "{# ナビゲーション #}",
    "# 完成版: 送信ボタン",
    # 閉じの `#}` が無い。貼ると Jinja の構文エラーになるので、目印として数えてはいけない。
    "{# filepath: app/templates/task/list.html",
    # 閉じの `-->` が無い HTML コメントも同じ。
    "<!-- filepath: app/templates/base.html",
]

MARKDOWN = """# 見出し

```python
# filepath: app/routes/task.py
from flask import Blueprint
```

```jinja
{# filepath: app/templates/task/list.html #}
<ul>
  {% for task in tasks %}<li>{{ task.title }}</li>{% endfor %}
</ul>
```

```html
<!-- filepath: app/templates/base.html -->
<!doctype html>
```

```bash
# filepath: ターミナル
poetry run flask run
```
"""


def check_extraction() -> list[str]:
    """抽出と収集の実経路で、どの書き方の目印も効くことを確かめる。"""
    fails = []
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "day03_タスク一覧.md"
        path.write_text(MARKDOWN, encoding="utf-8")
        blocks = list(iter_blocks(MARKDOWN, path.name))
        grouped = concat_by_file([path])

    targets = [b.target for b in blocks]
    want = [
        "app/routes/task.py",
        "app/templates/task/list.html",
        "app/templates/base.html",
        "ターミナル",
    ]
    if targets != want:
        fails.append(f"❌ iter_blocks が貼り先を取れていない: {targets}")

    if any(FILEPATH.match(line) for block in blocks for line in block.lines):
        fails.append("❌ iter_blocks が目印の行を写経対象へ混ぜている")

    # Jinja のブロックが書き込み先ごとの連結に入ること。入らないと、テンプレートの
    # 写経が連結・照合のどちらの検査にも載らない。
    if "app/templates/task/list.html" not in grouped:
        fails.append(f"❌ Jinja のブロックが concat_by_file に入っていない: {sorted(grouped)}")
    if "app/templates/base.html" not in grouped:
        fails.append(f"❌ HTML のブロックが concat_by_file に入っていない: {sorted(grouped)}")
    if "app/routes/task.py" not in grouped:
        fails.append(f"❌ Python のブロックが concat_by_file に入っていない: {sorted(grouped)}")
    # 端末で打つコマンドは実ファイルではない。連結に入ると、存在しないファイルが組み上がる。
    if "ターミナル" in grouped:
        fails.append("❌ bash のブロックが concat_by_file に入っている")

    for code, want_marker in (
        ("{# filepath: app/templates/a.html #}\n<div></div>", True),
        ("{# filepath: app/templates/a.html\n<div></div>", False),
        ("<!-- filepath: app/templates/a.html -->\n<div></div>", True),
    ):
        if has_filepath_marker(code) is not want_marker:
            fails.append(f"❌ has_filepath_marker の判定が違う: {code!r}")

    return fails


def main() -> int:
    failed = 0

    for line, want in CASES:
        m = FILEPATH.match(line)
        if m is None:
            print(f"❌ 目印として読めていない: {line!r}")
            failed += 1
            continue
        got = filepath_value(m)
        if got != want:
            print(f"❌ 値が違う: {line!r} → {got!r}（期待 {want!r}）")
            failed += 1

    for line in NOT_MARKERS:
        if FILEPATH.match(line) is not None:
            print(f"❌ 目印でない行を目印として拾った: {line!r}")
            failed += 1

    extraction_fails = check_extraction()
    for msg in extraction_fails:
        print(msg)
    failed += len(extraction_fails)

    total = len(CASES) + len(NOT_MARKERS) + 9
    if failed:
        print(f"❌ 貼り先の目印 {total - failed}/{total} 合格")
        return 1
    print(f"✅ 貼り先の目印 自己テスト {total}/{total} 合格")
    return 0


if __name__ == "__main__":
    sys.exit(main())
