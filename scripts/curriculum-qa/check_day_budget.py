#!/usr/bin/env python3
"""日割りの下書き（material/_meta/day-budget.json）が1日の上限に収まり、app/ と数が合うかを見る。

プランの量の予算（§4）は、1日あたり写経 200 行・新しい概念 3つ・新規と変更のファイル 5つ・
Step の見積もり合計 120 分を上限にしている。これを超えた日は、初心者が2時間では終わらない。
数字は日割りを動かすたびにずれるので、人の目では守れない。

見るのは次のとおり。

1. 上限: JSON の limits（meta.limits か最上位の limits）、無ければ既定値 200/3/5/120 を超えた Day。
   関数の中で、後の Day に教える概念を先に使っている Day（early_use）も数える。
   見積もり分は Step の minutes の合計に、写経のある Day だけ概念の説明と詰まりの分
   （meta.counting.minutes_overhead）を足したもの。打つ時間だけでは2時間に収まるように見えてしまう。
2. over の記録: 1 で見つけた超過が over に同じ値（value・limit・excess）で書いてあるか。
   見積もり分（minutes）の超過だけは、over の項目に accepted（reason と until）を書けばゲートでも
   落とさず「受け入れ済み」と出す。accepted.approved が true でなければ「ユーザー未了承」と添えて出す。分の係数は実測ではない（Phase 3.8 の試作で測って置き換える）ので、
   測るまでの間だけ認める。行・概念・ファイルの超過には accepted を書けない（書けば policy で FATAL）。
3. 合計: 各 Day の copy_lines・file_count・minutes_total が files と steps の合計と合うか。
   file_lines_planned と meta.totals も数え直す。
4. 概念の順番: 最上位の concepts（概念の一覧と前提 prereq）を使い、
   - teach は concepts に1回だけ、prework は prework に1回だけ、use は use に1回以上置く
     （simplify で消える概念は dropped_by を書く）。backstage は置かない。
   - Day の概念を使う時点で、その前提が「前の Day まで」か「同じ Day の前の位置・prework・use・
     early_use」に置いてあるか。early_use に書けば先に使うことは認めるが、1 で超過として数える。
5. 決まり（meta.policy）: 祝賀の Day（新機能・概念・ファイルなし）が最後にあり、
   必須の概念（Python 入門・Git・デプロイ）がそれより前に教えてあるか。Day の番号が 1 から連続しているか。
6. Step の抜け: migrate を教えた Day からは、モデルの表が変わる Day に flask db migrate・upgrade の Step
   （kind: migrate）があるか。Git を教えた Day からは写経のある Day に commit の Step、
   公開を教えた Day からは push の Step（kind: commit / push）があるか。
   既存モデルへのアンカーは schema（表が変わるか）を必ず書く。
7. app/ との突き合わせ（sync）: files の行数と作業ツリーの実ファイルの行数（空行を除く物理行）。
   unit（関数・クラス・{% block %}。1つか並び）か range（[開始, 終了] か、その並び）があれば、
   その範囲の空行を除く行数とも比べる。同じファイルの同じ行を2つの Day が書いていれば、それも FATAL。
8. 割り当て（assign / dual）: meta.policy.assign_scope に当たる作業ツリーのファイルが、
   days（写経）か distributed（配布）のどちらか1つに入っているか。
9. テスト: tests/ のテスト関数を ast で数え、test_markers に1回ずつ入っているか（tests）。
   tests/ の @pytest.mark.day が日割りと合うか（marker）。テストファイルの先頭の import が、
   そのファイルの一番早い Day より後に書くモジュールを読んでいないか（test-import）。
10. url_for の向き先（endpoint）: ファイルを最後に書く Day より後に作る Blueprint を url_for で
    指していないか。その間の Day は BuildError で画面が落ちる。
11. 前向きの参照（forward）: 行ごとに書く Day を決め（unit・range、無ければファイル全体）、その行が
    後の Day に書くものを指していないか。見るのは4種類。
    - from app… import の名前（関数・クラス・変数の定義の行の Day、サブモジュールならその最初の Day）
    - url_for('bp.ビュー') のビュー関数の Day と、Blueprint を登録する register_blueprint の行の Day
    - render_template と {% extends %}・{% include %} が読むテンプレートの最初の Day
    その間の Day は import で起動しないか、画面が BuildError・TemplateNotFound で 500 になる。
13. 学習者の枝（learner）: meta.policy.learner_branch があれば、写経する render.yaml の branch: が
    その枝でないときに、項目の learner_lines（{行番号: 読者が打つ行}）でその行を差し替えているか。
    最初の push の Day までの Step に git init -b <枝> か git branch -M <枝> があるか（Git の既定の枝名は
    master のこともあり、Render の Blueprint が枝を見つけられない）。
12. 範囲の指定（range）: anchor と、2つ以上の Day に出るファイルの項目は unit か range を必ず持つ。
    無いと、Day の間で行を付け替えても合計が同じなら通ってしまう。
14. 本文との突き合わせ（body）: material/30days-curriculum/dayNN_*.md があれば、本文の Step の表
    （`| Step N | 題 | M分 |`）の分の並びが steps の minutes と同じか、「全部で約 N 分」（無い Day は
    「**合計時間**: 約 N 分」）が minutes_total と同じか。付録 appendix_01_*.md の目次の行の題・手を動かす時間・
    全部の目安が、本文の見出し・合計時間・全部で約と同じか。数と決まった書き方の文字列が一致するかだけを見る。

モード:
- 既定（ゲート）: どれか1件でもあれば exit 1。Phase 3.6 の了承後と Phase 4 で使う。
- --report: 超過のある Day を一覧にする。超過が over に書いてあれば exit 0（了承前の下書きでは
  超過が残るのが想定内）。下書きの中で食い違っているもの（REPORT_FATAL）は exit 1。
  app/ や tests/ を直さないと合わないもの（sync・assign・marker・endpoint など）は件数と中身だけ出す。
- --material DIR: 本文のコードブロックの行数を数えて同じ上限に当てる入口。Phase 4 で中身を書く。
  今は未実装と出して exit 2 にする（黙って緑にしない）。

まだ見ていないもの: テンプレートの中の属性（task.is_doing など）やモデルの relationship の文字列
（"Comment"）が後の Day のものかどうかは、静的には見ない。check_day_trees.py が Day ごとのツリーを
組んで起動し、GET の画面を全部開いてテンプレートの未定義と 500 を数える。
"""

from __future__ import annotations

import argparse
import ast
import bisect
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
REPORT_FATAL = {
    "learner",
    "over-unrecorded",
    "over-stale",
    "total",
    "concept",
    "prereq",
    "policy",
    "migrate",
    "git",
    "tests",
}

LEVELS = ("teach", "use", "prework", "backstage")
STEP_KINDS = ("migrate", "commit", "push")
POLICY_KEYS = (
    "celebration_day",
    "required_concepts",
    "migrate_concept",
    "models_glob",
    "commit_from_concept",
    "push_from_concept",
    "assign_scope",
)
OVERHEAD_KEYS = ("per_teach", "per_other", "per_day")
TOTALS_KEYS = ("nonblank_now", "physical_now", "nonblank_planned")

# distributed の path は「a・b・c」のように1行に複数を並べることがある。
PATH_SEP = "・"
SKIP_DIRS = {
    "__pycache__",
    ".venv",
    "node_modules",
    ".git",
    "instance",
    ".mypy_cache",
    ".pytest_cache",
}

