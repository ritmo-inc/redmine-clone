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
- 並行で書く部品: prebuild の Step とファイルの対応、lock の入れ子と排他、progress_update が同時に書いても消えないこと、
  commit-lock.sh が名指ししたパスだけを commit し、時間切れで rc=75 になり、中の loop_runner が lock を二重に取らないこと

verify_day の本体（pytest・flask db upgrade・flask run）は Flask の入った python が要るので、
`loop_runner.py --python <venv の python> validate` で回す（ログは HANDOFF に書く）。
"""

from __future__ import annotations

import os
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "loop-runner"))
# 本物の書き手（prebuild や並行の Day）の commit の lock と待ち合わないよう、自己テストだけの置き場にする
os.environ["LOOP_LOCK_DIR"] = tempfile.mkdtemp(prefix="loop-lock-")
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


def parallel_cases(plan: "lr.fs.Plan", d: Path) -> None:
    """並行で書くための部品: Step とファイルの対応・lock・progress の更新・commit-lock.sh。"""
    import json  # noqa: PLC0415
    import subprocess  # noqa: PLC0415

    sys.path.insert(0, str(HERE.parent / "loop-runner"))
    import progress_update as pu  # noqa: PLC0415

    got = lr.step_plan(plan, 6)
    case("prebuild: Day 6 の Step 1〜3 に日割りの files を順に当てる", [(k, p) for k, _, p in got] == [("1", "app/routes/main.py"), ("2", "app/templates/main/index.html"), ("3", "app/__init__.py")], str(got))
    got = lr.step_plan(plan, 9)
    case("prebuild: migrate の Step はファイル無しの commit、flask shell の Step は commit しない", [(k, p) for k, _, p in got] == [("1", "app/__init__.py"), ("2", "app/models/__init__.py"), ("3", None)], str(got))
    case("prebuild: 写経の無い Day 30 は Step の commit を作らない", lr.step_plan(plan, 30) == [])
    raises("prebuild: Step とファイルの数が合わない Day はエラー（Day 5 の .env の Step）", lambda: lr.step_plan(plan, 5), "files")
    # 読者のツリーの render.yaml は learner_lines を当てた版。本体の版（develop・starter・/health）で組むと、
    # 読者が Day24 に打つ版と reader-tree・照合・最後のツリーの一致の検査が食い違う
    r24 = plan.text("render.yaml", 24) or ""
    case(
        "Plan: Day 24 の render.yaml は読者の版（branch: main・plan: free が2つ・healthCheckPath なし）",
        "branch: main" in r24 and r24.count("plan: free") == 2 and "healthCheckPath" not in r24 and "starter" not in r24,
        r24,
    )
    case("Plan: 最後の Day の render.yaml は final_text（読者の版）と一致", plan.text("render.yaml", 29) == plan.final_text("render.yaml"))
    case("Plan: learner_lines の無いファイルの final_text は作業ツリーのまま", plan.final_text("app/routes/main.py") == (plan.repo / "app/routes/main.py").read_text(encoding="utf-8"))

    with lr.repo_lock("selftest"):
        with lr.repo_lock("selftest"):
            inner = True
        path = lr.LOCK_DIR / "selftest.lock"
        r = subprocess.run(["flock", "-n", str(path), "true"], capture_output=True)
    case("lock: 同じプロセスでは入れ子にでき、持っている間は別のプロセスが取れない", inner and r.returncode == 1, f"rc={r.returncode}")
    r = subprocess.run(["flock", "-n", str(path), "true"], capture_output=True)
    case("lock: 抜けたら別のプロセスが取れる", r.returncode == 0, f"rc={r.returncode}")

    prog = d / "par-progress.json"
    prog.write_text(json.dumps({"phase": "x", "reader_tree": {"days": {f"{n:02d}": {"material_commit": None} for n in range(6, 12)}}}) + "\n", encoding="utf-8")
    raises("progress: 書き手は自分の Day の steps・gates・material_commit 以外を書けない", lambda: pu.apply_patch({}, 6, {"phase": "y"}), "統合担当")
    raises("progress: snapshot していない Day の material_commit は書けない", lambda: pu.apply_patch({"reader_tree": {"days": {}}}, 6, {"material_commit": "abc"}), "snapshot")
    merged = pu.apply_patch({"gates": {"06": {"a": 1, "review_fix": {"x": 1}}}}, 6, {"gates": {"b": 2, "review_fix": {"y": 2}}})
    case("progress: gates はキーごとに混ぜる（前の記録を消さない）", merged["gates"]["06"] == {"a": 1, "b": 2, "review_fix": {"x": 1, "y": 2}}, str(merged))
    code = (
        "import sys; sys.path.insert(0, %r); import progress_update as pu; from pathlib import Path\n"
        "n = int(sys.argv[1])\n"
        "for i in range(15):\n"
        "    pu.update(n, {'gates': {f'k{i}': i}, 'material_commit': f'c{n}-{i}'}, None, Path(%r))\n"
    ) % (str(HERE.parent / "loop-runner"), str(prog))
    procs = [subprocess.Popen([sys.executable, "-c", code, str(n)]) for n in range(6, 12)]
    rcs = [p.wait() for p in procs]
    data = json.loads(prog.read_text(encoding="utf-8"))
    ok = all(rc == 0 for rc in rcs) and all(len(data["gates"][f"{n:02d}"]) == 15 and data["reader_tree"]["days"][f"{n:02d}"]["material_commit"] == f"c{n}-14" for n in range(6, 12)) and data["phase"] == "x"
    case("progress: 6 プロセスが同時に 15 回ずつ書いても、どの Day の記録も消えない", ok, f"rcs={rcs} " + json.dumps(data.get("gates", {}))[:400])

    repo = d / "par-repo"
    repo.mkdir()
    lr.git(repo, "init", "-q", "-b", "main")
    (repo / "a.txt").write_text("a\n", encoding="utf-8")
    (repo / "b.txt").write_text("b\n", encoding="utf-8")
    lr.git(repo, "add", "b.txt")
    msg = d / "par-msg.txt"
    msg.write_text("a だけ\n", encoding="utf-8")
    script = HERE.parent / "loop-runner/commit-lock.sh"
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
    r = subprocess.run(["bash", str(script), "commit", str(repo), str(msg), "a.txt"], capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    files = lr.git(repo, "show", "--name-only", "--format=", "HEAD", check=False).stdout.split()
    staged = lr.git(repo, "diff", "--cached", "--name-only").stdout.split()
    case("commit-lock.sh: 名指ししたパスだけを commit し、他の人が add した物は残す", r.returncode == 0 and files == ["a.txt"] and staged == ["b.txt"], f"rc={r.returncode} {r.stderr} files={files} staged={staged}")
    r = subprocess.run(["bash", str(script), "commit", str(repo), str(msg), "."], capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    case("commit-lock.sh: 「.」のような全体の指定は断る", r.returncode == 2, f"rc={r.returncode} {r.stderr}")
    lockfile = lr.LOCK_DIR / "commit.lock"
    holder = subprocess.Popen(["flock", str(lockfile), "sleep", "3"])
    time.sleep(0.5)
    r = subprocess.run(["bash", str(script), "run", "true"], capture_output=True, text=True, encoding="utf-8", errors="replace", env={**env, "COMMIT_LOCK_WAIT": "1"})
    holder.wait()
    case("commit-lock.sh: 別の人が持っている間は待ち、時間切れなら rc=75", r.returncode == 75, f"rc={r.returncode} {r.stderr}")
    r = subprocess.run(["bash", str(script), "run", sys.executable, "-c", "import sys; sys.path.insert(0, %r); import loop_runner as lr\nwith lr.repo_lock('commit', timeout=2): print('ok')" % str(HERE.parent / "loop-runner")], capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    case("commit-lock.sh run の中の loop_runner は同じ lock を二重に取らない（止まらない）", r.returncode == 0 and "ok" in r.stdout, f"rc={r.returncode} {r.stdout} {r.stderr}")

    for i in range(8):
        (repo / f"w{i}.txt").write_text(f"{i}\n", encoding="utf-8")
        (d / f"par-msg{i}.txt").write_text(f"w{i}\n", encoding="utf-8")
    procs = [subprocess.Popen(["bash", str(script), "commit", str(repo), str(d / f"par-msg{i}.txt"), f"w{i}.txt"], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env=env) for i in range(8)]
    rcs = [p.wait() for p in procs]
    per = {lr.git(repo, "log", "-1", "--format=%s", c).stdout.strip(): lr.git(repo, "show", "--name-only", "--format=", c).stdout.split() for c in lr.git(repo, "log", "-8", "--format=%h").stdout.split()}
    case("commit-lock.sh: 8 人が同時に commit しても全部通り、どの commit も自分のファイルだけ", rcs == [0] * 8 and per == {f"w{i}": [f"w{i}.txt"] for i in range(8)}, f"rcs={rcs} {per}")

    def row(day: int, h: str) -> dict[str, str]:
        f = f"day{day:02d}_x.md"
        return {"key": f"{f}::c::{h}", "file": f, "counter": "c", "action": "keep", "reason": "r"}

    base = {"_comment": "c", "entries": [row(6, "old"), row(7, "seven")]}
    got = pu.apply_dispositions(base, 6, [row(6, "new")])
    case("progress: dispositions は自分の Day の行だけを置き換え、他の Day の行は残す", [e["key"].split("::")[-1] for e in got["entries"]] == ["seven", "new"] and got["_comment"] == "c", str(got))
    raises("progress: dispositions に他の Day の行は書けない", lambda: pu.apply_dispositions(base, 6, [row(7, "x")]), "day06_")
    raises("progress: dispositions の行には reason が要る", lambda: pu.apply_dispositions(base, 6, [{**row(6, "x"), "reason": ""}]), "reason")
    disp = d / "par-disp.json"
    disp.write_text(json.dumps({"_comment": "c", "entries": []}) + "\n", encoding="utf-8")
    code = (
        "import sys; sys.path.insert(0, %r); import progress_update as pu; from pathlib import Path\n"
        "n = int(sys.argv[1])\n"
        "for i in range(10):\n"
        "    f = f'day{n:02d}_x.md'\n"
        "    rows = [{'key': f'{f}::c::{j}', 'file': f, 'counter': 'c', 'action': 'keep', 'reason': 'r'} for j in range(i + 1)]\n"
        "    pu.update(n, {'dispositions': rows}, None, Path(%r), Path(%r))\n"
    ) % (str(HERE.parent / "loop-runner"), str(prog), str(disp))
    procs = [subprocess.Popen([sys.executable, "-c", code, str(n)]) for n in range(6, 10)]
    rcs = [p.wait() for p in procs]
    entries = json.loads(disp.read_text(encoding="utf-8"))["entries"]
    ok = all(rc == 0 for rc in rcs) and all(sum(e["file"] == f"day{n:02d}_x.md" for e in entries) == 10 for n in range(6, 10))
    case("progress: 4 プロセスが同時に dispositions を書いても、どの Day の行も消えない", ok, f"rcs={rcs} n={len(entries)}")

    vt = d / "par-verify-tree"
    vt.mkdir()
    lr.git(vt, "init", "-q", "-b", "main")
    (vt / "f.txt").write_text("day 6\n", encoding="utf-8")
    lr.git(vt, "add", "f.txt")
    lr.git(vt, "commit", "-q", "-m", "day 06 end")
    lr.git(vt, "tag", "day-06-end")
    (vt / "f.txt").write_text("day 7\n", encoding="utf-8")
    lr.git(vt, "commit", "-q", "-am", "day 07 end")
    with lr.verify_source(6, vt, False) as (src, what):
        seen6 = (src / "f.txt").read_text(encoding="utf-8")
    case("verify: 作業ツリーが後の Day にあるときは tag day-NN-end の中身を見る", seen6 == "day 6\n" and src != vt and not src.exists(), f"{seen6!r} {what}")
    with lr.verify_source(6, vt, True) as (src, _):
        seen = (src / "f.txt").read_text(encoding="utf-8")
    case("verify: --worktree なら作業ツリーをそのまま見る", src == vt and seen == "day 7\n", seen)
    with lr.verify_source(7, vt, False) as (src, _):
        case("verify: tag がまだ無い Day は作業ツリーを見る", src == vt)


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
        parallel_cases(plan, Path(d))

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
