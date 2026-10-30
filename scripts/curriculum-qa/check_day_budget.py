#!/usr/bin/env python3
"""日割りの下書き（material/_meta/day-budget.json）が1日の上限に収まり、app/ と数が合うかを見る。

プランの量の予算（§4）は、1日あたり写経 200 行・新しい概念 3つ・新規と変更のファイル 5つ・
Step の見積もり合計 120 分を上限にしている。これを超えた日は、初心者が2時間では終わらない。
数字は日割りを動かすたびにずれるので、人の目では守れない。

見るのは次の5つ。

1. 上限: JSON の limits（meta.limits か最上位の limits）、無ければ既定値 200/3/5/120 を超えた Day。
   関数の中で、後の Day に教える概念を先に使っている Day（early_use）も数える。
2. over の記録: 1 で見つけた超過が over に同じ値で書いてあるか。書いていない超過と、
   もう超えていないのに残っている over は、下書きのほうが古い。
3. 合計: 各 Day の copy_lines・file_count・minutes_total が、files と steps の合計と合うか。
   同じファイルのどの行にも同じ file_lines_planned が入っていて、日ごとの行の合計と合うか。
4. app/ との突き合わせ: files に書いた行数を、作業ツリーの実ファイルの行数と比べる。
   - 行の数え方は meta.counting と同じ「空行を除いた物理行」。
   - 1つのファイルは何日かに分けて書くので、ファイル単位では「全 Day の lines の合計」と
     「実ファイルの行数」を比べる。骨組みを配布するファイル（distributed の typed_lines）は、
     配布する行（distributed_lines）を引いた残りと比べる。
   - files の1行に unit（Python の関数・クラス名、"Class.method"、テンプレの "block 名"）か
     range（[開始行, 終了行]、1始まりで両端を含む）があれば、その範囲の行数と lines を比べる。
     アンカーの印の書式は Phase 3.8 の fence-spec で決めるので、今の下書きにはまだ無い。
   - file_lines_now が実ファイルの行数と合うか。
5. 割り当て: app/ の Python とテンプレートが、days（写経）か distributed（配布）のどちらかに入っているか。
   両方に入っていたら、同じ行を2回数えるか1回も数えないかのどちらかになる。例外は、
   distributed 側が typed_lines を持つ骨組み配布（base.html のナビだけを Day ごとに足す形）で、
   このときは配布と写経の行数の和が実ファイルの行数と合うことを 4 で確かめる。

モード:
- 既定（ゲート）: 1〜5 のどれか1件でもあれば exit 1。Phase 3.6 の了承後と Phase 4 で使う。
- --report: 超過のある Day を一覧にする。超過が over に書いてあれば exit 0（了承前の下書きでは
  超過が残るのが想定内）。over の記録漏れ・古い over・合計のずれは、下書きそのものの誤りなので
  exit 1。app/ との突き合わせと割り当ては、簡素化（simplify）を app/ に入れる前は合わないので、
  件数と中身を出すだけにする（ゲートでは FATAL）。
- --material DIR: 本文のコードブロックの行数を数えて同じ上限に当てる入口。Phase 4 で中身を書く。
  今は未実装と出して exit 2 にする（黙って緑にしない）。
"""

from __future__ import annotations

import argparse
import ast
import fnmatch
import json
import re
import sys
from pathlib import Path
from typing import Any

DEFAULT_LIMITS = {"copy_lines": 200, "concepts": 3, "files": 5, "minutes": 120}
LIMIT_LABEL = {
    "copy_lines": "写経の行",
    "concepts": "新しい概念",
    "files": "ファイル",
    "minutes": "見積もり分",
}
REPO = Path(__file__).resolve().parents[2]
DEFAULT_BUDGET = REPO / "material/_meta/day-budget.json"

# --report でも exit 1 にする種類。下書きの中で数が食い違っているもので、了承の前でも直せる。
REPORT_FATAL = {"over-unrecorded", "over-stale", "total"}

# distributed の path は「a・b・c」のように1行に複数を並べることがある。
PATH_SEP = "・"

BLOCK = re.compile(r"{%-?\s*block\s+(\w+)")
ENDBLOCK = re.compile(r"{%-?\s*endblock")


class BudgetError(Exception):
    """JSON が読めないか、必要な欄が無い。検査の前提が崩れているので数えない。"""


def nonblank(lines: list[str]) -> int:
    return sum(1 for line in lines if line.strip())


def read_lines(path: Path) -> list[str] | None:
    try:
        return path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return None