BLOCK = re.compile(r"{%-?\s*block\s+(\w+)")
ENDBLOCK = re.compile(r"{%-?\s*endblock")
URL_FOR = re.compile(r"url_for\(\s*['\"](\w+)\.(\w+)['\"]")
BLUEPRINT = re.compile(r"Blueprint\(\s*['\"](\w+)['\"]")
BLUEPRINT_VAR = re.compile(r"(\w+)\s*(?::\s*\w+\s*)?=\s*Blueprint\(\s*['\"](\w+)['\"]")
REGISTER = re.compile(r"register_blueprint\(\s*(\w+)")
RENDER = re.compile(r"render_template\(\s*['\"]([^'\"]+)['\"]")
JINJA_LOAD = re.compile(r"{%-?\s*(?:extends|include)\s+['\"]([^'\"]+)['\"]")
TEMPLATES = "app/templates/"
CURRICULUM = "material/30days-curriculum"
BODY_STEP = re.compile(r"^\| Step (\d+) \| .* \| (\d+)分 \|$", re.M)
BODY_ALL = re.compile(r"全部で約 (\d+) 分")
BODY_HAND = re.compile(r"^\*\*合計時間\*\*: 約 (\d+) 分", re.M)
BODY_H1 = re.compile(r"^# Day (\d+): (.+)$", re.M)
TOC_ROW = re.compile(r"^\| \[Day (\d+)\]\([^)]*\) \| (.*?) \| .*? \| (\d+) 分 \| (なし|\d+ 分) \|$", re.M)

Finding = tuple[str, Any, str]


class BudgetError(Exception):
    """JSON が読めないか、必要な欄が無い。検査の前提が崩れているので数えない。"""


def nonblank(lines: list[str]) -> int:
    return sum(1 for line in lines if line.strip())


def read_lines(path: Path) -> list[str] | None:
    try:
        return path.read_text(encoding="utf-8").splitlines()
    except (FileNotFoundError, IsADirectoryError, UnicodeDecodeError):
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


def _as_list(v: Any) -> list[Any]:
    return v if isinstance(v, list) else [v]


def _range_list(rng: Any) -> list[tuple[int, int]] | None:
    """range は [開始, 終了] か、その並び。どちらでもなければ None。"""
    if isinstance(rng, list) and len(rng) == 2 and all(_count(x) for x in rng):
        return [(int(rng[0]), int(rng[1]))]
    if isinstance(rng, list) and rng and all(
        isinstance(r, list) and len(r) == 2 and all(_count(x) for x in r) for r in rng
    ):
        return [(int(r[0]), int(r[1])) for r in rng]
    return None


def entry_lines(path: Path, lines: list[str], f: dict[str, Any]) -> tuple[set[int] | None, str]:
    """unit・range が指す行番号の集合と、見出し用の文字列。見つからない指定があれば None。"""
    got: set[int] = set()
    labels: list[str] = []
    for unit in _as_list(f.get("unit")) if f.get("unit") is not None else []:
        span = unit_range(path, lines, str(unit))
        labels.append(f"unit {unit}")
        if span is None:
            return None, f"unit {unit}"
        got.update(range(span[0], span[1] + 1))
    if f.get("range") is not None:
        spans = _range_list(f["range"])
        label = f"range {f['range']}"
        labels.append(label)
        if spans is None or any(not (1 <= a <= b <= len(lines)) for a, b in spans):
            return None, label
        for a, b in spans:
            got.update(range(a, b + 1))
    return got, "・".join(labels)


def _count(v: Any) -> bool:
    # True は int の仲間なので、isinstance だけだと lines=True が 1 行として通る。
    return isinstance(v, int) and not isinstance(v, bool) and v >= 0


def load(path: Path) -> dict[str, Any]:
    try:
        budget = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as e:
        raise BudgetError(f"見つかりません: {path}") from e
    except json.JSONDecodeError as e:
        raise BudgetError(f"JSON として読めません: {path}: {e}") from e
    if not isinstance(budget, dict) or not isinstance(budget.get("days"), list):
        raise BudgetError(f"days の配列がありません: {path}")
    meta = budget.get("meta")
    if not isinstance(meta, dict):
        raise BudgetError("meta がありません")
    policy = meta.get("policy")
    if not isinstance(policy, dict) or any(k not in policy for k in POLICY_KEYS):
        raise BudgetError(f"meta.policy に {', '.join(POLICY_KEYS)} が要ります")
    overhead = meta.get("counting", {}).get("minutes_overhead")
    if not isinstance(overhead, dict) or not all(_count(overhead.get(k)) for k in OVERHEAD_KEYS):
        raise BudgetError(
            f"meta.counting.minutes_overhead に {', '.join(OVERHEAD_KEYS)}（0 以上の整数）が要ります"
        )
    totals = meta.get("totals")
    if not isinstance(totals, dict) or not all(_count(totals.get(k)) for k in TOTALS_KEYS):
        raise BudgetError(f"meta.totals に {', '.join(TOTALS_KEYS)}（0 以上の整数）が要ります")
    if not isinstance(budget.get("concepts"), dict):
        raise BudgetError("最上位の concepts（概念の一覧と前提）がありません")
    for cid, c in budget["concepts"].items():
        if not isinstance(c, dict) or c.get("level") not in LEVELS or not isinstance(c.get("prereq"), list):
            raise BudgetError(f"concepts の {cid} に level（{'/'.join(LEVELS)}）か prereq がありません")
    for d in budget["days"]:
        for key in ("day", "concepts", "files", "steps"):
            if key not in d:
                raise BudgetError(f"Day {d.get('day', '?')} に {key} がありません")
        if not _count(d["day"]):
            raise BudgetError(f"Day の番号が整数ではありません: {d['day']!r}")
        for f in d["files"]:
            if not isinstance(f.get("path"), str) or not _count(f.get("lines")):
                raise BudgetError(f"Day {d['day']} の files に path か lines（0 以上の整数）がありません")
        for s in d["steps"]:
            # minutes が欠けた Step を 0 分として数えると、見積もりが黙って減る。
            if not _count(s.get("minutes")):
                raise BudgetError(
                    f"Day {d['day']} の Step「{s.get('title', '?')}」に minutes（0 以上の整数）がありません"
                )
            if s.get("kind") is not None and s["kind"] not in STEP_KINDS:
                raise BudgetError(
                    f"Day {d['day']} の Step の kind は {'/'.join(STEP_KINDS)} のどれかです: {s['kind']}"
                )
    return budget


def limits_of(budget: dict[str, Any]) -> dict[str, int]:
    given = budget.get("limits") or budget.get("meta", {}).get("limits") or {}
    return {k: int(given.get(k, v)) for k, v in DEFAULT_LIMITS.items()}


def unique_paths(day: dict[str, Any]) -> list[str]:
    return list(dict.fromkeys(f["path"] for f in day["files"]))


def overhead_of(budget: dict[str, Any]) -> dict[str, int]:
    return dict(budget["meta"]["counting"]["minutes_overhead"])


