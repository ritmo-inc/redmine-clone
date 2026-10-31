#!/usr/bin/env python3
"""loop-runner（scripts/loop-runner/loop_runner.py）の退行テスト。Flask の要らない部分だけを見る。

- DOM の確認（css と text と count）が、在るものを通し、無いもの・数の違うものを落とすこと
- Day のフェンスの出どころ（教材があれば教材、無ければ日割り、教材を指定して無ければエラー、2本あればエラー）
- snapshot_day が tag を打ち、同じ tag の打ち直しや、HEAD が別の Day にあるときの snapshot を止めること
- step・fix-step・retag: 過去の Step を1本のまま直し、後続を rebase し、tag と bare の写し（早送りでない push）と progress を合わせること
- replay: 教材の Step を Step の commit の親に当てて比べ、直す前の古い教材・教材が書いていない変更を落とすこと
- replay（付録）: 付録のブロックを注記の Day の day-NN-end と比べ、過去の Day を直す前の版を写した付録を落とすこと
- reader-tree には apply しないこと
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

V1 = 'from flask import Blueprint\n\nmain_bp = Blueprint("main", __name__)\n\n\n@main_bp.route("/")\ndef index():\n    return "top"\n'
V2 = V1.replace('Blueprint("main"', 'Blueprint("top"')


def raises(name: str, fn: object, want: str = "") -> None:
    try:
        fn()  # type: ignore[operator]
    except lr.LoopError as e:
        case(name, want in str(e), str(e))
        return
    case(name, False, "LoopError になりませんでした")


def reader_cases(d: Path) -> None:
    """reader-tree の手順（step → snapshot → fix-step → retag → replay）を、一時の reader-tree と bare の写しで回す。"""
    tree, bare, prog, mat = d / "rt", d / "rt.git", d / "progress.json", d / "mat"
    lr.READER, lr.BACKUP, lr.PROGRESS = tree, bare, prog
    prog.write_text("{}\n", encoding="utf-8")
    mat.mkdir()
    (tree / "app/routes").mkdir(parents=True)
    lr.git(tree, "init", "-q", "-b", "main")
    lr.git(tree, "commit", "-q", "--allow-empty", "-m", "day 00: scaffold")
    lr.git(tree, "tag", "day-00-end")
    lr.git(d, "init", "-q", "--bare", "-b", "main", str(bare))
    lr.git(tree, "remote", "add", "backup", str(bare))
    lr.push_backup(tree)
    (tree / "app/routes/main.py").write_text(V1, encoding="utf-8")
    lr.step_commit(1, "1", "トップ", tree)
    (tree / "app/routes/extra.py").write_text("x = 1\n", encoding="utf-8")
    lr.step_commit(1, "2", "おまけ", tree)
    lr.snapshot_day(1, tree)
    (tree / "app/routes/main.py").write_text(V1 + '\n\n@main_bp.route("/about")\ndef about():\n    return "about"\n', encoding="utf-8")
    lr.step_commit(2, "1", "about", tree)
    lr.snapshot_day(2, tree)
    raises("snapshot 済みの Day に Step を足さない", lambda: lr.step_commit(1, "3", "x", tree), "fix-step")
    raises("reader-tree には apply しない", lambda: lr.apply_day(lr.fs.Plan.load(lr.REPO), 5, tree, sys.executable), "replay")

    md1_old = "# Day 01\n\n## Step 1: トップ\n\n```python\n# filepath: app/routes/main.py\n" + V1 + "```\n\n## Step 2: おまけ\n\n```python\n# filepath: app/routes/extra.py\nx = 1\n```\n"
    (mat / "day01_top.md").write_text(md1_old, encoding="utf-8")
    md2 = "# Day 02\n\n## Step 1: about\n\n```python\n# filepath: app/routes/main.py\n# ◆ index の後に追加\n@main_bp.route(\"/about\")\ndef about():\n    return \"about\"\n```\n"
    (mat / "day02_about.md").write_text(md2, encoding="utf-8")
    case("replay: 教材の Step が Step の commit と一致すれば問題0", lr.replay(1, tree, mat) == [] and lr.replay(2, tree, mat) == [], str(lr.replay(1, tree, mat) + lr.replay(2, tree, mat)))
    (mat / "day01_top.md").write_text(md1_old.split("## Step 2")[0], encoding="utf-8")
    got = lr.replay(1, tree, mat)
    case("replay: Step の commit が変えたのに教材が書いていないファイルを落とす", any("extra.py" in x for x in got), str(got))
    (mat / "day01_top.md").write_text(md1_old, encoding="utf-8")

    old_day1 = lr.git(tree, "rev-parse", "day-01-end^{commit}").stdout.strip()
    lr.fix_step(1, "1", tree, "begin")
    (tree / "app/routes/main.py").write_text(V2, encoding="utf-8")
    lr.fix_step(1, "1", tree, "finish")
    new_day1 = lr.git(tree, "rev-parse", "day-01-end^{commit}").stdout.strip()
    subjects = lr.git(tree, "log", "--format=%s", "main").stdout.splitlines()
    case("fix-step: Step の commit を1本のまま直し、後続を rebase して retag する", new_day1 != old_day1 and subjects.count("day 01 step 1: トップ") == 1 and lr.git(tree, "merge-base", "--is-ancestor", "day-01-end", "day-02-end", check=False).returncode == 0, "\n".join(subjects))
    backup_main = lr.git(bare, "rev-parse", "main").stdout.strip()
    backup_tag = lr.git(bare, "rev-parse", "day-01-end^{commit}").stdout.strip()
    case("fix-step: 早送りでない main と打ち直した tag を bare の写しへ送る", backup_main == lr.git(tree, "rev-parse", "main").stdout.strip() and backup_tag == new_day1, f"{backup_main} {backup_tag}")
    import json  # noqa: PLC0415

    days = json.loads(prog.read_text(encoding="utf-8"))["reader_tree"]["days"]
    case("fix-step: progress.json の Day 1・2 を新しい commit にする", days["01"]["reader_commit"] == new_day1 and days["02"]["reader_commit"] == lr.git(tree, "rev-parse", "day-02-end^{commit}").stdout.strip(), str(days))
    got = lr.replay(1, tree, mat)
    case("replay: 直す前の古い教材は、直した後の Step の commit と一致しないので落ちる", any("Step 1" in x for x in got), str(got))
    (mat / "day01_top.md").write_text(md1_old.replace('Blueprint("main"', 'Blueprint("top"'), encoding="utf-8")
    case("replay: 教材を直せば Day 1 も rebase 後の Day 2 も通る", lr.replay(1, tree, mat) == [] and lr.replay(2, tree, mat) == [], str(lr.replay(1, tree, mat) + lr.replay(2, tree, mat)))
    case("retag: 打ち直す tag が無ければ何もしない", lr.retag(tree) == [])
    (mat / "appendix_code.md").write_text("# 付録\n\n```python\n# filepath: app/routes/main.py（Day 1 の終わり）\n" + V1 + "```\n", encoding="utf-8")
    got = lr.replay_appendix(tree, mat)
    case("replay: 過去の Day を直す前の版を写した付録は落ちる（day-01-end が動いた）", len(got) == 1 and "day-01-end" in got[0], str(got))
    (mat / "appendix_code.md").write_text("# 付録\n\n```python\n# filepath: app/routes/main.py（Day 1 の終わり）\n" + V2 + "```\n", encoding="utf-8")
    case("replay: 付録を直した後の版にすれば通る", lr.replay_appendix(tree, mat) == [], str(lr.replay_appendix(tree, mat)))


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
            case("同じ tag は打ち直さない", False, "LoopError になりませんでした")
        except lr.LoopError:
            case("同じ tag は打ち直さない", True)
        lr.git(tree, "tag", "-d", "day-04-end")
        try:
            lr.snapshot_day(4, tree, backup=False)
            case("後の Day の tag があれば snapshot しない（HEAD が Day 4 の終わりでない）", False, "LoopError になりませんでした")
        except lr.LoopError as e:
            case("後の Day の tag があれば snapshot しない（HEAD が Day 4 の終わりでない）", "後の Day" in str(e), str(e))

        reader_cases(Path(d))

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