def python_unit(src: str, name: str) -> tuple[int, int] | None:
    """関数・クラス（"Class.method" も）の、デコレータを含む行の範囲を返す。"""
    tree = ast.parse(src)
    parts = name.split(".")
    body: list[ast.stmt] = tree.body
    found: ast.stmt | None = None
    for i, part in enumerate(parts):
        found = None
        for node in body:
            defs = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
            if isinstance(node, defs) and node.name == part:
                found = node
                break
        if found is None:
            return None
        if i < len(parts) - 1:
            if not isinstance(found, ast.ClassDef):
                return None
            body = found.body
    assert found is not None and found.end_lineno is not None
    decorators = getattr(found, "decorator_list", [])
    start = min([d.lineno for d in decorators] + [found.lineno])
    return start, found.end_lineno


def template_block(lines: list[str], name: str) -> tuple[int, int] | None:
    """{% block name %} から対応する {% endblock %} までの行の範囲を返す。"""
    stack: list[tuple[str, int]] = []
    for no, line in enumerate(lines, 1):
        opened = [m for m in BLOCK.finditer(line)]
        closes = len(ENDBLOCK.findall(line))
        for m in opened:
            stack.append((m.group(1), no))
        for _ in range(closes):
            if not stack:
                break
            block, start = stack.pop()
            if block == name:
                return start, no
    return None


def unit_range(path: Path, lines: list[str], unit: str) -> tuple[int, int] | None:
    if unit.startswith("block "):
        return template_block(lines, unit.split(None, 1)[1].strip())
    if path.suffix == ".py":
        return python_unit("\n".join(lines) + "\n", unit)
    return None


def load(path: Path) -> dict[str, Any]:
    try:
        budget = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as e:
        raise BudgetError(f"見つかりません: {path}") from e
    except json.JSONDecodeError as e:
        raise BudgetError(f"JSON として読めません: {path}: {e}") from e
    if not isinstance(budget, dict) or not isinstance(budget.get("days"), list):
        raise BudgetError(f"days の配列がありません: {path}")
    for d in budget["days"]:
        for key in ("day", "concepts", "files", "steps"):
            if key not in d:
                raise BudgetError(f"Day {d.get('day', '?')} に {key} がありません")
        for f in d["files"]:
            if "path" not in f or not isinstance(f.get("lines"), int):
                raise BudgetError(f"Day {d['day']} の files に path か lines がありません")
    return budget


def limits_of(budget: dict[str, Any]) -> dict[str, int]:
    given = budget.get("limits") or budget.get("meta", {}).get("limits") or {}
    return {k: int(given.get(k, v)) for k, v in DEFAULT_LIMITS.items()}


def unique_paths(day: dict[str, Any]) -> list[str]:
    return list(dict.fromkeys(f["path"] for f in day["files"]))


def day_values(day: dict[str, Any]) -> dict[str, int]:
    return {
        "copy_lines": sum(f["lines"] for f in day["files"]),
        "concepts": len(day["concepts"]),
        "files": len(unique_paths(day)),
        "minutes": sum(int(s.get("minutes", 0)) for s in day["steps"]),
    }


def compute_excess(budget: dict[str, Any], limits: dict[str, int]) -> list[dict[str, Any]]:
    """上限を超えた項目と、後の Day に教える概念を先に使う Day を並べる。"""
    taught: dict[str, int] = {}
    for d in budget["days"]:
        for c in d["concepts"]:
            taught.setdefault(c, d["day"])
    out: list[dict[str, Any]] = []
    for d in budget["days"]:
        for item, value in day_values(d).items():
            if value > limits[item]:
                out.append(
                    {
                        "day": d["day"],
                        "item": item,
                        "value": value,
                        "limit": limits[item],
                        "excess": value - limits[item],
                    }
                )
        early = [c for c in d.get("early_use", []) if taught.get(c, 10**9) > d["day"]]
        if early:
            out.append({"day": d["day"], "item": "early_use", "value": sorted(early)})
    return out


def _key(e: dict[str, Any]) -> tuple[int, str]:
    return int(e["day"]), str(e["item"])


def _same_value(a: Any, b: Any) -> bool:
    if isinstance(a, list) and isinstance(b, list):
        return sorted(map(str, a)) == sorted(map(str, b))
    return bool(a == b)


def check_over(budget: dict[str, Any], computed: list[dict[str, Any]]) -> list[tuple[str, Any, str]]:
    recorded = {_key(e): e for e in budget.get("over", [])}
    found = {_key(e): e for e in computed}
    out: list[tuple[str, Any, str]] = []
    for k, e in found.items():
        r = recorded.get(k)
        if r is None:
            out.append(
                ("over-unrecorded", e["day"], f"{e['item']}={e['value']} の超過が over に書いてありません")
            )
        elif not _same_value(r.get("value"), e["value"]):
            out.append(
                ("over-stale", e["day"], f"{e['item']}: over は {r.get('value')}、数え直すと {e['value']}")
            )
    for k, r in recorded.items():
        if k not in found:
            out.append(("over-stale", r["day"], f"{r['item']}: over にあるが、数え直すと超えていません"))
    return out