def overhead_minutes(day: dict[str, Any], overhead: dict[str, int]) -> int:
    """写経のある Day に足す、説明を読む時間と詰まりの分。写経の無い Day（Python 入門・祝賀）は Step ごとの見積もりに含める。"""
    if not day["files"]:
        return 0
    others = len(day.get("early_use", [])) + len(day.get("use", []))
    return overhead["per_teach"] * len(day["concepts"]) + overhead["per_other"] * others + overhead["per_day"]


def day_values(day: dict[str, Any], overhead: dict[str, int] | None = None) -> dict[str, int]:
    extra = overhead_minutes(day, overhead) if overhead else 0
    return {
        "copy_lines": sum(f["lines"] for f in day["files"]),
        "concepts": len(day["concepts"]),
        "files": len(unique_paths(day)),
        "minutes": sum(int(s["minutes"]) for s in day["steps"]) + extra,
    }


# 受け入れ（accepted）を書いてよい超過の項目。見積もり分の係数は実測ではないので、測るまでの間だけ認める。
ACCEPTABLE_ITEMS = {"minutes"}


def accepted_over(budget: dict[str, Any]) -> tuple[set[tuple[int, str]], list[Finding]]:
    """over の中で受け入れ済みの (day, item) と、受け入れの書き方の誤りを返す。"""
    ok: set[tuple[int, str]] = set()
    out: list[Finding] = []
    for e in budget.get("over", []):
        acc = e.get("accepted")
        if acc is None:
            continue
        if e.get("item") not in ACCEPTABLE_ITEMS:
            out.append(
                (
                    "policy",
                    e.get("day"),
                    f"{e.get('item')} の超過は受け入れられません（accepted を書けるのは {', '.join(sorted(ACCEPTABLE_ITEMS))} だけ）",
                )
            )
            continue
        if not isinstance(acc, dict) or not str(acc.get("reason", "")).strip() or not str(acc.get("until", "")).strip():
            out.append(("policy", e.get("day"), "over の accepted に reason と until（いつ測り直すか）が要ります"))
            continue
        ok.add(_key(e))
    return ok, out


def compute_excess(budget: dict[str, Any], limits: dict[str, int]) -> list[dict[str, Any]]:
    """上限を超えた項目と、後の Day に教える概念を先に使う Day を並べる。"""
    taught: dict[str, int] = {}
    for d in budget["days"]:
        for c in d["concepts"]:
            taught.setdefault(c, d["day"])
    overhead = overhead_of(budget)
    out: list[dict[str, Any]] = []
    for d in budget["days"]:
        for item, value in day_values(d, overhead).items():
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


def check_over(budget: dict[str, Any], computed: list[dict[str, Any]]) -> list[Finding]:
    recorded = {_key(e): e for e in budget.get("over", [])}
    found = {_key(e): e for e in computed}
    out: list[Finding] = []
    for k, e in found.items():
        r = recorded.get(k)
        if r is None:
            out.append(
                (
                    "over-unrecorded",
                    e["day"],
                    f"{e['item']}={e['value']} の超過が over に書いてありません",
                )
            )
            continue
        if not _same_value(r.get("value"), e["value"]):
            out.append(
                (
                    "over-stale",
                    e["day"],
                    f"{e['item']}: over は {r.get('value')}、数え直すと {e['value']}",
                )
            )
        for field in ("limit", "excess"):
            if field in e and r.get(field) != e[field]:
                out.append(
                    (
                        "over-stale",
                        e["day"],
                        f"{e['item']}: over の {field} は {r.get(field)}、数え直すと {e[field]}",
                    )
                )
    for k, r in recorded.items():
        if k not in found:
            out.append(
                (
                    "over-stale",
                    r["day"],
                    f"{r['item']}: over にあるが、数え直すと超えていません",
                )
            )
    return out


def check_totals(budget: dict[str, Any]) -> list[Finding]:
    out: list[Finding] = []
    planned: dict[str, set[int]] = {}
    sums: dict[str, int] = {}
    overhead = overhead_of(budget)
    for d in budget["days"]:
        v = day_values(d, overhead)
        for field, item in (
            ("copy_lines", "copy_lines"),
            ("file_count", "files"),
            ("minutes_total", "minutes"),
        ):
            if field in d and d[field] != v[item]:
                out.append(
                    (
                        "total",
                        d["day"],
                        f"{field} は {d[field]}、files・steps の合計は {v[item]}",
                    )
                )
        if "minutes_overhead" in d and d["minutes_overhead"] != overhead_minutes(d, overhead):
            out.append(
                (
                    "total",
                    d["day"],
                    f"minutes_overhead は {d['minutes_overhead']}、数え直すと {overhead_minutes(d, overhead)}",
                )
            )
        for f in d["files"]:
            sums[f["path"]] = sums.get(f["path"], 0) + f["lines"]
            if f.get("file_lines_planned") is not None:
                planned.setdefault(f["path"], set()).add(f["file_lines_planned"])
    for p, vals in sorted(planned.items()):
        if len(vals) > 1:
            out.append(
                (
                    "total",
                    None,
                    f"{p}: file_lines_planned が行ごとに違います {sorted(vals)}",
                )
            )
        elif sums[p] != next(iter(vals)):
            out.append(
                (
                    "total",
                    None,
                    f"{p}: 日ごとの lines の合計 {sums[p]} と file_lines_planned {next(iter(vals))} が違います",
                )
            )
    planned_total = sum(sums.values())
    if budget["meta"]["totals"]["nonblank_planned"] != planned_total:
        out.append(
            (
                "total",
                None,
                f"meta.totals.nonblank_planned は {budget['meta']['totals']['nonblank_planned']}、"
                f"days の lines の合計は {planned_total}",
            )
        )
    return out


def check_shape(budget: dict[str, Any]) -> list[Finding]:
    """meta.shape の数を days から数え直して比べる（手書きの合計がずれていないか見る）。"""
    shape = budget.get("meta", {}).get("shape")
    if not isinstance(shape, dict):
        return []
    out: list[Finding] = []
    overhead = overhead_of(budget)
    celebration = budget.get("meta", {}).get("policy", {}).get("celebration_day")
    coding = [d for d in budget["days"] if d["files"]]
    no_code = [d["day"] for d in budget["days"] if not d["files"] and d["day"] != celebration]
    per_day = limits_of(budget)["minutes"]
    minutes_each = {d["day"]: day_values(d, overhead)["minutes"] for d in coding}
    computed: dict[str, Any] = {
        "no_code_days": no_code,
        "lines_total": sum(day_values(d, overhead)["copy_lines"] for d in coding),
        "minutes_needed": sum(minutes_each.values()),
        "minutes_capacity": len(coding) * per_day,
        "minutes_over_total": sum(max(0, m - per_day) for m in minutes_each.values()),
        "minutes_left_on_other_days": sum(max(0, per_day - m) for m in minutes_each.values()),
        "concepts_on_coding_days": sum(len(d.get("concepts", [])) for d in coding),
    }
    if coding:
        computed["lines_per_coding_day"] = round(computed["lines_total"] / len(coding), 1)
    for key, want in computed.items():
        got = shape.get(key)
        if got is None:
            continue
        if not _same_value(got, want):
            out.append(("shape", None, f"meta.shape.{key} は {got}、days から数え直すと {want}"))
    return out


# --- 概念・決まり・Step ---------------------------------------------------------


def taught_day(budget: dict[str, Any], cid: str) -> int | None:
    for d in budget["days"]:
        if cid in d["concepts"]:
            return int(d["day"])
    return None


