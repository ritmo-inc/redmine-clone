"""30日の day-budget.json を組み立てる（Phase 3.6b）。

行数は手で書かない。各 Day のファイルの「どこを書くか」を unit（関数・クラス）か range（行の範囲）で
指定し、作業ツリーの実ファイルから check_day_budget.py と同じ数え方で数える。range を指定しない
"rest" は、そのファイルで他の Day が書かない残りの行を range の並びにして書き出す。
だから全部の anchor に unit か range が入り、ゲートが Day の間の付け替えを見つけられる。

使い方: python3 gen30.py <repo> <出力 json>
"""
import json
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
OUT = Path(sys.argv[2])
sys.path.insert(0, str(REPO / "scripts/curriculum-qa"))
import check_day_budget as cdb  # noqa: E402

from plan30 import DAYS, TEST_DAY, DIST, NOTES  # noqa: E402

OLD = json.loads((REPO / "material/_meta/day-budget.json").read_text(encoding="utf-8"))
LIMIT = {"copy_lines": 200, "concepts": 3, "files": 5, "minutes": 120}
MIN_PER_STEP, MIN_PER_LINE = 8, 0.4
OVERHEAD = {"per_teach": 10, "per_other": 5, "per_day": 10}


def lines_of(path):
    return (REPO / path).read_text(encoding="utf-8").splitlines()


def span_lines(path, pieces):
    """pieces から行番号の集合を返す（'rest' と 'all' は呼び出し側で扱う）。"""
    src = lines_of(path)
    got = set()
    units, ranges = [], []
    for p in pieces:
        if p[0] == "u":
            r = cdb.unit_range(REPO / path, src, p[1])
            assert r, (path, p)
            got.update(range(r[0], r[1] + 1))
            units.append(p[1])
        elif p[0] == "r":
            a, b = p[1], p[2] if len(p) > 2 else p[1]
            assert 1 <= a <= b <= len(src), (path, p)
            got.update(range(a, b + 1))
            ranges.append([a, b])
    return got, units, ranges


def compress(nums):
    out = []
    for n in sorted(nums):
        if out and out[-1][1] == n - 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return out


