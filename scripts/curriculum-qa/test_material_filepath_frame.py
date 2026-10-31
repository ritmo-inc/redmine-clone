#!/usr/bin/env python3
"""フックの filepath 一致検査（.claude/hooks/material_filepath_frame.py）の退行テスト。プラン §3-2 の4種。

1. 正しいブロック（reader-tree の実ファイルの写し）は通る
2. 手で1字変えたブロックは deny される
3. アンカー印と省略記号の付いた (b) ブロックは通る
4. 過去 Day の修正: reader-tree で Day の Step を直しても、tag を打ち直す前は deny、打ち直した後は通る

ほかに、Edit では触れたブロックだけを見ること、reader-tree が無ければ deny、fence-spec に合わないブロックは deny も見る。
一時ディレクトリに material/30days-curriculum と build/reader-tree（git）を作り、フックを ROOT に向けて実行する。
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOOK = HERE.parents[1] / ".claude/hooks/material_filepath_frame.py"
GIT_ID = ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false"]
results: list[tuple[str, bool, str]] = []

ROUTE_V1 = """from flask import Blueprint

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return "top"
"""
ROUTE_V2 = ROUTE_V1.replace('"top"', '"トップ"')


def case(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))


def git(tree: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(tree), *GIT_ID, *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {args}: {r.stderr}")
    return r.stdout.strip()


def make_root(d: Path, with_tree: bool = True) -> Path:
    root = d / "root"
    (root / "material/30days-curriculum").mkdir(parents=True)
    (root / "scripts").mkdir()
    (root / "scripts/curriculum-qa").symlink_to(HERE)
    if with_tree:
        tree = root / "build/reader-tree"
        (tree / "app/routes").mkdir(parents=True)
        git(tree.parent, "init", "-q", "-b", "main", "reader-tree")
        git(tree, "commit", "-q", "--allow-empty", "-m", "day 00")
        git(tree, "tag", "day-00-end")
        git(tree, "commit", "-q", "--allow-empty", "-m", "day 01")
        git(tree, "tag", "day-01-end")
        (tree / "app/routes/main.py").write_text(ROUTE_V1, encoding="utf-8")
        git(tree, "add", "-A")
        git(tree, "commit", "-q", "-m", "day 02")
        git(tree, "tag", "day-02-end")
        (tree / "app/routes/extra.py").write_text("x = 1\n", encoding="utf-8")
        git(tree, "add", "-A")
        git(tree, "commit", "-q", "-m", "day 03")
        git(tree, "tag", "day-03-end")
    return root


def run_hook(root: Path, tool: str, tool_input: dict) -> dict | None:
    payload = {"tool_name": tool, "tool_input": tool_input, "session_id": "t"}
    env = {**os.environ, "ROOT": str(root), "TMPDIR": str(root)}
    r = subprocess.run([sys.executable, "-I", str(HOOK)], input=json.dumps(payload), capture_output=True, text=True, env=env, timeout=60)
    if r.returncode != 0:
        raise RuntimeError(f"rc={r.returncode}: {r.stderr}")
    return json.loads(r.stdout) if r.stdout.strip() else None


def denied(out: dict | None) -> bool:
    return bool(out) and out["hookSpecificOutput"].get("permissionDecision") == "deny"  # type: ignore[index]


def block(body: str, lang: str = "python") -> str:
    return f"```{lang}\n{body.rstrip(chr(10))}\n```\n"


def day_md(*blocks: str) -> str:
    return "# Day 02\n\n## Step 1\n\n" + "\n説明。\n\n".join(blocks)


def main() -> int:
    with tempfile.TemporaryDirectory() as d:
        root = make_root(Path(d))
        md = root / "material/30days-curriculum/day02_top.md"
        whole = block("# filepath: app/routes/main.py\n" + ROUTE_V1)
        out = run_hook(root, "Write", {"file_path": str(md), "content": day_md(whole)})
        case("1. 正しいブロック（実ファイルの写し）は通る", not denied(out), json.dumps(out, ensure_ascii=False))

        typo = block("# filepath: app/routes/main.py\n" + ROUTE_V1.replace("index", "indx"))
        out = run_hook(root, "Write", {"file_path": str(md), "content": day_md(typo)})
        case("2. 手で1字変えたブロックは deny", denied(out), json.dumps(out, ensure_ascii=False))

        anchor = block("# filepath: app/routes/main.py\n# ◆ index を置き換え\n@main_bp.route(\"/\")\n# ...\n    return \"top\"\n# ◆ import に追加\nfrom flask import Blueprint")
        out = run_hook(root, "Write", {"file_path": str(md), "content": day_md(anchor)})
        case("3. アンカー印と省略記号の付いた (b) ブロックは通る", not denied(out), json.dumps(out, ensure_ascii=False))
        bad_anchor = block("# filepath: app/routes/main.py\n# ◆ index を置き換え\n@main_bp.route(\"/\")\ndef index():\n    return \"TOP\"")
        out = run_hook(root, "Write", {"file_path": str(md), "content": day_md(bad_anchor)})
        case("3'. (b) の断片が照合先に無ければ deny", denied(out), json.dumps(out, ensure_ascii=False))

        # 4. 過去 Day（Day 2）の修正。Day 3 を書いた後で Day 2 のコードを直す
        tree = root / "build/reader-tree"
        fixed = block("# filepath: app/routes/main.py\n" + ROUTE_V2)
        git(tree, "checkout", "-q", "-b", "fix", "day-02-end")
        (tree / "app/routes/main.py").write_text(ROUTE_V2, encoding="utf-8")
        git(tree, "commit", "-q", "-am", "day 02 fix")
        out = run_hook(root, "Write", {"file_path": str(md), "content": day_md(fixed)})
        case("4a. 過去 Day の修正: tag を打ち直す前は deny", denied(out), json.dumps(out, ensure_ascii=False))
        git(tree, "rebase", "-q", "--onto", "fix", "day-02-end", "main")
        git(tree, "tag", "-f", "day-02-end", "fix")
        git(tree, "tag", "-f", "day-03-end", "main")
        out = run_hook(root, "Write", {"file_path": str(md), "content": day_md(fixed)})
        case("4b. 過去 Day の修正: tag を打ち直した後は通る", not denied(out), json.dumps(out, ensure_ascii=False))
        md3 = root / "material/30days-curriculum/day03_more.md"
        out = run_hook(root, "Write", {"file_path": str(md3), "content": day_md(fixed, block("# filepath: app/routes/extra.py\nx = 1"))})
        case("4c. 後続の Day は rebase 後の tag と照合して通る", not denied(out), json.dumps(out, ensure_ascii=False))

        # Edit は触れたブロックだけを見る（触れていない古いブロックが残っていても止めない）
        md.write_text(day_md(typo, block("# filepath: app/routes/extra.py\nx = 2")), encoding="utf-8")
        out = run_hook(root, "Edit", {"file_path": str(md), "old_string": "x = 2", "new_string": "x = 1"})
        case("Edit: 触れていないブロックは見ない（Day 2 の照合先に extra.py は無いので deny）", denied(out) and "extra.py" in json.dumps(out, ensure_ascii=False) and "main.py" not in out["hookSpecificOutput"]["permissionDecisionReason"], json.dumps(out, ensure_ascii=False))  # type: ignore[index]
        md3.write_text(day_md(block("# filepath: app/routes/extra.py\nx = 2")), encoding="utf-8")
        out = run_hook(root, "Edit", {"file_path": str(md3), "old_string": "x = 2", "new_string": "x = 1"})
        case("Edit: 直した後のブロックが照合先と一致すれば通る", not denied(out), json.dumps(out, ensure_ascii=False))

        out = run_hook(root, "Write", {"file_path": str(md), "content": day_md(block("# filepath: app/routes/main.py\nx = 1\n# ...", "python"))})
        case("fence-spec に合わないブロック（印の無いブロックの省略記号）は deny", denied(out), json.dumps(out, ensure_ascii=False))
        out = run_hook(root, "Write", {"file_path": str(md), "content": day_md(block("# filepath: 読み比べ用サンプル\nx = 1", "text"))})
        case("書き込み先でないブロックだけなら何も出さない", out is None, json.dumps(out, ensure_ascii=False))
        out = run_hook(root, "Write", {"file_path": str(root / "material/_meta/notes.md"), "content": day_md(typo)})
        case("Day ファイル以外は見ない", out is None, json.dumps(out, ensure_ascii=False))

        root2 = make_root(Path(d) / "noreader", with_tree=False)
        out = run_hook(root2, "Write", {"file_path": str(root2 / "material/30days-curriculum/day02_top.md"), "content": day_md(whole)})
        case("reader-tree が無ければ deny", denied(out) and "reader-tree" in json.dumps(out, ensure_ascii=False), json.dumps(out, ensure_ascii=False))

    failed = [r for r in results if not r[1]]
    for name, ok, detail in results:
        print(f"  {'✅' if ok else '❌'} {name}")
        if not ok:
            print("     " + detail.strip().replace("\n", "\n     ")[:1500])
    if failed:
        print(f"❌ material_filepath_frame 自己テスト {len(failed)}/{len(results)} 失敗")
        return 1
    print(f"✅ material_filepath_frame 自己テスト {len(results)}/{len(results)} 合格")
    return 0


if __name__ == "__main__":
    os.environ.setdefault("GIT_CONFIG_NOSYSTEM", "1")
    sys.exit(main())