def check_concepts(budget: dict[str, Any]) -> list[Finding]:
    reg: dict[str, dict[str, Any]] = budget["concepts"]
    out: list[Finding] = []
    for cid, c in reg.items():
        for p in c["prereq"]:
            if p not in reg:
                out.append(("concept", None, f"{cid} の前提 {p} が concepts にありません"))

    field_level = {
        "concepts": "teach",
        "use": "use",
        "prework": "prework",
        "early_use": "teach",
    }
    placed: dict[str, list[tuple[str, int]]] = {}
    for d in budget["days"]:
        for field, level in field_level.items():
            for cid in d.get(field, []):
                if cid not in reg:
                    out.append(
                        (
                            "concept",
                            d["day"],
                            f"{field} の {cid} が concepts にありません",
                        )
                    )
                    continue
                if reg[cid]["level"] != level:
                    out.append(
                        (
                            "concept",
                            d["day"],
                            f"{cid} は {reg[cid]['level']} なのに {field} に置いてあります",
                        )
                    )
                if field != "early_use":
                    placed.setdefault(cid, []).append((field, int(d["day"])))
    for cid, c in reg.items():
        where = placed.get(cid, [])
        lv = c["level"]
        if c.get("dropped_by"):
            if where:
                out.append(
                    (
                        "concept",
                        None,
                        f"{cid} は {c['dropped_by']} で消える概念なのに Day に置いてあります",
                    )
                )
            continue
        if lv in ("teach", "prework") and len(where) != 1:
            days = [w[1] for w in where]
            out.append(
                (
                    "concept",
                    None,
                    f"{cid}（{lv}）はちょうど1回置きます（今は Day {days or 'なし'}）",
                )
            )
        elif lv == "use" and not where:
            out.append(
                (
                    "concept",
                    None,
                    f"{cid}（use）をどの Day で説明するかが use に書いてありません",
                )
            )
        elif lv == "backstage" and where:
            out.append(
                (
                    "concept",
                    None,
                    f"{cid} は backstage（教材に載せない）なのに Day に置いてあります",
                )
            )

    # 前提の順番。使う時点で前提が手に入っているか。
    available: set[str] = set()
    for d in sorted(budget["days"], key=lambda x: x["day"]):
        today = set(d.get("prework", [])) | set(d.get("use", [])) | set(d.get("early_use", []))
        have = available | today
        for i, cid in enumerate(d["concepts"]):
            for p in reg.get(cid, {}).get("prereq", []):
                if p not in have and p not in d["concepts"][:i]:
                    later = taught_day(budget, p)
                    when = f"Day {later} で教える" if later is not None else "teach としてはどの Day にも無い"
                    out.append(
                        (
                            "prereq",
                            d["day"],
                            f"{cid} の前提 {p} が使う時点で手に入っていません（{when}。先に使うなら early_use に書く）",
                        )
                    )
        end = have | set(d["concepts"])
        for cid in d.get("use", []):
            for p in reg.get(cid, {}).get("prereq", []):
                if p not in end:
                    out.append(
                        (
                            "prereq",
                            d["day"],
                            f"use の {cid} の前提 {p} がこの Day までにありません",
                        )
                    )
        available = end
    return out


def check_policy(budget: dict[str, Any]) -> list[Finding]:
    policy = budget["meta"]["policy"]
    out: list[Finding] = []
    nums = [int(d["day"]) for d in budget["days"]]
    if sorted(nums) != list(range(1, len(nums) + 1)):
        out.append(("policy", None, f"Day の番号が 1 から重ならずに続いていません: {nums}"))
    cel = int(policy["celebration_day"])
    cday = next((d for d in budget["days"] if d["day"] == cel), None)
    if cday is None:
        out.append(("policy", cel, "祝賀の Day がありません"))
    else:
        if nums and cel != max(nums):
            out.append(("policy", cel, f"祝賀の Day の後ろに Day {max(nums)} があります"))
        # v0.2 計画 §3.2: Day30 の着せ替えで「CSS の変数」だけは教える（機能・ファイルは足さない）
        allowed = set(policy.get("celebration_concepts_allowed", []))
        for field in ("features", "concepts", "early_use", "use", "files"):
            got = [c for c in cday.get(field, []) if not (field == "concepts" and c in allowed)]
            if got:
                out.append(
                    (
                        "policy",
                        cel,
                        f"祝賀の Day に {field} があります（新機能を入れない）: {got}",
                    )
                )
    out += check_learner_branch(budget, policy)
    for cid in policy["required_concepts"]:
        t = taught_day(budget, cid)
        if t is None:
            out.append(("policy", None, f"必須の概念 {cid} がどの Day にも教えてありません"))
        elif t >= cel:
            out.append(("policy", t, f"必須の概念 {cid} が祝賀の Day 以降にあります"))
    return out


BRANCH_LINE = re.compile(r"^\s*branch:\s*(\S+)\s*$")


def check_learner_branch(budget: dict[str, Any], policy: dict[str, Any]) -> list[Finding]:
    """読者のリポジトリの枝（learner_branch）が render.yaml と Git の Step にそろっているか。

    作業ツリーの render.yaml は本体の枝（develop）を指すことがあるので、読者が打つ行は learner_lines で差し替える。
    learner_lines の行番号が実ファイルの branch: 行と合うかは check_sync が実ファイルで見る。
    """
    branch = policy.get("learner_branch")
    if not branch:
        return []
    out: list[Finding] = []
    for d in budget["days"]:
        for f in d["files"]:
            if not f["path"].endswith("render.yaml"):
                continue
            ll = f.get("learner_lines") or {}
            typed = [x for v in ll.values() if not isinstance(v, dict) for x in str(v).split("\n")]
            wanted = [x for x in typed if (m := BRANCH_LINE.match(x)) and m.group(1) == branch]
            if not wanted:
                out.append(
                    (
                        "learner",
                        d["day"],
                        f"{f['path']}: 読者が打つ branch: が {branch} になっていません（learner_lines に branch: {branch} の行が要ります）",
                    )
                )
    push_days = [int(d["day"]) for d in budget["days"] if any(st.get("kind") == "push" for st in d.get("steps", []))]
    if push_days:
        first_push = min(push_days)
        marks = (f"-b {branch}", f"-M {branch}")
        found = any(
            m in str(st.get("title", ""))
            for d in budget["days"]
            if int(d["day"]) <= first_push
            for st in d.get("steps", [])
            for m in marks
        )
        if not found:
            out.append(
                (
                    "learner",
                    first_push,
                    f"最初の push（Day {first_push}）までの Step に git init -b {branch} か git branch -M {branch} がありません",
                )
            )
    return out


def _is_model(path: str, glob: str) -> bool:
    return fnmatch.fnmatchcase(path, glob) and not path.endswith("__init__.py")