def check_totals(budget: dict[str, Any]) -> list[tuple[str, Any, str]]:
    out: list[tuple[str, Any, str]] = []
    planned: dict[str, set[int]] = {}
    sums: dict[str, int] = {}
    for d in budget["days"]:
        v = day_values(d)
        for field, item in (
            ("copy_lines", "copy_lines"),
            ("file_count", "files"),
            ("minutes_total", "minutes"),
        ):
            if field in d and d[field] != v[item]:
                out.append(("total", d["day"], f"{field} は {d[field]}、files・steps の合計は {v[item]}"))
        for f in d["files"]:
            sums[f["path"]] = sums.get(f["path"], 0) + f["lines"]
            if f.get("file_lines_planned") is not None:
                planned.setdefault(f["path"], set()).add(f["file_lines_planned"])
    for p, vals in sorted(planned.items()):
        if len(vals) > 1:
            out.append(("total", None, f"{p}: file_lines_planned が行ごとに違います {sorted(vals)}"))
        elif sums[p] != next(iter(vals)):
            out.append(
                (
                    "total",
                    None,
                    f"{p}: 日ごとの lines の合計 {sums[p]} と file_lines_planned {next(iter(vals))} が違います",
                )
            )
    return out


def distributed_patterns(budget: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    out = []
    for e in budget.get("distributed", []):
        for part in str(e.get("path", "")).split(PATH_SEP):
            part = part.strip()
            if part:
                out.append((part, e))
    return out


def match_distributed(path: str, patterns: list[tuple[str, dict[str, Any]]]) -> dict[str, Any] | None:
    for pat, e in patterns:
        if path == pat or fnmatch.fnmatchcase(path, pat):
            return e
        if pat.endswith("/") and path.startswith(pat):
            return e
    return None


def check_sync(budget: dict[str, Any], repo: Path) -> tuple[list[tuple[str, Any, str]], int]:
    """files の行数を作業ツリーの実ファイルと比べる。2つ目の値は範囲指定の無いアンカーの数。"""
    out: list[tuple[str, Any, str]] = []
    patterns = distributed_patterns(budget)
    sums: dict[str, int] = {}
    now: dict[str, set[Any]] = {}
    no_range = 0
    for d in budget["days"]:
        for f in d["files"]:
            p = f["path"]
            sums[p] = sums.get(p, 0) + f["lines"]
            if "file_lines_now" in f:
                now.setdefault(p, set()).add(f["file_lines_now"])
            unit, rng = f.get("unit"), f.get("range")
            if unit is None and rng is None:
                if f.get("mode") == "anchor":
                    no_range += 1
                continue
            lines = read_lines(repo / p)
            if lines is None:
                continue
            if rng is not None:
                start, end = int(rng[0]), int(rng[1])
                span: tuple[int, int] | None = (start, end) if 1 <= start <= end <= len(lines) else None
                label = f"range {start}-{end}"
            else:
                span = unit_range(repo / p, lines, str(unit))
                label = f"unit {unit}"
            if span is None:
                out.append(("sync", d["day"], f"{p}: {label} が実ファイルに見つかりません"))
                continue
            actual = nonblank(lines[span[0] - 1 : span[1]])
            if actual != f["lines"]:
                out.append(
                    ("sync", d["day"], f"{p}: {label} は実ファイルで {actual} 行、lines は {f['lines']}")
                )
    for p, total in sorted(sums.items()):
        lines = read_lines(repo / p)
        if lines is None:
            out.append(("sync", None, f"{p}: app/ に実ファイルがありません（lines の合計 {total}）"))
            continue
        actual = nonblank(lines)
        dist = match_distributed(p, patterns)
        expected = actual
        if dist is not None and dist.get("typed_lines") is not None:
            expected = actual - int(dist.get("distributed_lines") or 0)
            if total != int(dist["typed_lines"]):
                out.append(
                    (
                        "sync",
                        None,
                        f"{p}: lines の合計 {total} と distributed の typed_lines {dist['typed_lines']} が違います",
                    )
                )
        if total != expected:
            what = "配布分を引いた実ファイル" if expected != actual else "実ファイル"
            out.append(("sync", None, f"{p}: {what}は {expected} 行、lines の合計は {total}"))
        for v in sorted(now.get(p, set()), key=str):
            if v is not None and v != actual:
                out.append(("sync", None, f"{p}: file_lines_now は {v}、実ファイルは {actual} 行"))
    return out, no_range


def app_sources(repo: Path) -> list[str]:
    app = repo / "app"
    if not app.is_dir():
        return []
    found = [
        p
        for p in app.rglob("*")
        if p.is_file() and p.suffix in (".py", ".html") and "__pycache__" not in p.parts
    ]
    return sorted(p.relative_to(repo).as_posix() for p in found)


def check_assign(budget: dict[str, Any], repo: Path) -> list[tuple[str, Any, str]]:
    out: list[tuple[str, Any, str]] = []
    patterns = distributed_patterns(budget)
    typed = {f["path"] for d in budget["days"] for f in d["files"]}
    for p in app_sources(repo):
        if p not in typed and match_distributed(p, patterns) is None:
            out.append(("assign", None, f"{p}: 写経（days）にも配布（distributed）にも入っていません"))
    for p in sorted(typed):
        dist = match_distributed(p, patterns)
        if dist is not None and dist.get("typed_lines") is None:
            out.append(("dual", None, f"{p}: distributed と days の両方に入っています（{dist.get('path')}）"))
    return out


def run(
    budget_path: Path, repo: Path
) -> tuple[list[dict[str, Any]], list[tuple[str, Any, str]], dict[str, Any]]:
    budget = load(budget_path)
    limits = limits_of(budget)
    excess = compute_excess(budget, limits)
    findings: list[tuple[str, Any, str]] = []
    for e in excess:
        if e["item"] == "early_use":
            msg = f"後の Day に教える概念を先に使う: {', '.join(e['value'])}"
        else:
            msg = f"{LIMIT_LABEL[e['item']]} {e['value']} が上限 {e['limit']} を {e['excess']} 超えています"
        findings.append(("over", e["day"], msg))
    findings += check_over(budget, excess)
    findings += check_totals(budget)
    sync, no_range = check_sync(budget, repo)
    findings += sync
    findings += check_assign(budget, repo)
    return excess, findings, {"budget": budget, "limits": limits, "no_range": no_range}


def print_days(budget: dict[str, Any], limits: dict[str, int], excess: list[dict[str, Any]]) -> None:
    over_items: dict[int, set[str]] = {}
    for e in excess:
        over_items.setdefault(e["day"], set()).add(e["item"])
    print("Day | 写経 | 概念 | ファイル | 分 | 超過")
    for d in budget["days"]:
        v = day_values(d)
        cells = [f"{v[k]}{'*' if k in over_items.get(d['day'], set()) else ''}" for k in DEFAULT_LIMITS]
        marks = ", ".join(sorted(over_items.get(d["day"], set())))
        print(f"{d['day']:>3} | " + " | ".join(cells) + f" | {marks}")
    print(f"上限: {limits}（* が超過）")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("budget", nargs="?", default=str(DEFAULT_BUDGET))
    ap.add_argument("--repo", default=str(REPO), help="app/ を数えるリポジトリのルート")
    ap.add_argument(
        "--report", action="store_true", help="超過のある Day を一覧にする（over に書いた超過では落とさない）"
    )
    ap.add_argument("--material", metavar="DIR", help="本文のコードブロックの行数を数える（Phase 4 で実装）")
    args = ap.parse_args(argv[1:])

    if args.material is not None:
        print(
            "❌ 未実装: --material（本文のコードブロックの行数を Day の上限に当てる検査は Phase 4 で書く）。"
            "何も検査していません",
            file=sys.stderr,
        )
        return 2

    try:
        excess, findings, ctx = run(Path(args.budget), Path(args.repo))
    except BudgetError as e:
        print(f"❌ {e}", file=sys.stderr)
        return 2

    if args.report:
        print_days(ctx["budget"], ctx["limits"], excess)
        print("")

    for kind, day, msg in findings:
        where = f"Day {day}" if day is not None else "-"
        if args.report and kind not in REPORT_FATAL:
            tag = "記録済み" if kind == "over" else "ゲートでは FATAL"
            print(f"  [{kind}] {where}: {msg}（{tag}）")
        else:
            print(f"❌ FATAL [{kind}] {where}: {msg}")
    if ctx["no_range"]:
        print(
            f"ℹ️  範囲（unit・range）の無いアンカー {ctx['no_range']} 件はファイル単位の合計だけで比べました（fence-spec 確定後に入れる）"
        )

    kinds: dict[str, int] = {}
    for kind, _, _ in findings:
        kinds[kind] = kinds.get(kind, 0) + 1
    days_over = sorted({e["day"] for e in excess})
    summary = ", ".join(f"{k} {n}" for k, n in sorted(kinds.items())) or "なし"
    print(f"件数: {summary}／超過のある Day: {days_over or 'なし'}")

    if args.report:
        bad = [f for f in findings if f[0] in REPORT_FATAL]
        if bad:
            print(f"❌ check_day_budget --report: 下書きの数が食い違っています（{len(bad)} 件）")
            return 1
        print(f"✅ check_day_budget --report: over の記録と合計は一致（ゲートでは FATAL {len(findings)} 件）")
        return 0
    if findings:
        print(f"❌ check_day_budget: FATAL {len(findings)} 件")
        return 1
    print("✅ check_day_budget: 上限内で、app/ とも一致")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