def main():
    # 1回目: ファイルごとに、明示した行の集合を集める（rest の計算に使う）
    taken = {}
    for d in DAYS:
        for f in d["files"]:
            path, pieces = f[0], f[3]
            if pieces in ("all", "rest"):
                continue
            pieces = [p for p in pieces if p != ("rest",)]
            got, _, _ = span_lines(path, pieces)
            dup = taken.setdefault(path, set()) & got
            assert not dup, (d["day"], path, sorted(dup)[:5])
            taken[path] |= got
    days_out, over = [], []
    file_total = {}
    for d in DAYS:
        files, steps = [], []
        for t, m, *k in d.get("pre_steps", []):
            steps.append({"title": t, "minutes": m, **({"kind": k[0]} if k else {})})
        for f in d["files"]:
            path, mode, anchor, pieces, step = f[:5]
            extra = f[5] if len(f) > 5 else {}
            src = lines_of(path)
            nonblank_all = cdb.nonblank(src)
            entry = {"path": path, "mode": mode, "anchor": anchor}
            if pieces == "all":
                n = nonblank_all
                if path in DIST:
                    n = DIST[path]["typed"]
            else:
                if pieces == "rest":
                    nums = set(range(1, len(src) + 1)) - taken.get(path, set())
                    nums = {i for i in nums if src[i - 1].strip()}
                    rng = compress(nums)
                    units = []
                else:
                    nums, units, _ = span_lines(path, pieces)
                    if ("rest",) in pieces:
                        rest = set(range(1, len(src) + 1)) - taken.get(path, set())
                        nums |= {i for i in rest if src[i - 1].strip()}
                    # unit で書けるものは unit、残りは range にする
                    unit_nums = set()
                    for u in units:
                        r = cdb.unit_range(REPO / path, src, u)
                        unit_nums.update(range(r[0], r[1] + 1))
                    rng = compress({i for i in nums - unit_nums if src[i - 1].strip()})
                if units:
                    entry["unit"] = units
                if rng:
                    entry["range"] = rng
                n = sum(1 for i in nums if src[i - 1].strip())
            entry["lines"] = n
            entry["file_lines_now"] = nonblank_all
            entry.update(extra)
            files.append(entry)
            file_total[path] = file_total.get(path, 0) + n
            steps.append({"title": step, "minutes": round(MIN_PER_STEP + MIN_PER_LINE * n)})
        for t, m, *k in d.get("post_steps", []):
            steps.append({"title": t, "minutes": m, **({"kind": k[0]} if k else {})})
        if d["files"]:
            steps.append({"title": "flask run で画面を開いて確かめる（テストは読者に配らず、作者の verify_day が test_markers を回す）", "minutes": 10})
            if d.get("push"):
                steps.append({"title": d["push"][0], "minutes": d["push"][1], "kind": "push"})
            elif d["day"] >= 5:
                steps.append({"title": "git add と git commit でこの Day の終わりを残す", "minutes": 3, "kind": "commit"})
        e = {
            "day": d["day"], "title": d["title"], "features": d.get("features", []),
            "concepts": d.get("concepts", []), "use": d.get("use", []),
            "early_use": d.get("early_use", []), "prework": d.get("prework", []),
            "files": files,
        }
        if d.get("note"):
            e["note"] = d["note"]
        e["copy_lines"] = sum(f["lines"] for f in files)
        e["file_count"] = len({f["path"] for f in files})
        e["test_markers"] = sorted(t for t, day in TEST_DAY.items() if day == d["day"])
        e["steps"] = steps
        e["minutes_overhead"] = cdb.overhead_minutes(e, OVERHEAD)
        e["minutes_total"] = sum(s["minutes"] for s in steps) + e["minutes_overhead"]
        days_out.append(e)
    for e in days_out:
        for f in e["files"]:
            f["file_lines_planned"] = file_total[f["path"]]

    budget = {k: OLD[k] for k in ("meta", "concepts", "days", "distributed", "simplify", "over", "options")}
    budget["days"] = days_out
    meta = budget["meta"]
    meta.update(NOTES["meta"])
    meta["limits"] = LIMIT
    meta["counting"]["minutes_overhead"] = OVERHEAD
    meta["policy"].update(NOTES["policy"])
    meta.pop("checks_note", None)
    budget["distributed"] = NOTES["distributed"](OLD["distributed"])
    budget["simplify"] = NOTES["simplify"](OLD["simplify"])
    budget["options"] = NOTES["options"](OLD["options"])
    budget["concepts"] = NOTES["concepts"](OLD["concepts"])
    budget["over"] = []
    excess = cdb.compute_excess(budget, LIMIT)
    coding = [e for e in days_out if e["files"]]
    need = sum(cdb.day_values(e, OVERHEAD)["minutes"] for e in coding)
    cap = len(coding) * LIMIT["minutes"]
    fits = "収まらない" if need > cap else "ほぼ収まる"
    reason = (f"見積もりの係数（Step ごとに {MIN_PER_STEP} 分＋1行 {MIN_PER_LINE} 分、概念・use・Day ごとの上乗せ）では、写経のある Day{coding[0]['day']}〜{coding[-1]['day']}"
              f"（{len(coding)} 日）の合計 {need} 分が枠 {cap} 分に{fits}。Flask・DB・認証の概念は前提の順に並ぶので Day4〜12 は1日3概念で埋まり、"
              "行が少ないまま時間が余る（meta.shape の minutes_left_on_other_days）。余った時間に回せる行は、どれもまだ教えていない概念を使う。"
              "行・概念・ファイルの上限と、各 Day の終わりにアプリが動くこと（前向きの参照 0）を守って全機能を入れると、後半の Day の時間だけが超える")
    for x in excess:
        if x["item"] == "minutes":
            x["accepted"] = {"reason": reason, "until": "Phase 3.8 の試作（Day01〜03 と1つの機能の Day）で Step ごとの時間を測り、係数を置き換えたら数え直す。それでも超える Day は Step を分けるか日割りを組み直す",
                             "approved": False,
                             "approval": "ユーザー未了承。決定（Step 合計 120 分のまま）と食い違うので、受け入れるか・上限か日数か係数を変えるかをユーザーに決めてもらう"}
    budget["over"] = excess
    over_min = sum(x["excess"] for x in excess if x["item"] == "minutes")
    under = sum(max(0, LIMIT["minutes"] - cdb.day_values(e, OVERHEAD)["minutes"]) for e in coding)
    meta["shape"] = {
        "no_code_days": [e["day"] for e in days_out if not e["files"] and e["day"] != len(days_out)],
        "coding_days": f"Day{coding[0]['day']}〜{coding[-1]['day']}（{len(coding)} 日）",
        "lines_total": sum(e["copy_lines"] for e in coding),
        "lines_per_coding_day": round(sum(e["copy_lines"] for e in coding) / len(coding), 1),
        "minutes_needed": need, "minutes_capacity": cap,
        "minutes_over_total": over_min, "minutes_left_on_other_days": under,
        "concepts_on_coding_days": sum(len(e["concepts"]) for e in coding),
        "note": ("Day4〜12 は1日3概念の上限で進みが決まり（Flask・DB・認証の概念が前提の順に並ぶ）、行が少なく時間が余る。"
                 f"Day13〜28 は行が多く時間が超える。合計 {need} 分が枠 {cap} 分を{'超えるので、写経のある Day の中でどう並べ替えても、全 Day を 120 分以内にはできない' if need > cap else '下回るが、余った Day に回せる行が無い（どれもまだ教えていない概念を使う）ので、並べ替えでは消せない'}"),
    }
    meta["totals"]["nonblank_planned"] = sum(e["copy_lines"] for e in days_out)
    patterns = cdb.distributed_patterns(budget)
    typed = {f["path"] for e in days_out for f in e["files"]}
    pending = {p for p in cdb.scope_files(budget, REPO) if p not in typed and cdb.match_distributed(p, patterns) is None}
    nb = ph = 0
    for p in sorted(typed | pending):
        ls = cdb.read_lines(REPO / p)
        if ls is not None:
            nb += cdb.nonblank(ls); ph += len(ls)
    meta["totals"]["nonblank_now"], meta["totals"]["physical_now"] = nb, ph
    # 数えた中身（app/・tests/ など）を最後に変えた commit。day-budget.json 自身の commit は後から付くので HEAD は使わない
    meta["repo_head"] = __import__("subprocess").run(["git", "-C", str(REPO), "log", "-1", "--format=%h", "--", "app", "tests", "config.py", "gunicorn.conf.py", "render.yaml", "migrations"], capture_output=True, text=True).stdout.strip()
    meta["repo_head_note"] = "数えた app/・tests/・config.py・gunicorn.conf.py・render.yaml・migrations/ を最後に変えた commit（この JSON の commit ではない）"
    meta["totals"]["capacity_coding_days"] = len(coding) * LIMIT["copy_lines"]
    meta["totals"].pop("capacity_day1_20", None)
    meta["totals"].pop("capacity_day4_20", None)
    meta["totals"]["note"] = ("now は作業ツリーの数え直し（写経に入れたファイル。base.html は配布の骨組みも含めた全体）。"
                              "planned は days の lines の合計（base.html は写経の21行だけ）。check_day_budget.py が planned を --report で、now をゲートで数え直す")
    OUT.write_text(json.dumps(budget, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Day | 行 | 概念 | ファイル | 分")
    for e in days_out:
        v = cdb.day_values(e, OVERHEAD)
        flag = " ".join(k for k in v if v[k] > LIMIT[k])
        print(f"{e['day']:>3} | {v['copy_lines']:>3} | {v['concepts']} | {v['files']} | {v['minutes']:>3} {flag}  {e['title']}")
    print("合計", meta["totals"]["nonblank_planned"], "over", len(excess))
    for x in excess:
        print("  over", x)


if __name__ == "__main__":
    main()