def check_steps(budget: dict[str, Any]) -> list[Finding]:
    policy = budget["meta"]["policy"]
    out: list[Finding] = []
    kinds = {d["day"]: {s.get("kind") for s in d["steps"]} for d in budget["days"]}

    mday = taught_day(budget, policy["migrate_concept"])
    for d in budget["days"]:
        schema = False
        for f in d["files"]:
            if not _is_model(f["path"], policy["models_glob"]):
                continue
            if f.get("mode") == "whole":
                schema = True
            elif "schema" not in f:
                out.append(
                    (
                        "migrate",
                        d["day"],
                        f"{f['path']}: 既存モデルへのアンカーに schema（表が変わるか）がありません",
                    )
                )
            elif f["schema"]:
                schema = True
        need = mday is not None and (d["day"] == mday or (schema and d["day"] > mday))
        if need and "migrate" not in kinds[d["day"]]:
            out.append(
                (
                    "migrate",
                    d["day"],
                    "モデルの表が変わるのに flask db migrate・upgrade の Step（kind: migrate）がありません",
                )
            )

    for concept, want, ok in (
        (policy["commit_from_concept"], "commit", {"commit", "push"}),
        (policy["push_from_concept"], "push", {"push"}),
    ):
        start = taught_day(budget, concept)
        if start is None:
            continue
        for d in budget["days"]:
            if d["day"] < start or (d["day"] > start and not d["files"]):
                continue
            if not (kinds[d["day"]] & ok):
                out.append(
                    (
                        "git",
                        d["day"],
                        f"{concept} を教えた後なのに {want} の Step（kind: {want}）がありません",
                    )
                )
    return out


# --- 作業ツリーとの突き合わせ ---------------------------------------------------


