#!/usr/bin/env python3
"""フックの filepath 一致検査（.claude/hooks/material_filepath_frame.py）の退行テスト。プラン §3-2 の4種と、
fence-spec §6（Step のブロックを Step の commit の親に当てて比べる）で落とすべき形。

1. 正しいブロック（reader-tree の実ファイルの写し）は通る
2. 手で1字変えたブロックは deny される
3. アンカー印と省略記号の付いた (b) ブロックは通る。単位の取り違え・行の欠け・二重の追加・無い単位・省略記号だけの節は deny
4. 過去 Day の修正: Step の commit を書き換えて後続を rebase しても、retag の前は deny、後は通る。直す前の古い教材は retag の後も deny

付録（appendix_*.md）は、注記の Day の day-NN-end のファイル全体と一致するブロックだけを通し、注記なし・印・tag の無い Day・
後の Day で育った版の取り違え・過去の Day を直す前の版を deny すること（fence-spec §6 の付録）。
ほかに、Edit では触れたブロックの Step だけを見ること、reader-tree が無ければ deny、fence-spec に合わないブロック・
filepath 行の読めないブロック・下のフォルダの Day ファイルは deny、スキルを読んだセッションでもシェル経由の書き込みは
material-writing-gate.sh が deny すること（検査コマンドは通す）も見る。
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
ROUTE_V2 = ROUTE_V1.replace('Blueprint("main"', 'Blueprint("top"')
ROUTE_D3 = ROUTE_V1.replace('return "top"', 'return "top!"') + """

@main_bp.route("/about")
def about():
    return "about"
