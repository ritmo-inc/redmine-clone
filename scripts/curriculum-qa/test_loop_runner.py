#!/usr/bin/env python3
"""loop-runner（scripts/loop-runner/loop_runner.py）の退行テスト。Flask の要らない部分だけを見る。

- DOM の確認（css と text と count）が、在るものを通し、無いもの・数の違うものを落とすこと
- Day のフェンスの出どころ（教材があれば教材、無ければ日割り、教材を指定して無ければエラー、2本あればエラー）
- snapshot_day が tag を打ち、同じ tag を --retag なしで打ち直そうとすれば止まること
- 日割りだけで Day0 から Day8（migrate の前まで）を apply すると、各 Day のツリーと一致すること

verify_day の本体（pytest・flask db upgrade・flask run）は Flask の入った python が要るので、
`loop_runner.py --python <venv の python> validate` で回す（ログは HANDOFF に書く）。
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "loop-runner"))
import loop_runner as lr  # noqa: E402

results: list[tuple[str, bool, str]] = []


def case(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))


HTML = """<html><body><nav><ul class="navbar-nav"><li><a class="nav-link" href="/login">ログイン</a></li></ul></nav>
<div class="container"><h1 class="h3">プロジェクト一覧</h1><table><tr><td><a href="/p/1">Alpha</a></td></tr></table>
<form><input name="csrf_token" value="x"><input type="email" name="email"></form><br></div></body></html>"""


def main() -> int:
    ok = lr.dom_check(HTML, [{"css": "h1", "text": "プロジェクト一覧"}, {"css": "nav a.nav-link", "text": "ログイン"}, {"css": "table a", "text": "Alpha"}, {"css": "form input[name=csrf_token]", "count": 1}, {"css": "input[name=email]"}])
    case("DOM: 在るものは通る（子孫・class・属性・数）", ok == [], str(ok))
    ng = lr.dom_check(HTML, [{"css": "h1", "text": "タスク一覧"}, {"css": "nav a.nav-link", "text": "ログアウト"}, {"css": "input", "count": 1}, {"css": "table a", "text": "Alpha", "count": 0}])
    case("DOM: 無い文字・無い要素・違う数は落ちる", len(ng) == 4, str(ng))
    try:
        lr.dom_check(HTML, [{"css": "div > h1"}])
        case("DOM: 読めない css はエラー", False, "LoopError になりませんでした")
    except lr.LoopError:
        case("DOM: 読めない css はエラー", True)

    plan = lr.fs.Plan.load(lr.REPO)
    with tempfile.TemporaryDirectory() as d:
        mat = Path(d) / "material"
        mat.mkdir()
        (mat / "day05_config.md").write_text("```python\n# filepath: config.py\nX = 1\n```\n", encoding="utf-8")
        fences, label = lr.day_fences(plan, 5, "auto", mat)
        case("出どころ: 教材があれば教材を使う", label == "day05_config.md" and fences[0].path == "config.py", label)
        fences, label = lr.day_fences(plan, 5, "budget", mat)
        case("出どころ: budget を指定すれば日割りから作る", label == "日割り" and {f.path for f in fences} == {"config.py", "app/__init__.py"}, f"{label} {[f.path for f in fences]}")
        fences, label = lr.day_fences(plan, 6, "auto", mat)
        case("出どころ: 教材の無い Day は日割りから作る", label == "日割り" and len(fences) == 3, f"{label} {len(fences)}")
        for name, day, src, extra in (("教材を指定して無ければエラー", 6, "material", None), ("同じ Day の教材が2本あればエラー", 5, "auto", "day05_other.md")):
            if extra:
                (mat / extra).write_text("x", encoding="utf-8")
            try:
                lr.day_fences(plan, day, src, mat)
                case(f"出どころ: {name}", False, "LoopError になりませんでした")
            except lr.LoopError:
                case(f"出どころ: {name}", True)
        case("migrate の Day を日割りから読む", lr.has_migrate(plan, 9) and lr.has_migrate(plan, 23) and not lr.has_migrate(plan, 10))

        tree = Path(d) / "tree"
        lr.fs.build_day0(lr.REPO, tree)
        lr.git(tree, "init", "-q", "-b", "main")
        lr.git(tree, "add", "-A")
        lr.git(tree, "commit", "-q", "-m", "day 00")
        lr.git(tree, "tag", "day-00-end")
        drift = []
        for n in range(1, 9):
            lr.apply_day(plan, n, tree, sys.executable, source="budget")
            drift += [f"Day {n}: {p}" for p in plan.owner if plan.text(p, n) != ((tree / p).read_text(encoding="utf-8") if (tree / p).is_file() else None)]
            lr.snapshot_day(n, tree, backup=False)
        case("日割りだけで Day1〜8 を apply すると各 Day のツリーと一致する", not drift, "\n".join(drift[:5]))
        tags = lr.git(tree, "tag", "--list", "day-*").stdout.split()
        case("snapshot_day が Day ごとに tag を打つ", tags == [f"day-{n:02d}-end" for n in range(0, 9)], str(tags))
        try:
            lr.snapshot_day(8, tree, backup=False)
            case("同じ tag を --retag なしで打ち直そうとすれば止まる", False, "LoopError になりませんでした")
        except lr.LoopError:
            case("同じ tag を --retag なしで打ち直そうとすれば止まる", True)
        head = lr.snapshot_day(8, tree, retag=True, backup=False)
        moved = lr.git(tree, "rev-parse", "day-08-end^{commit}").stdout.strip()
        case("--retag なら tag を今の commit へ打ち直す", head == moved, f"{head} {moved}")

    failed = [r for r in results if not r[1]]
    for name, passed, detail in results:
        print(f"  {'✅' if passed else '❌'} {name}")
        if not passed:
            print("     " + detail.strip().replace("\n", "\n     ")[:1200])
    if failed:
        print(f"❌ loop_runner 自己テスト {len(failed)}/{len(results)} 失敗")
        return 1
    print(f"✅ loop_runner 自己テスト {len(results)}/{len(results)} 合格")
    return 0


if __name__ == "__main__":
    os.environ.setdefault("GIT_CONFIG_NOSYSTEM", "1")
    sys.exit(main())