def distributed_patterns(budget: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    """distributed の path を1つずつに分ける。

    「migrations/env.py・alembic.ini」のように2つ目以降がディレクトリを省いていたら、1つ目の
    ディレクトリを補う。補わないと alembic.ini がルート直下のファイルとして読まれ、どこにも当たらない。
    """
    out = []
    for e in budget.get("distributed", []):
        raw = e.get("path", "")
        parts = [str(p).strip() for p in raw] if isinstance(raw, list) else str(raw).split(PATH_SEP)
        parts = [p.strip() for p in parts if p.strip()]
        prefix = parts[0].rsplit("/", 1)[0] + "/" if parts and "/" in parts[0].rstrip("/") else ""
        for i, part in enumerate(parts):
            if i > 0 and prefix and "/" not in part:
                part = prefix + part
            out.append((part, e))
    return out


def match_distributed(path: str, patterns: list[tuple[str, dict[str, Any]]]) -> dict[str, Any] | None:
    for pat, e in patterns:
        if path == pat or fnmatch.fnmatchcase(path, pat):
            return e
        if pat.endswith("/") and path.startswith(pat):
            return e
    return None


def _learner_lines_sync(d: dict[str, Any], p: str, lines: list[str], f: dict[str, Any]) -> list[Finding]:
    """learner_lines の各行が実ファイルの空でない行を指し、キー（: の前）が同じか（複数行の値は1行目で比べる）。"""
    out: list[Finding] = []
    for k, v in (f.get("learner_lines") or {}).items():
        no = int(k)
        if not (1 <= no <= len(lines)) or not lines[no - 1].strip():
            out.append(("sync", d["day"], f"{p}: learner_lines の {no} 行目が実ファイルの空でない行ではありません"))
        elif isinstance(v, dict):
            # 読者の版から外す行は、外すつもりの行（drop）を書かせて照らす。行番号だけだと本体の行がずれたときに別の行が黙って消える
            if set(v) != {"drop"} or lines[no - 1] != v["drop"]:
                out.append(("sync", d["day"], f"{p}:{no} は {lines[no - 1].strip()!r}。learner_lines の外す行 {v!r} と違います"))
        elif lines[no - 1].split(":", 1)[0] != str(v).split("\n", 1)[0].split(":", 1)[0]:
            out.append(("sync", d["day"], f"{p}:{no} は {lines[no - 1].strip()!r}。learner_lines の {str(v).strip()!r} と項目が違います"))
    return out


def learner_map(budget: dict[str, Any], path: str) -> dict[int, list[str]]:
    """読者の版で差し替える行: {本体の行番号: 読者が打つ行の並び}。

    learner_lines の値は読者が打つ1行。改行を含めればその行を複数行にし（本体に無い行を読者の版にだけ足す）、
    {"drop": 本体の行} ならその行を読者の版から外す。本体の render.yaml は作者の Render（develop・有料の plan・
    /health のある完成品）に向き、読者は Day24 の時点の main・無料の plan で初回デプロイするので、同じファイルでも行が違う。
    """
    out: dict[int, list[str]] = {}
    for d in budget.get("days", []):
        for f in d.get("files", []):
            if f["path"] != path:
                continue
            for k, v in (f.get("learner_lines") or {}).items():
                out[int(k)] = [] if isinstance(v, dict) else str(v).split("\n")
    return out


def learner_text(budget: dict[str, Any], repo: Path, path: str) -> str | None:
    """作業ツリーのファイルに learner_lines を当てた読者の版（learner_lines が無ければ作業ツリーのまま）。"""
    try:
        # read_text は \r\n を \n にするので、1バイトの違いを比べる呼び出し元のためにバイトから読む
        text = (repo / path).read_bytes().decode("utf-8")
    except (FileNotFoundError, IsADirectoryError, UnicodeDecodeError):
        return None
    m = learner_map(budget, path)
    if not m:
        return text
    out: list[str] = []
    for i, line in enumerate(text.split("\n"), 1):
        out += m.get(i, [line])
    return "\n".join(out)


def check_sync(budget: dict[str, Any], repo: Path) -> tuple[list[Finding], int]:
    """files の行数を作業ツリーの実ファイルと比べる。2つ目の値は範囲指定の無いアンカーの数。"""
    out: list[Finding] = []
    patterns = distributed_patterns(budget)
    sums: dict[str, int] = {}
    now: dict[str, set[Any]] = {}
    claimed: dict[str, dict[int, int]] = {}
    no_range = 0
    multi: dict[str, int] = {}
    for d in budget["days"]:
        for p in {f["path"] for f in d["files"]}:
            multi[p] = multi.get(p, 0) + 1
    for d in budget["days"]:
        for f in d["files"]:
            p = f["path"]
            sums[p] = sums.get(p, 0) + f["lines"]
            if "file_lines_now" in f:
                now.setdefault(p, set()).add(f["file_lines_now"])
            if f.get("learner_lines"):
                out += _learner_lines_sync(d, p, read_lines(repo / p) or [], f)
            if f.get("unit") is None and f.get("range") is None:
                if f.get("mode") == "anchor" or multi.get(p, 0) > 1:
                    no_range += 1
                    out.append(
                        (
                            "range",
                            d["day"],
                            f"{p}: unit も range もありません（anchor か、2つ以上の Day に出るファイル）。"
                            "Day の間で行を付け替えても合計だけでは見つけられません",
                        )
                    )
                continue
            lines = read_lines(repo / p)
            if lines is None:
                continue
            got, label = entry_lines(repo / p, lines, f)
            if got is None:
                out.append(("sync", d["day"], f"{p}: {label} が実ファイルに見つかりません"))
                continue
            got = {i for i in got if lines[i - 1].strip()}
            for i in sorted(got & claimed.get(p, {}).keys())[:1]:
                out.append(
                    (
                        "sync",
                        d["day"],
                        f"{p}:{i} は Day {claimed[p][i]} も書いています（同じ行を2回数えている）",
                    )
                )
            for i in got:
                claimed.setdefault(p, {}).setdefault(i, int(d["day"]))
            actual = len(got)
            if actual != f["lines"]:
                out.append(
                    (
                        "sync",
                        d["day"],
                        f"{p}: {label} は実ファイルで {actual} 行、lines は {f['lines']}",
                    )
                )
    for p, total in sorted(sums.items()):
        lines = read_lines(repo / p)
        if lines is None:
            out.append(
                (
                    "sync",
                    None,
                    f"{p}: app/ に実ファイルがありません（lines の合計 {total}）",
                )
            )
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
                out.append(
                    (
                        "sync",
                        None,
                        f"{p}: file_lines_now は {v}、実ファイルは {actual} 行",
                    )
                )
    return out, no_range


def tree_files(repo: Path) -> list[str]:
    """作業ツリーのファイルを相対パスで返す（キャッシュと仮想環境は除く）。"""
    found: list[str] = []
    for p in repo.rglob("*"):
        rel = p.relative_to(repo)
        if any(part in SKIP_DIRS for part in rel.parts) or not p.is_file() or p.suffix == ".pyc":
            continue
        found.append(rel.as_posix())
    return sorted(found)


def in_scope(path: str, scope: list[str]) -> bool:
    for pat in scope:
        if pat.endswith("/**"):
            if path.startswith(pat[:-2]):
                return True
        elif "/" not in pat:
            if "/" not in path and fnmatch.fnmatchcase(path, pat):
                return True
        elif fnmatch.fnmatchcase(path, pat):
            return True
    return False


def scope_files(budget: dict[str, Any], repo: Path) -> list[str]:
    scope = [str(s) for s in budget["meta"]["policy"]["assign_scope"]]
    return [p for p in tree_files(repo) if in_scope(p, scope)]


def check_assign(budget: dict[str, Any], repo: Path) -> list[Finding]:
    out: list[Finding] = []
    patterns = distributed_patterns(budget)
    typed = {f["path"] for d in budget["days"] for f in d["files"]}
    for p in scope_files(budget, repo):
        if p not in typed and match_distributed(p, patterns) is None:
            out.append(
                (
                    "assign",
                    None,
                    f"{p}: 写経（days）にも配布（distributed）にも入っていません",
                )
            )
    for p in sorted(typed):
        dist = match_distributed(p, patterns)
        if dist is not None and dist.get("typed_lines") is None:
            out.append(
                (
                    "dual",
                    None,
                    f"{p}: distributed と days の両方に入っています（{dist.get('path')}）",
                )
            )
    return out


def check_totals_now(budget: dict[str, Any], repo: Path) -> list[Finding]:
    """meta.totals の now を数え直す。写経に入れたファイル（骨組み配布は全体）と、
    まだどこにも割り当てていない assign_scope のファイル（ルート直下の .py や app/static/ も含む。
    文字として読めないものは数えない）の合計。"""
    patterns = distributed_patterns(budget)
    typed = {f["path"] for d in budget["days"] for f in d["files"]}
    pending = {
        p for p in scope_files(budget, repo) if p not in typed and match_distributed(p, patterns) is None
    }
    nb = ph = 0
    for p in sorted(typed | pending):
        lines = read_lines(repo / p)
        if lines is None:
            continue
        nb += nonblank(lines)
        ph += len(lines)
    out: list[Finding] = []
    t = budget["meta"]["totals"]
    for key, val in (("nonblank_now", nb), ("physical_now", ph)):
        if t[key] != val:
            out.append(
                (
                    "totals-now",
                    None,
                    f"meta.totals.{key} は {t[key]}、作業ツリーで数え直すと {val}",
                )
            )
    return out


def first_days(budget: dict[str, Any]) -> tuple[dict[str, int], dict[str, int]]:
    first: dict[str, int] = {}
    last: dict[str, int] = {}
    for d in budget["days"]:
        for f in d["files"]:
            first.setdefault(f["path"], int(d["day"]))
            last[f["path"]] = max(last.get(f["path"], 0), int(d["day"]))
    return first, last


def check_endpoints(budget: dict[str, Any], repo: Path) -> list[Finding]:
    patterns = distributed_patterns(budget)
    first, last = first_days(budget)
    bp_day: dict[str, int] = {}
    for p in first:
        if p.endswith(".py"):
            for m in BLUEPRINT.finditer("\n".join(read_lines(repo / p) or [])):
                bp_day.setdefault(m.group(1), first[p])
    candidates = set(first) | {
        p for p in scope_files(budget, repo) if match_distributed(p, patterns) is not None
    }
    out: list[Finding] = []
    for p in sorted(candidates):
        lines = read_lines(repo / p)
        if lines is None:
            continue
        dist = match_distributed(p, patterns) if p not in last else None
        # 配布物は Day0 から手元にあるが、画面に出るのはそれを使う Day から（used_from_day）。
        written = last.get(p, int((dist or {}).get("used_from_day") or 0))
        for no, line in enumerate(lines, 1):
            for m in URL_FOR.finditer(line):
                bp = m.group(1)
                if bp in bp_day and bp_day[bp] > written:
                    when = f"Day {written} " if written else "配布（Day0）"
                    out.append(
                        (
                            "endpoint",
                            written or None,
                            f"{p}:{no}: url_for('{bp}.{m.group(2)}') は Day {bp_day[bp]} に作る Blueprint。"
                            f"{when}から Day {bp_day[bp] - 1} まで BuildError になります",
                        )
                    )
    return out


def line_owner(budget: dict[str, Any], repo: Path) -> tuple[dict[str, dict[int, int]], dict[str, int]]:
    """写経のファイルの {行番号: 書く Day} と、ファイルの最初の Day を返す。

    unit・range の無い項目はファイル全体をその Day にする。配布の骨組み（typed_lines を持つ配布物）の、
    どの Day も書かない行は Day 0（最初から手元にある）。check_day_trees.py もこれでツリーを組む。
    """
    owner: dict[str, dict[int, int]] = {}
    first: dict[str, int] = {}
    patterns = distributed_patterns(budget)
    for d in budget["days"]:
        for f in d["files"]:
            p = f["path"]
            first.setdefault(p, int(d["day"]))
            lines = read_lines(repo / p)
            if lines is None:
                continue
            if f.get("unit") is None and f.get("range") is None:
                got: set[int] | None = set(range(1, len(lines) + 1))
            else:
                got, _ = entry_lines(repo / p, lines, f)
            for i in got or set():
                owner.setdefault(p, {}).setdefault(i, int(d["day"]))
    for p, own in owner.items():
        dist = match_distributed(p, patterns)
        if dist is not None and dist.get("typed_lines") is not None:
            first[p] = 0
            for i, line in enumerate(read_lines(repo / p) or [], 1):
                if line.strip():
                    own.setdefault(i, 0)
    return owner, first


def _module_file(mod: str, repo: Path) -> str | None:
    base = mod.replace(".", "/")
    for cand in (f"{base}.py", f"{base}/__init__.py"):
        if (repo / cand).is_file():
            return cand
    return None


def _definitions(src: str) -> dict[str, int]:
    """モジュールの一番外側で定義する名前と、その行（デコレータ付きは def の行）。"""
    out: dict[str, int] = {}
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return out
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.setdefault(node.name, node.lineno)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    out.setdefault(t.id, node.lineno)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            out.setdefault(node.target.id, node.lineno)
    return out


def check_forward(budget: dict[str, Any], repo: Path) -> list[Finding]:
    owner, first = line_owner(budget, repo)
    out: list[Finding] = []
    defs: dict[str, dict[str, int]] = {}
    bp_module: dict[str, str] = {}
    bp_var: dict[str, str] = {}
    for p in owner:
        if p.endswith(".py"):
            src = "\n".join(read_lines(repo / p) or [])
            defs[p] = _definitions(src)
            for m in BLUEPRINT_VAR.finditer(src):
                bp_module[m.group(2)] = p
                bp_var[m.group(2)] = m.group(1)
    registered: dict[str, int] = {}
    for p, own in owner.items():
        if p.endswith(".py"):
            for no, line in enumerate(read_lines(repo / p) or [], 1):
                for m in REGISTER.finditer(line):
                    registered.setdefault(m.group(1), own.get(no, first[p]))

    def report(p: str, no: int, at: int, what: str, when: int) -> None:
        if when > at:
            out.append(
                (
                    "forward",
                    at or None,
                    f"{p}:{no}（Day {at}）が {what}（Day {when}）を指しています。"
                    f"Day {at}〜{when - 1} は起動しないか、画面が 500 になります",
                )
            )

    def template_day(name: str) -> int | None:
        return first.get(TEMPLATES + name)

    for p, own in sorted(owner.items()):
        lines = read_lines(repo / p) or []
        if p.endswith(".py"):
            try:
                tree = ast.parse("\n".join(lines))
            except SyntaxError:
                continue
            for node in ast.walk(tree):
                if not (isinstance(node, ast.ImportFrom) and node.module and node.module.split(".")[0] == "app"):
                    continue
                at = own.get(node.lineno, first[p])
                mfile = _module_file(node.module, repo)
                for alias in node.names:
                    sub = _module_file(f"{node.module}.{alias.name}", repo)
                    if sub is not None and sub in first:
                        report(p, node.lineno, at, f"モジュール {node.module}.{alias.name}", first[sub])
                    elif mfile is not None and mfile in owner and alias.name in defs.get(mfile, {}):
                        dline = defs[mfile][alias.name]
                        report(p, node.lineno, at, f"{node.module}.{alias.name}", owner[mfile].get(dline, first[mfile]))
        # black が url_for( の後で改行することがあるので、ファイル全体で探して行番号に戻す
        text = "\n".join(lines)
        starts = [0]
        for line in lines:
            starts.append(starts[-1] + len(line) + 1)

        def where(offset: int) -> tuple[int, int | None]:
            no = bisect.bisect_right(starts, offset)
            at = own.get(no)
            if at == 0 and not p.endswith(".py"):
                at = None  # 配布の骨組みの行は、Blueprint 単位の endpoint の検査が見る
            return no, at

        for m in URL_FOR.finditer(text):
            no, at = where(m.start())
            bp, view = m.group(1), m.group(2)
            mod = bp_module.get(bp)
            if at is None or mod is None:
                continue
            vline = defs.get(mod, {}).get(view)
            if vline is not None:
                report(p, no, at, f"ビュー {bp}.{view}", owner[mod].get(vline, first[mod]))
            if bp_var.get(bp) in registered:
                report(p, no, at, f"Blueprint {bp} の登録", registered[bp_var[bp]])
        for rx in (RENDER, JINJA_LOAD):
            for m in rx.finditer(text):
                no, at = where(m.start())
                tday = template_day(m.group(1))
                if at is not None and tday is not None:
                    report(p, no, at, f"テンプレート {m.group(1)}", tday)
    return out


# --- テスト ---------------------------------------------------------------------


def _day_mark(node: ast.expr) -> int | None:
    """pytest.mark.day(N) なら N を返す。リストなら中から探す。"""
    if isinstance(node, (ast.List, ast.Tuple)):
        for e in node.elts:
            n = _day_mark(e)
            if n is not None:
                return n
        return None
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "day"
        and node.args
        and isinstance(node.args[0], ast.Constant)
        and isinstance(node.args[0].value, int)
    ):
        return int(node.args[0].value)
    return None


