#!/usr/bin/env python3
"""scripts/build-scaffold.sh・scaffold_manifest.py・check_scaffold_zip_sync.py の退行テスト。

小さなリポジトリ（git 管理の一時ディレクトリ）に manifest・日割り・app-triage・Makefile を置き、
1か所ずつ壊して、壊した所で exit 1 になることを見る。壊していない版が通ることも見る。
「区分の無いファイルを黙って配る」「消えたファイルの行が残る」「Makefile の -x だけが古くなる」の
どれも、壊れたまま緑になる形を作らないためである。
Makefile の zip-export が崩れて完成品が ZIP に入る形（cd し直す・zip の対象を足す・scaffold に写す行を足す）と、
作者の個人情報・作者の道具の名前が配布のファイルに残る形、commit 前の変更が scaffold に入る形も同じように見る。
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any, Callable

sys.path.insert(0, str(Path(__file__).parent))

HERE = Path(__file__).resolve().parent
BUILD = HERE.parent / "build-scaffold.sh"
MANIFEST_PY = HERE / "scaffold_manifest.py"
SYNC = HERE / "check_scaffold_zip_sync.py"

BASE = "<html>\n<body>\n<nav>login</nav>\n{% block content %}{% endblock %}\n</body>\n</html>\n"
RENDER = "services:\n  - type: web\n    branch: develop\n"

FILES = {
    "app/__init__.py": "def create_app():\n    return None\n",
    "app/seed.py": "DATA = []\n",
    "app/templates/base.html": BASE,
    "config.py": "class Config:\n    X = 1\n",
    "render.yaml": RENDER,
    ".gitignore": ".venv\n# 作者の道具\n.claude/x\n",
    "AGENTS.md": "# x\n",
    "tests/test_x.py": "def test_x():\n    assert True\n",
}

MANIFEST: dict[str, Any] = {
    "meta": {"scaffold_dir_default": "build/scaffold", "zip": "dist/x.zip", "forbidden_in_day0": [".claude", "author@example.com"]},
    "untracked": [{"glob": ".venv/**"}],
    "entries": [
        {"glob": "app/**", "category": "写経"},
        {"path": "app/seed.py", "category": "配布"},
        {"path": "app/templates/base.html", "category": "写経", "day0": "stub"},
        {"path": "config.py", "category": "写経"},
        {"path": "render.yaml", "category": "写経"},
        {"path": ".gitignore", "category": "配布", "learner_edits": [{"from": "# 作者の道具\n.claude/x", "to": None}]},
        {"path": "AGENTS.md", "category": "除外"},
        {"path": "Makefile", "category": "除外"},
        {"glob": "material/**", "category": "除外"},
        {"glob": "tests/**", "category": "除外"},
    ],
}

BUDGET: dict[str, Any] = {
    "meta": {},
    "days": [
        {"day": 4, "files": [{"path": "app/__init__.py", "mode": "whole"}]},
        {"day": 5, "files": [{"path": "config.py", "mode": "whole"}]},
        {"day": 10, "files": [{"path": "app/templates/base.html", "mode": "anchor", "range": [[3, 3]]}]},
        {"day": 24, "files": [{"path": "render.yaml", "mode": "whole", "learner_lines": {"3": "    branch: main"}}]},
    ],
    "distributed": [
        {"path": "app/templates/base.html", "kind": "配布（骨組み）", "typed_lines": 1},
        {"path": "app/seed.py", "kind": "配布"},
        {"path": "tests/", "kind": "除外（読者に配らない）"},
    ],
}

ROWS = {"config.py": "写経", "render.yaml": "写経", ".gitignore": "配布", "AGENTS.md": "除外", "Makefile": "除外"}

MAKEFILE_X = ['"AGENTS.md"', '"Makefile"', '"material/*"', '"tests/*"', '".venv/*"']


def triage(rows: dict[str, str]) -> str:
    body = "\n".join(f"| `{k}` | 残す | x | — | — | {v} |" for k, v in rows.items())
    return (
        "# t\n\n<!-- root-triage:begin -->\n| 対象 | 処置 | 理由 | 教材の Day | 量予算への影響 | 配布の区分 |\n"
        f"|---|---|---|---|---|---|\n{body}\n<!-- root-triage:end -->\n"
    )


def makefile(xs: list[str], zip_prefix: str = "cd $(SCAFFOLD_DIR) && TZ=UTC ") -> str:
    lines = " \\\n".join(f"\t\t-x {x}" for x in xs)
    return (
        ".PHONY: zip-export\n\nSCAFFOLD_DIR := build/scaffold\n\nzip-export:\n"
        "\tbash scripts/build-scaffold.sh $(SCAFFOLD_DIR)\n\tmkdir -p dist\n\trm -f dist/x.zip\n"
        f"\t{zip_prefix}zip -r -X -q ../../dist/x.zip . \\\n{lines}\n"
        "\tpython3 scripts/curriculum-qa/scaffold_manifest.py verify-zip dist/x.zip\n\t@echo done\n"
    )


def make_repo(
    root: Path,
    manifest: dict[str, Any] | None = None,
    budget: dict[str, Any] | None = None,
    rows: dict[str, str] | None = None,
    mk: str | None = None,
    extra: dict[str, str] | None = None,
) -> Path:
    repo = root / "repo"
    files = {
        **FILES,
        "material/_meta/scaffold-manifest.json": json.dumps(manifest or MANIFEST, ensure_ascii=False),
        "material/_meta/day-budget.json": json.dumps(budget or BUDGET, ensure_ascii=False),
        "material/_meta/app-triage.md": triage(rows or ROWS),
        "Makefile": mk if mk is not None else makefile(MAKEFILE_X),
        **(extra or {}),
    }
    for name, text in files.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text, encoding="utf-8")
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    git = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false"]
    subprocess.run([*git, "commit", "-q", "--no-gpg-sign", "-m", "init"], check=True)
    return repo


def zip_tree(src: Path, dest: Path, extra: dict[str, bytes] | None = None, change: dict[str, bytes] | None = None) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dest, "w") as z:
        for f in sorted(src.rglob("*")):
            if f.is_file():
                name = str(f.relative_to(src))
                z.writestr(name, (change or {}).get(name, f.read_bytes()))
        for name, data in (extra or {}).items():
            z.writestr(name, data)
    return dest


def run(cmd: list[str]) -> tuple[int, str]:
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def tree_digest(out: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(out.rglob("*")):
        st = p.stat()
        h.update(f"{p.relative_to(out)}|{int(st.st_mtime)}|{oct(st.st_mode)}".encode())
        if p.is_file():
            h.update(p.read_bytes())
    return h.hexdigest()


def build(repo: Path, out: Path) -> tuple[int, str]:
    return run(["bash", str(BUILD), str(out), "--repo", str(repo)])


def sync(repo: Path) -> tuple[int, str]:
    return run([sys.executable, str(SYNC), "--repo", str(repo)])


def mutated(change: Callable[[dict[str, Any]], None], base: dict[str, Any]) -> dict[str, Any]:
    m = copy.deepcopy(base)
    change(m)
    return m


def main() -> int:
    results: list[tuple[str, bool, str]] = []

    def case(name: str, ok: bool, detail: str = "") -> None:
        results.append((name, ok, detail))

    with tempfile.TemporaryDirectory() as d:
        root = Path(d) / "clean"
        repo = make_repo(root)
        out = root / "out"
        rc, log = build(repo, out)
        got = sorted(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file()) if out.exists() else []
        case("壊していない版は exit 0", rc == 0, log)
        gi = (out / ".gitignore").read_text(encoding="utf-8") if out.exists() else ""
        case("配布のファイルは learner_edits を当てた読者の版で入る（作者の道具の行が無い）", gi == ".venv\n", repr(gi))
        case(
            "Day0 には配布と stub だけが入る（写経・除外・.git は入らない）",
            got == [".gitignore", "app/seed.py", "app/templates/base.html"],
            str(got),
        )
        stub = (out / "app/templates/base.html").read_text(encoding="utf-8") if out.exists() else ""
        case("stub はどの Day も書かない行だけを残す（Day10 のナビの行が無い）", "login" not in stub and "block content" in stub, stub)
        first = tree_digest(out) if out.exists() else ""
        rc2, log2 = build(repo, out)
        case("作り直しても同じツリー（中身・時刻・権限）", rc2 == 0 and tree_digest(out) == first, log2)
        rc, log = sync(repo)
        case("Makefile の -x と manifest がそろっていれば同期検査は exit 0", rc == 0, log)
        rc, log = run([sys.executable, str(MANIFEST_PY), "learner-file", "render.yaml", "--repo", str(repo)])
        case("learner-file は learner_lines を当てた版（branch: main）を出す", rc == 0 and "branch: main" in log and "develop" not in log, log)
        good = zip_tree(out, root / "z" / "good.zip")
        rc, log = run([sys.executable, str(MANIFEST_PY), "verify-zip", str(good), "--repo", str(repo)])
        case("Day0 のツリーと同じ ZIP は verify-zip が exit 0", rc == 0, log)
        for i, (name, kw) in enumerate(
            [
                ("完成品（写経のファイル）が入った ZIP は verify-zip が exit 1 で ZIP を消す", {"extra": {"app/__init__.py": b"x"}}),
                ("配布のファイルの中身が違う ZIP は verify-zip が exit 1 で ZIP を消す", {"change": {".gitignore": b".venv\n.claude/x\n"}}),
            ]
        ):
            z = zip_tree(out, root / "z" / f"bad{i}.zip", **kw)
            rc, log = run([sys.executable, str(MANIFEST_PY), "verify-zip", str(z), "--repo", str(repo)])
            case(name, rc == 1 and not z.exists(), log)
        (repo / "app/seed.py").write_text("DATA = ['SECRET']\n", encoding="utf-8")
        rc, log = build(repo, root / "dirty-out")
        case("commit していない tracked ファイルの変更があれば exit 1（書きかけを ZIP に入れない）", rc == 1 and "commit" in log and not (root / "dirty-out").exists(), log)
        subprocess.run(["git", "-C", str(repo), "checkout", "--", "app/seed.py"], check=True)
        nogit = root / "nogit"
        (nogit / "material/_meta").mkdir(parents=True)
        for rel in ("material/_meta/scaffold-manifest.json", "material/_meta/day-budget.json"):
            (nogit / rel).write_bytes((repo / rel).read_bytes())
        rc, log = build(nogit, root / "nogit-out")
        case("git のリポジトリでない所では読める理由で exit 1（Traceback を出さない）", rc == 1 and "git" in log and "Traceback" not in log, log)
        foreign = root / "foreign"
        foreign.mkdir()
        (foreign / "keep.txt").write_text("x", encoding="utf-8")
        rc, log = build(repo, foreign)
        case("scaffold 以外のファイルがある出力先は消さない（exit 2）", rc == 2 and (foreign / "keep.txt").exists(), log)

        bad_repos: list[tuple[str, Path, str]] = []

        def bad(name: str, want: str, **kw: Any) -> None:
            r = Path(d) / f"bad{len(bad_repos)}"
            bad_repos.append((name, make_repo(r, **kw), want))

        bad("区分の無い tracked ファイルがあれば exit 1", "newfile.txt", extra={"newfile.txt": "x\n"})
        bad(
            "どの tracked ファイルにも当たらないエントリがあれば exit 1",
            "gone.py",
            manifest=mutated(lambda m: m["entries"].append({"path": "gone.py", "category": "除外"}), MANIFEST),
        )
        bad(
            "1つのファイルに glob が2つ当たれば exit 1",
            "glob のエントリが 2 個",
            manifest=mutated(lambda m: m["entries"].append({"glob": "material/_meta/**", "category": "除外"}), MANIFEST),
        )
        bad(
            "Day が書くファイルを配布にしたら exit 1",
            "config.py: Day5 が書くのに区分が 配布",
            manifest=mutated(lambda m: m["entries"][3].update(category="配布"), MANIFEST),
            rows={**ROWS, "config.py": "配布"},
        )
        bad(
            "配布の骨組みなのに day0 の stub が無ければ exit 1",
            "Day0 の形",
            manifest=mutated(lambda m: m["entries"][2].pop("day0"), MANIFEST),
        )
        bad(
            "最初の Day が既にあるファイルに足すのに Day0 に無ければ exit 1",
            "config.py: 最初の Day5 は既にあるファイルに足す",
            budget=mutated(lambda b: b["days"][1]["files"][0].update(mode="anchor"), BUDGET),
        )
        bad(
            "app-triage のルート直下の区分と違えば exit 1",
            "AGENTS.md: app-triage.md の配布の区分は 配布",
            rows={**ROWS, "AGENTS.md": "配布"},
        )
        bad("配布のファイルに禁止の語（作者の個人情報）が残れば exit 1", "author@example.com", extra={"app/seed.py": "# author@example.com\nDATA = []\n"})
        bad(
            "learner_edits の from がファイルに無ければ exit 1（本体だけを直したとき）",
            "learner_edits の from が 0 か所",
            extra={".gitignore": ".venv\n"},
        )
        for name, r, want in bad_repos:
            o = r.parent / "out"
            rc, log = build(r, o)
            case(name, rc == 1 and want in log and not o.exists(), log)

        drifts = [
            ("Makefile の -x が manifest の除外より少なければ同期検査が落ちる", makefile(MAKEFILE_X[:-1]), ".venv/*"),
            ("Makefile の -x に manifest に無い行があれば落ちる", makefile(MAKEFILE_X + ['"audit/*"']), "audit/*"),
            ("-x@.gitignore を使えば落ちる", makefile(MAKEFILE_X).replace('-x "AGENTS.md"', '-x@.gitignore -x "AGENTS.md"'), "-x@FILE"),
            ("リポジトリ直下で zip -r を実行すれば落ちる", makefile(MAKEFILE_X, zip_prefix=""), "scaffold の出力先"),
            ("配布のファイルを -x で落とせば落ちる", makefile(MAKEFILE_X + ['"app/*"']), "app/seed.py"),
            (
                "scaffold に入ってから cd し直して固めれば落ちる",
                makefile(MAKEFILE_X, zip_prefix="cd $(SCAFFOLD_DIR) && cd ../.. && TZ=UTC "),
                "形ではありません",
            ),
            (
                "zip の対象に「.」以外（完成品の app/ など）を足せば落ちる",
                makefile(MAKEFILE_X).replace("x.zip . ", "x.zip . ../../app ../../tests "),
                "-x パターン",
            ),
            (
                "scaffold に完成品を写す行を足せば落ちる",
                makefile(MAKEFILE_X).replace("\tmkdir -p dist\n", "\tcp -r app tests $(SCAFFOLD_DIR)/\n\tmkdir -p dist\n"),
                "決まった形でない行",
            ),
            (
                "verify-zip の行を外せば落ちる",
                makefile(MAKEFILE_X).replace("\tpython3 scripts/curriculum-qa/scaffold_manifest.py verify-zip dist/x.zip\n", ""),
                "verify-zip",
            ),
        ]
        for i, (name, mk, want) in enumerate(drifts):
            r = make_repo(Path(d) / f"drift{i}", mk=mk)
            rc, log = sync(r)
            case(name, rc == 1 and want in log, log)

    # 本物のリポジトリの読者の版。読者は Day24 に main を push して Render の Blueprint で初回デプロイする。
    # branch が develop なら何もデプロイされず、plan が無いか starter なら有料の plan か作れない plan になり、
    # healthCheckPath: /health があれば /health の無い Day24 のアプリでヘルスチェックが 404 になってデプロイが取り消される
    rc, real = run([sys.executable, str(MANIFEST_PY), "learner-file", "render.yaml", "--repo", str(HERE.parents[1])])
    lines = [x.strip() for x in real.splitlines()]
    case("本物の読者の render.yaml は branch: main（本体の develop ではない）", rc == 0 and "branch: main" in lines and "branch: develop" not in lines, real)
    case("本物の読者の render.yaml は web と DB の両方が plan: free（starter が残らない）", lines.count("plan: free") == 2 and "plan: starter" not in lines, real)
    case("本物の読者の render.yaml に healthCheckPath が無い（/health は Day28 まで無い）", not any(x.startswith("healthCheckPath") for x in lines), real)

    failed = [r for r in results if not r[1]]
    for name, ok, detail in results:
        print(f"  {'✅' if ok else '❌'} {name}")
        if not ok:
            print("     " + detail.strip().replace("\n", "\n     ")[:1200])
    if failed:
        print(f"❌ scaffold_manifest 自己テスト {len(failed)}/{len(results)} 失敗")
        return 1
    print(f"✅ scaffold_manifest 自己テスト {len(results)}/{len(results)} 合格")
    return 0


if __name__ == "__main__":
    os.environ.setdefault("GIT_CONFIG_NOSYSTEM", "1")
    sys.exit(main())