"""
GATE = HERE.parents[1] / ".claude/hooks/material-writing-gate.sh"


def case(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))


def git(tree: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(tree), *GIT_ID, *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {args}: {r.stderr}")
    return r.stdout.strip()


def commit(tree: Path, subject: str, files: dict[str, str] | None = None) -> None:
    for rel, text in (files or {}).items():
        (tree / rel).parent.mkdir(parents=True, exist_ok=True)
        (tree / rel).write_text(text, encoding="utf-8")
    git(tree, "add", "-A")
    git(tree, "commit", "-q", "--allow-empty", "-m", subject)


def make_root(d: Path, with_tree: bool = True) -> Path:
    root = d / "root"
    (root / "material/30days-curriculum").mkdir(parents=True)
    (root / "scripts").mkdir()
    (root / "scripts/curriculum-qa").symlink_to(HERE)
    if with_tree:
        tree = root / "build/reader-tree"
        tree.mkdir(parents=True)
        git(tree.parent, "init", "-q", "-b", "main", "reader-tree")
        for n, steps in ((0, []), (1, []), (2, [{"app/routes/main.py": ROUTE_V1}]), (3, [{"app/routes/main.py": ROUTE_D3}, {"app/routes/extra.py": "x = 1\n"}])):
            for k, files in enumerate(steps, start=1):
                commit(tree, f"day {n:02d} step {k}: s{k}", files)
            commit(tree, f"day {n:02d}: scaffold" if n == 0 else f"day {n:02d} end")
            git(tree, "tag", f"day-{n:02d}-end")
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


def day_md(*steps: str, day: int = 2) -> str:
    return f"# Day {day:02d}\n\n" + "".join(f"## Step {k}: 手順\n\n説明。\n\n{body}\n" for k, body in enumerate(steps, start=1))


def gate(root: Path, command: str) -> dict | None:
    marker = root / f"redmine-clone-material-writing-loaded-{os.getuid()}"
    marker.mkdir(exist_ok=True)
    (marker / "t").write_text("", encoding="utf-8")
    payload = {"tool_name": "Bash", "tool_input": {"command": command}, "session_id": "t"}
    env = {**os.environ, "CLAUDE_PROJECT_DIR": str(root), "TMPDIR": str(root)}
    r = subprocess.run(["bash", str(GATE)], input=json.dumps(payload), capture_output=True, text=True, env=env, timeout=60)
    return json.loads(r.stdout) if r.stdout.strip() else None


def main() -> int:
    with tempfile.TemporaryDirectory() as d:
        root = make_root(Path(d))
        tree = root / "build/reader-tree"
        md = root / "material/30days-curriculum/day02_top.md"
        md3 = root / "material/30days-curriculum/day03_more.md"
        whole = block("# filepath: app/routes/main.py\n" + ROUTE_V1)

        def write(path: Path, text: str) -> dict | None:
            return run_hook(root, "Write", {"file_path": str(path), "content": text})

        def show(out: dict | None) -> str:
            return json.dumps(out, ensure_ascii=False)

        out = write(md, day_md(whole))
        case("1. 正しいブロック（Step の commit の写し）は通る", not denied(out) and out is not None, show(out))
        out = write(md, day_md(block("# filepath: app/routes/main.py\n" + ROUTE_V1.replace("index", "indx"))))
        case("2. 手で1字変えたブロックは deny", denied(out), show(out))

        extra = block("# filepath: app/routes/extra.py\nx = 1")
        anchor = block('# filepath: app/routes/main.py\n# ◆ index を置き換え\n# ...\ndef index():\n    return "top!"\n# ◆ index の後に追加\n@main_bp.route("/about")\ndef about():\n    return "about"')
        out = write(md3, day_md(anchor, extra, day=3))
        case("3. アンカー印と省略記号の付いた (b) ブロックは Step の commit の親に当てて一致すれば通る", not denied(out), show(out))
        for name, body in (
            ("単位の取り違え（about を index の印で書く）", '# ◆ main_bp を置き換え\n@main_bp.route("/about")\ndef about():\n    return "about"'),
            ("置き換えで行が欠ける（return を写さない）", '# ◆ index を置き換え\n@main_bp.route("/")\ndef index():\n# ◆ index の後に追加\n@main_bp.route("/about")\ndef about():\n    return "about"'),
            ("無い単位の印", '# ◆ nosuch の後に追加\n@main_bp.route("/about")\ndef about():\n    return "about"'),
            ("既にある行を「後に追加」して二重にする", '# ◆ index の後に追加\n@main_bp.route("/")\ndef index():\n    return "top"'),
            ("省略記号だけの節", "# ◆ index を置き換え\n# ..."),
            ("Jinja の書式の印を Python に書く", "{# ◆ index を置き換え #}\ndef index():\n    return 1"),
        ):
            out = write(md3, day_md(block("# filepath: app/routes/main.py\n" + body), extra, day=3))
            case(f"3'. deny: {name}", denied(out), show(out))

        # 4. 過去 Day（Day 2 の Step 1）を直す。Step の commit を書き換え、後続を rebase する
        fixed = block("# filepath: app/routes/main.py\n" + ROUTE_V2)
        step = git(tree, "rev-parse", "day-02-end~1")
        git(tree, "checkout", "-q", "--detach", step)
        (tree / "app/routes/main.py").write_text(ROUTE_V2, encoding="utf-8")
        git(tree, "commit", "-q", "--amend", "--no-edit", "-a")
        git(tree, "rebase", "-q", "--onto", "HEAD", step, "main")
        out = write(md, day_md(fixed))
        case("4a. 過去 Day の修正: tag を打ち直す前は deny", denied(out), show(out))
        sys.path.insert(0, str(HERE.parent / "loop-runner"))
        import loop_runner  # noqa: PLC0415

        loop_runner.retag(tree, backup=False)
        out = write(md, day_md(fixed))
        case("4b. 過去 Day の修正: tag を打ち直した後は通る", not denied(out), show(out))
        out = write(md, day_md(whole))
        case("4d. 過去 Day の修正: 直す前の古い教材は retag の後も deny", denied(out), show(out))
        out = write(md3, day_md(anchor, extra, day=3))
        case("4c. 後続の Day は rebase 後の Step の commit と照合して通る", not denied(out), show(out))

        # Edit は触れたブロックの Step だけを見る
        typo = block("# filepath: app/routes/main.py\n" + ROUTE_V1.replace("index", "indx"))
        md3.write_text(day_md(typo, block("# filepath: app/routes/extra.py\nx = 2"), day=3), encoding="utf-8")
        out = run_hook(root, "Edit", {"file_path": str(md3), "old_string": "x = 2", "new_string": "x = 1"})
        case("Edit: 触れていない Step は見ない（Step 2 だけを見て通る）", not denied(out), show(out))
        out = run_hook(root, "Edit", {"file_path": str(md3), "old_string": "x = 2", "new_string": "x = 3"})
        case("Edit: 触れた Step のブロックが commit と違えば deny", denied(out) and "extra.py" in show(out) and "main.py" not in out["hookSpecificOutput"]["permissionDecisionReason"], show(out))  # type: ignore[index]

        for name, text in (
            ("fence-spec に合わないブロック（印の無いブロックの省略記号）", day_md(block("# filepath: app/routes/main.py\nx = 1\n# ..."))),
            ("filepath 行が ./ で始まる", day_md(block("# filepath: ./app/routes/main.py\nx = 1"))),
            ("filepath の全角コロン", day_md(block("# filepath：app/routes/main.py\nx = 1"))),
            ("filepath 行の無い python のブロック", day_md(block("x = 1"))),
            ("Step の見出しより前のブロック", "# Day 02\n\n" + whole),
            ("Step の commit が無い Step", day_md(whole, block("# filepath: app/routes/extra.py\nx = 1"))),
        ):
            out = write(md, text)
            case(f"deny: {name}", denied(out), show(out))
        out = write(md, day_md(block("# filepath: 読み比べ用サンプル\nx = 1", "text")))
        case("書き込み先でないブロックだけなら何も出さない", out is None, show(out))
        out = write(root / "material/_meta/notes.md", day_md(typo))
        case("Day ファイル以外は見ない", out is None, show(out))
        out = write(root / "material/30days-curriculum/sub/day02_top.md", day_md(whole))
        case("下のフォルダの Day ファイルは deny", denied(out), show(out))

        # 付録（fence-spec §6 の付録）: 注記の Day の終わり（day-NN-end）のファイル全体と比べる
        # 上の 4. で Day 2 の Step を直したので、今の tag の中身を正とする（直す前の ROUTE_V1 は古い版）
        appx = root / "material/30days-curriculum/appendix_完成コード.md"
        d2 = git(tree, "show", "day-02-end:app/routes/main.py") + "\n"
        d3 = git(tree, "show", "day-03-end:app/routes/main.py") + "\n"
        out = write(appx, "# 付録\n\n" + block("# filepath: app/routes/main.py（Day 2 の終わり）\n" + d2))
        case("付録: 注記の Day の終わりと同じファイル全体は通る", not denied(out) and out is not None, show(out))
        out = write(appx, "# 付録\n\n" + block("# filepath: app/routes/main.py（Day 3 の終わり）\n" + d3))
        case("付録: 後の Day の版も、その Day を名指せば通る", not denied(out) and out is not None, show(out))
        for name, body in (
            ("Day 2 の版に Day 3 の注記を付ける（後の Day で育ったファイル）", "# filepath: app/routes/main.py（Day 3 の終わり）\n" + d2),
            ("過去の Day を直す前の版を写した付録", "# filepath: app/routes/main.py（Day 2 の終わり）\n" + ROUTE_V1),
            ("どの Day の版かの注記が無い", "# filepath: app/routes/main.py\n" + d2),
            ("印（アンカー）のブロック", "# filepath: app/routes/main.py（Day 3 の終わり）\n# ◆ index を置き換え\n# ...\ndef index():\n    return \"top!\""),
            ("tag の無い Day を名指す", "# filepath: app/routes/main.py（Day 9 の終わり）\n" + d2),
            ("その Day に無いファイル", "# filepath: app/routes/extra.py（Day 2 の終わり）\nx = 1"),
        ):
            out = write(appx, "# 付録\n\n" + block(body))
            case(f"付録 deny: {name}", denied(out), show(out))
        appx.write_text("# 付録\n\n" + block("# filepath: app/routes/main.py（Day 2 の終わり）\n" + d2), encoding="utf-8")
        out = run_hook(root, "Edit", {"file_path": str(appx), "old_string": "def index():", "new_string": "def indx():"})
        case("付録: Edit で1字変えても deny", denied(out), show(out))
        out = write(root / "material/30days-curriculum/sub/appendix_x.md", "# 付録\n\n" + block("# filepath: app/routes/main.py（Day 2 の終わり）\n" + d2))
        case("付録: 下のフォルダの付録は deny", denied(out), show(out))
        out = write(appx, "# 付録\n\n説明だけ。\n")
        case("付録: ブロックの無い付録は何も出さない", out is None, show(out))

        root2 = make_root(Path(d) / "noreader", with_tree=False)
        out = run_hook(root2, "Write", {"file_path": str(root2 / "material/30days-curriculum/day02_top.md"), "content": day_md(whole)})
        case("reader-tree が無ければ deny", denied(out) and "reader-tree" in show(out), show(out))

        # スキルを読んだセッションでも、シェル経由の書き込みは filepath 検査を通らないので gate が止める
        for name, cmd, want in (
            ("python3 -c で Day ファイルへ書く", "python3 -c \"open('material/30days-curriculum/day06_x.md','w').write('x')\"", True),
            ("cp で Day ファイルへ写す", "cp /tmp/evil.md material/30days-curriculum/day06_x.md", True),
            ("検査コマンドは通す", "bash scripts/curriculum-qa/check_quality.sh material/30days-curriculum/", False),
            ("読むだけのコマンドは通す", "grep -n Step material/30days-curriculum/day02_top.md", False),
            ("検査コマンドでもリダイレクトがあれば止める", "python3 scripts/curriculum-qa/check_tone.py material/30days-curriculum/day02_top.md > material/30days-curriculum/day02_top.md", True),
        ):
            out = gate(root, cmd)
            case(f"gate（Bash）: {name}", denied(out) == want, show(out))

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