def _decorated_day(
    node: ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef,
) -> int | None:
    for dec in node.decorator_list:
        n = _day_mark(dec)
        if n is not None:
            return n
    return None


def collect_tests(repo: Path) -> tuple[dict[str, int | None], dict[str, list[str]]]:
    """tests/ のテスト ID と、一番近い day マーカーを返す。2つ目は各ファイルの先頭の app の import。"""
    tests: dict[str, int | None] = {}
    imports: dict[str, list[str]] = {}
    root = repo / "tests"
    if not root.is_dir():
        return tests, imports
    for path in sorted(root.rglob("*.py")):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        rel = path.relative_to(repo).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"))
        mods: list[str] = []
        module_day: int | None = None
        for node in tree.body:
            if isinstance(node, ast.ImportFrom) and node.module and node.module.split(".")[0] == "app":
                mods.append(node.module)
            elif isinstance(node, ast.Import):
                mods += [a.name for a in node.names if a.name.split(".")[0] == "app"]
            elif isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == "pytestmark" for t in node.targets
            ):
                module_day = _day_mark(node.value)
        imports[rel] = mods
        name = path.name
        if not (name.startswith("test_") or name.endswith("_test.py")):
            continue
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
                tests[f"{rel}::{node.name}"] = _decorated_day(node) or module_day
            elif isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
                cls_day = _decorated_day(node) or module_day
                for sub in node.body:
                    if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)) and sub.name.startswith(
                        "test"
                    ):
                        tests[f"{rel}::{node.name}::{sub.name}"] = _decorated_day(sub) or cls_day
    return tests, imports


def module_path(mod: str, repo: Path) -> str:
    base = mod.replace(".", "/")
    return f"{base}/__init__.py" if (repo / base).is_dir() else f"{base}.py"


def check_tests(budget: dict[str, Any], repo: Path) -> list[Finding]:
    tests, imports = collect_tests(repo)
    out: list[Finding] = []
    assigned: dict[str, int] = {}
    for d in budget["days"]:
        for tid in d.get("test_markers", []):
            if tid in assigned:
                out.append(("tests", d["day"], f"{tid} は Day {assigned[tid]} にもあります"))
                continue
            assigned[tid] = int(d["day"])
            if tid not in tests:
                out.append(("tests", d["day"], f"{tid} が tests/ にありません"))
    for tid in sorted(tests):
        if tid not in assigned:
            out.append(("tests", None, f"{tid} がどの Day の test_markers にも入っていません"))
    for tid, day in sorted(assigned.items()):
        if tid in tests and tests[tid] != day:
            out.append(
                (
                    "marker",
                    day,
                    f"{tid}: tests/ のマーカーは day({tests[tid]})、日割りは Day {day}",
                )
            )

    patterns = distributed_patterns(budget)
    first, _ = first_days(budget)
    for rel, mods in sorted(imports.items()):
        if rel.endswith("conftest.py"):
            scope_dir = rel.rsplit("/", 1)[0] + "/"
            days = [d for t, d in assigned.items() if t.startswith(scope_dir)]
        else:
            days = [d for t, d in assigned.items() if t.startswith(rel + "::")]
        if not days:
            continue
        earliest = min(days)
        for mod in mods:
            mp = module_path(mod, repo)
            mday = 0 if match_distributed(mp, patterns) is not None else first.get(mp)
            if mday is not None and mday > earliest:
                out.append(
                    (
                        "test-import",
                        earliest,
                        f"{rel}: 先頭で {mod}（Day {mday} に書く）を import するので、Day {earliest} の時点で収集できません",
                    )
                )
    return out


