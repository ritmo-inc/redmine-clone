#!/usr/bin/env python3
"""sale_package.py の退行テスト。

sale_package は scaffold-manifest.json と `Makefile` の `zip-export` を読んで「ZIP に何が入るか」を答える。
読み方が崩れると、check_zip_reference が ZIP に無い照合先を通したり、ZIP に在る照合先を
赤くしたりする。ここでは2つを固定する。

1. Makefile の書き方（行末 `\\` の継続、`-x@FILE`、`-x` の後ろの複数パターン）を読めること。
   一時ディレクトリに置いた見本の Makefile で確かめる。実物の Makefile を変えても意味が変わらない。
2. 実物の manifest と Makefile について、区分・除外の宣言と in_zip の答えが食い違わないこと。
   実際に zip を走らせた突き合わせは test_build_zip.py が受け持つ。
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from sale_package import (  # noqa: E402
    exclude_patterns,
    in_zip,
    is_in_zip,
    zip_command,
    zip_exclude_files,
    zip_exclude_patterns,
)

SAMPLE_MAKEFILE = """.PHONY: zip-export

zip-export:
\tmkdir -p dist
\tzip -r dist/x.zip . \\
\t\t-x@.gitignore \\
\t\t-x ".git/*" \\
\t\t-x "material/*" "prompt/*" \\
\t\t-x "AGENTS.md"
\t@echo done

other:
\tzip -r dist/other.zip . -x "should-not-be-read/*"
"""

SAMPLE_GITIGNORE = "# comment\n__pycache__/\n*.pyc\n\n.venv\n"


def check_parse() -> tuple[int, int]:
    failed = 0
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        mk = root / "Makefile"
        mk.write_text(SAMPLE_MAKEFILE, encoding="utf-8")
        (root / ".gitignore").write_text(SAMPLE_GITIGNORE, encoding="utf-8")
        zip_command.cache_clear()

        words = zip_command(mk)
        if words[:3] != ("zip", "-r", "dist/x.zip"):
            failed += 1
            print(f"  ❌ zip-export の zip 行を読めていない: {words[:4]}")
        want = (".git/*", "material/*", "prompt/*", "AGENTS.md")
        if zip_exclude_patterns(mk) != want:
            failed += 1
            print(f"  ❌ -x のパターン: 期待 {want} / 実際 {zip_exclude_patterns(mk)}")
        if zip_exclude_files(mk) != (".gitignore",):
            failed += 1
            print(f"  ❌ -x@FILE: {zip_exclude_files(mk)}")
        pats = exclude_patterns(mk, root)
        if "should-not-be-read/*" in pats:
            failed += 1
            print("  ❌ 別ターゲットの -x まで読んでいる")
        if "*.pyc" not in pats or "__pycache__/" not in pats:
            failed += 1
            print(f"  ❌ .gitignore の行がパターンに入っていない: {pats}")

        # zip と同じ一致規則。`*` は `/` をまたぐ。`.gitignore` の書式は解釈しない。
        rules = [
            ("app/routes/task.py", True),
            ("material/30days-curriculum/day01_x.md", False),
            ("prompt/agents/planner.md", False),
            ("AGENTS.md", False),
            ("app/__pycache__/x.pyc", False),  # `*.pyc` は `/` をまたいで一致する
            ("app/__pycache__/x.txt", True),  # `__pycache__/` はディレクトリの格納名にしか一致しない
            (".venv/bin/python", True),  # `.venv` は格納名 `.venv` にしか一致しない
            ("docs/AGENTS.md", True),  # パターンは格納名の全体に当てる
        ]
        for name, want_in in rules:
            if is_in_zip(name, pats) is not want_in:
                failed += 1
                print(f"  ❌ is_in_zip({name!r}) が {not want_in}（期待 {want_in}）")
    zip_command.cache_clear()
    return failed, 5 + len(rules)


def check_real_makefile() -> tuple[int, int]:
    """実物の Makefile で、宣言と in_zip の答えが揃っていることを見る。"""
    failed = 0
    # Phase 3.7 から ZIP は Day0 の scaffold だけ。完成品の app/routes・tests・README は入らず、
    # 配布（seed.py・pyproject.toml・mypy.ini など）と stub の base.html は入る。
    cases = [
        ("README.md", False),
        ("app/routes/task.py", False),
        ("app/routes/", False),
        ("app/__init__.py", False),
        ("app/", True),
        ("app/seed.py", True),
        ("app/templates/base.html", True),
        ("pyproject.toml", True),
        ("poetry.toml", True),
        ("mypy.ini", True),
        ("tests/", False),
        ("AGENTS.md", False),
        ("render.yaml", False),
        ("material/", False),
        ("prompt/prompt.md", False),
        ("prompt/does-not-exist.md", False),
    ]
    for loc, want_in in cases:
        if in_zip(loc) is not want_in:
            failed += 1
            print(f"  ❌ in_zip({loc!r}) が {not want_in}（期待 {want_in}。scaffold-manifest.json と Makefile の zip-export を確認）")
    return failed, len(cases)


def main() -> int:
    failed = 0
    total = 0
    for f, t in (check_parse(), check_real_makefile()):
        failed += f
        total += t
    if failed:
        print(f"❌ sale_package 自己テスト {failed}/{total} 失敗")
        return 1
    print(f"✅ sale_package 自己テスト {total}/{total} 合格")
    return 0


if __name__ == "__main__":
    sys.exit(main())