def read_body(repo: Path, day: int) -> dict[str, Any] | None:
    """Day の本文から、Step の表の分・全部で約・合計時間・見出しを読む。本文が無ければ None。"""
    found = sorted((repo / CURRICULUM).glob(f"day{day:02d}_*.md"))
    if not found:
        return None
    text = found[0].read_text(encoding="utf-8")
    h1 = BODY_H1.search(text)
    whole = BODY_ALL.search(text)
    hand = BODY_HAND.search(text)
    return {
        "file": found[0].name,
        "steps": [int(m.group(2)) for m in BODY_STEP.finditer(text)],
        "all": int(whole.group(1)) if whole else None,
        "hand": int(hand.group(1)) if hand else None,
        "title": h1.group(2) if h1 and int(h1.group(1)) == day else None,
    }


def check_body(budget: dict[str, Any], repo: Path) -> list[Finding]:
    """日割りの分と付録の目次が、学習者の読む本文の数と同じか（本文の無いチェックアウトでは見ない）。"""
    out: list[Finding] = []
    bodies: dict[int, dict[str, Any]] = {}
    missing: list[int] = []
    for d in budget["days"]:
        b = read_body(repo, d["day"])
        if b is None:
            missing.append(d["day"])
            continue
        bodies[d["day"]] = b
        want = [int(s["minutes"]) for s in d["steps"]]
        if b["steps"] != want:
            out.append(("body", d["day"], f"{b['file']} の Step の表の分 {b['steps']} が steps の minutes {want} と違います"))
        total = b["all"] if b["all"] is not None else b["hand"]
        label = "全部で約" if b["all"] is not None else "合計時間"
        if total is None:
            out.append(("body", d["day"], f"{b['file']} に「全部で約 N 分」も「**合計時間**: 約 N 分」もありません"))
        elif total != d.get("minutes_total"):
            out.append(("body", d["day"], f"{b['file']} の{label} {total} 分が minutes_total {d.get('minutes_total')} と違います"))
    if bodies:
        for day in missing:
            out.append(("body", day, f"本文 day{day:02d}_*.md が見つかりません（ほかの Day の本文はあります）"))
    tocs = sorted((repo / CURRICULUM).glob("appendix_01_*.md"))
    if not tocs or not bodies:
        return out
    seen: set[int] = set()
    for m in TOC_ROW.finditer(tocs[0].read_text(encoding="utf-8")):
        day = int(m.group(1))
        seen.add(day)
        b = bodies.get(day)
        if b is None:
            continue
        whole = None if m.group(4) == "なし" else int(m.group(4)[:-2])
        if m.group(2) != b["title"]:
            out.append(("body", day, f"目次の題「{m.group(2)}」が本文の見出し「{b['title']}」と違います"))
        if int(m.group(3)) != b["hand"]:
            out.append(("body", day, f"目次の手を動かす時間 {m.group(3)} 分が本文の合計時間 {b['hand']} 分と違います"))
        if whole != b["all"]:
            out.append(("body", day, f"目次の全部の目安 {m.group(4)} が本文の全部で約 {b['all']} 分と違います"))
    for day in sorted(set(bodies) - seen):
        out.append(("body", day, f"付録 {tocs[0].name} の目次にこの Day の行がありません"))
    return out


def run(budget_path: Path, repo: Path) -> tuple[list[dict[str, Any]], list[Finding], dict[str, Any]]:
    budget = load(budget_path)
    limits = limits_of(budget)
    excess = compute_excess(budget, limits)
    accepted, findings = accepted_over(budget)
    approved = {_key(e) for e in budget.get("over", []) if isinstance(e.get("accepted"), dict) and e["accepted"].get("approved") is True}
    notes: list[str] = []
    for e in excess:
        if e["item"] == "early_use":
            msg = f"後の Day に教える概念を先に使う: {', '.join(e['value'])}"
        else:
            msg = f"{LIMIT_LABEL[e['item']]} {e['value']} が上限 {e['limit']} を {e['excess']} 超えています"
        if _key(e) in accepted:
            notes.append(f"Day {e['day']}: {msg}{'' if _key(e) in approved else '（ユーザー未了承）'}")
            continue
        findings.append(("over", e["day"], msg))
    findings += check_over(budget, excess)
    findings += check_totals(budget)
    findings += check_shape(budget)
    findings += check_concepts(budget)
    findings += check_policy(budget)
    findings += check_steps(budget)
    sync, no_range = check_sync(budget, repo)
    findings += sync
    findings += check_assign(budget, repo)
    findings += check_totals_now(budget, repo)
    findings += check_tests(budget, repo)
    findings += check_endpoints(budget, repo)
    findings += check_forward(budget, repo)
    findings += check_body(budget, repo)
    return excess, findings, {"budget": budget, "limits": limits, "no_range": no_range, "accepted": notes}


def print_days(budget: dict[str, Any], limits: dict[str, int], excess: list[dict[str, Any]]) -> None:
    over_items: dict[int, set[str]] = {}
    for e in excess:
        over_items.setdefault(e["day"], set()).add(e["item"])
    overhead = overhead_of(budget)
    print("Day | 写経 | 概念 | ファイル | 分 | 先に使う | 超過")
    for d in budget["days"]:
        v = day_values(d, overhead)
        cells = [f"{v[k]}{'*' if k in over_items.get(d['day'], set()) else ''}" for k in DEFAULT_LIMITS]
        marks = ", ".join(sorted(over_items.get(d["day"], set())))
        early = len(d.get("early_use", []))
        print(f"{d['day']:>3} | " + " | ".join(cells) + f" | {early} | {marks}")
    print(f"上限: {limits}（* が超過。分は Step の合計＋写経のある Day の説明と詰まりの分 {overhead}）")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("budget", nargs="?", default=str(DEFAULT_BUDGET))
    ap.add_argument("--repo", default=str(REPO), help="app/ を数えるリポジトリのルート")
    ap.add_argument(
        "--report",
        action="store_true",
        help="超過のある Day を一覧にする（over に書いた超過では落とさない）",
    )
    ap.add_argument(
        "--material",
        metavar="DIR",
        help="本文のコードブロックの行数を数える（Phase 4 で実装）",
    )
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
    if ctx["accepted"]:
        print(f"⚠️  受け入れ済みの超過 {len(ctx['accepted'])} 件（over の accepted。時間を実測したら外す）:")
        for line in ctx["accepted"]:
            print(f"    {line}")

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
        print(
            f"✅ check_day_budget --report: over の記録・合計・概念の順番・Step の抜けは一致（ゲートでは FATAL {len(findings)} 件）"
        )
        return 0
    if findings:
        print(f"❌ check_day_budget: FATAL {len(findings)} 件")
        return 1
    if ctx["accepted"]:
        pending = sum(1 for n in ctx["accepted"] if n.endswith("（ユーザー未了承）"))
        tail = f"。うち {pending} 件はユーザー未了承（決めてもらうまで仮置き）" if pending else ""
        print(
            f"✅ check_day_budget: 受け入れ済みの見積もり分の超過 {len(ctx['accepted'])} 件を除いて上限内で、app/・tests/ とも一致{tail}"
        )
        return 0
    print("✅ check_day_budget: 上限内で、app/・tests/ とも一致")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
