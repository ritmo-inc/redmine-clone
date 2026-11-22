#!/usr/bin/env python3
"""check_day_budget.py の退行テスト。

小さな app/ と日割りの JSON を一時ディレクトリに作り、1か所ずつ壊して、壊した所が
決まった種類の FATAL として出ることを見る。壊していない版がゲートを通ることも見る。
検査が何も拾わなくなっても緑のままになる形（陽性だけ・陰性だけ）を避けるためである。

ファイル単位の合計だけでは、Day の間で行を付け替えた誤り（合計は同じ）を見逃す。
unit・range の検査がそれを拾うことも、ここで固定する。
"""

from __future__ import annotations

import contextlib
import copy
import io
import json
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable

sys.path.insert(0, str(Path(__file__).parent))

import check_day_budget  # noqa: E402

APP_INIT = "from flask import Flask\n\n\ndef create_app():\n    app = Flask(__name__)\n    return app\n"
MAIN = (
    "import os\n\n\nclass View:\n    def get(self):\n        return os.sep\n\n\n"
    "@decorator\ndef index():\n    return 'ok'\n"
)
BASE = "<html>\n<body>\n{% block content %}\n<p>x</p>\n{% endblock %}\n</body>\n</html>\n"

TEST_X = "import pytest\n\nfrom app.routes.main import index\n\n\n@pytest.mark.day(1)\ndef test_a():\n    assert index\n"

FILES = {
    "app/__init__.py": APP_INIT,  # 空行を除いて4行
    "app/routes/main.py": MAIN,  # 空行を除いて7行
    "app/templates/base.html": BASE,  # 7行。block content は3行
    "app/seed.py": "x = 1\n",
    "app/templates/errors/404.html": "<p>404</p>\n",
    "app/__pycache__/junk.py": "x = 1\n",  # 数えない
    "app/static/style.css": "p {}\n",  # 配布（app/static/*）
    "tests/test_x.py": TEST_X,
    "README.md": "# x\n",  # assign_scope の外
}


def entry(path: str, lines: int, mode: str = "whole", **extra: Any) -> dict[str, Any]:
    return {"path": path, "mode": mode, "anchor": None, "lines": lines, **extra}


def concept(level: str = "teach", *prereq: str, **extra: Any) -> dict[str, Any]:
    return {"level": level, "prereq": list(prereq), **extra}


def base_budget() -> dict[str, Any]:
    budget: dict[str, Any] = {
        "meta": {
            "limits": {"copy_lines": 200, "concepts": 3, "files": 5, "minutes": 120},
            "counting": {"minutes_overhead": {"per_teach": 1, "per_other": 1, "per_day": 1}},
            "totals": {"nonblank_now": 0, "physical_now": 0, "nonblank_planned": 0},
            "policy": {
                "celebration_day": 3,
                "required_concepts": ["a", "b"],
                "migrate_concept": "a",
                "models_glob": "app/models/*.py",
                "commit_from_concept": "b",
                "push_from_concept": "b",
                "assign_scope": [
                    "app/**",
                    "tests/**",
                    "migrations/**",
                    "*.py",
                    "*.yaml",
                ],
            },
        },
        "concepts": {
            "a": concept(),
            "b": concept("teach", "a"),
            "u": concept("use", "a"),
            "p": concept("prework"),
            "x": concept("backstage"),
            "gone": concept("use", dropped_by="S1"),
        },
        "days": [
            {
                "day": 1,
                "concepts": ["a"],
                "use": [],
                "early_use": [],
                "prework": ["p"],
                "files": [entry("app/__init__.py", 4), entry("app/routes/main.py", 7)],
                "test_markers": ["tests/test_x.py::test_a"],
                "steps": [
                    {"title": "s1", "minutes": 10},
                    {"title": "s2", "minutes": 10, "kind": "migrate"},
                ],
            },
            {
                "day": 2,
                "concepts": ["b"],
                "use": ["u"],
                "early_use": [],
                "files": [entry("app/templates/base.html", 3, "anchor", unit="block content")],
                "steps": [{"title": "s3", "minutes": 5, "kind": "push"}],
            },
            {
                "day": 3,
                "concepts": [],
                "features": [],
                "files": [],
                "steps": [{"title": "祝う", "minutes": 30}],
            },
        ],
        "distributed": [
            {"path": "app/seed.py・app/templates/errors/*.html", "kind": "配布"},
            {
                "path": "app/templates/base.html",
                "distributed_lines": 4,
                "typed_lines": 3,
                "kind": "配布（骨組み）",
            },
            {"path": "app/static/*", "kind": "配布"},
            {"path": "tests/", "kind": "除外"},
        ],
        "over": [],
    }
    return fix_totals(budget)


def now_totals(budget: dict[str, Any], files: dict[str, str]) -> tuple[int, int]:
    """check_day_budget の数え直しと同じ範囲（写経のファイルと、assign_scope の未割り当てのファイル）を数える。"""
    patterns = check_day_budget.distributed_patterns(budget)
    typed = {f["path"] for d in budget["days"] for f in d["files"]}
    scope = budget["meta"]["policy"]["assign_scope"] if "policy" in budget.get("meta", {}) else []
    pending = {
        p
        for p in files
        if check_day_budget.in_scope(p, scope)
        and "__pycache__" not in p
        and p not in typed
        and check_day_budget.match_distributed(p, patterns) is None
    }
    nb = ph = 0
    for p in typed | pending:
        if p in files:
            lines = files[p].splitlines()
            nb += check_day_budget.nonblank(lines)
            ph += len(lines)
    return nb, ph


def fix_totals(budget: dict[str, Any], files: dict[str, str] | None = None) -> dict[str, Any]:
    meta = budget.get("meta", {})
    overhead = meta.get("counting", {}).get("minutes_overhead")
    for d in budget["days"]:
        v = check_day_budget.day_values(d, overhead)
        d["copy_lines"], d["file_count"], d["minutes_total"] = (
            v["copy_lines"],
            v["files"],
            v["minutes"],
        )
    if "totals" in meta:
        nb, ph = now_totals(budget, FILES if files is None else files)
        planned = sum(f["lines"] for d in budget["days"] for f in d["files"])
        meta["totals"].update(nonblank_now=nb, physical_now=ph, nonblank_planned=planned)
    return budget


def run(
    budget: dict[str, Any] | str,
    files: dict[str, str] | None = None,
    extra: list[str] | None = None,
) -> tuple[int, set[str], str]:
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        for rel, body in (FILES if files is None else files).items():
            p = root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(body, encoding="utf-8")
        bpath = root / "day-budget.json"
        bpath.write_text(
            (budget if isinstance(budget, str) else json.dumps(budget, ensure_ascii=False)),
            encoding="utf-8",
        )
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = check_day_budget.main(
                ["check_day_budget.py", str(bpath), "--repo", str(root), *(extra or [])]
            )
        kinds: set[str] = set()
        try:
            _, findings, _ = check_day_budget.run(bpath, root)
            kinds = {k for k, _, _ in findings}
        except check_day_budget.BudgetError:
            pass
        return rc, kinds, out.getvalue() + err.getvalue()


def body_md(day: int, title: str, steps: list[int], whole: int | None, hand: int) -> str:
    rows = "\n".join(f"| Step {i} | s{i} | {m}分 |" for i, m in enumerate(steps, 1))
    tail = f"全部で約 {whole} 分です。\n" if whole is not None else ""
    return f"# Day {day}: {title}\n\n| Step | 内容 | 時間 |\n|---|---|---|\n{rows}\n\n{tail}\n**合計時間**: 約 {hand} 分です。\n"


def toc_row(day: int, title: str, hand: int, whole: int | None) -> str:
    w = "なし" if whole is None else f"{whole} 分"
    return f"| [Day {day}](./day{day:02d}_x.md) | {title} | ゴール | {hand} 分 | {w} |"


# base_budget の 3 日分（Day1 は Step 10・10 で minutes_total 22、Day2 は 5 で 8、Day3 は 30 で 30）に合う本文と目次。
def body_files(**over: str) -> dict[str, str]:
    cur = "material/30days-curriculum/"
    files = {
        **FILES,
        cur + "day01_x.md": body_md(1, "一日目", [10, 10], 22, 20),
        cur + "day02_x.md": body_md(2, "二日目", [5], 8, 5),
        cur + "day03_x.md": body_md(3, "三日目", [30], None, 30),
        cur + "appendix_01_目次.md": "\n".join(
            [toc_row(1, "一日目", 20, 22), toc_row(2, "二日目", 5, 8), toc_row(3, "三日目", 30, None)]
        )
        + "\n",
    }
    files.update({cur + k: v for k, v in over.items()})
    return files


def without_body(name: str) -> dict[str, str]:
    files = body_files()
    del files["material/30days-curriculum/" + name]
    return files


def mutate(
    fn: Callable[[dict[str, Any]], None],
    totals: bool = True,
    files: dict[str, str] | None = None,
) -> dict[str, Any]:
    b = copy.deepcopy(base_budget())
    fn(b)
    return fix_totals(b, files) if totals else b


def set_limit(item: str, value: int) -> Callable[[dict[str, Any]], None]:
    def f(b: dict[str, Any]) -> None:
        b["meta"]["limits"][item] = value

    return f


def record(*items: dict[str, Any]) -> Callable[[dict[str, Any]], None]:
    def f(b: dict[str, Any]) -> None:
        b["over"] = list(items)

    return f


def chain(*fns: Callable[[dict[str, Any]], None]) -> Callable[[dict[str, Any]], None]:
    def f(b: dict[str, Any]) -> None:
        for fn in fns:
            fn(b)

    return f


def day(b: dict[str, Any], n: int) -> dict[str, Any]:
    return next(d for d in b["days"] if d["day"] == n)


def split_main(
    get_lines: int, rest: int, rest_range: list[list[int]] | None = None
) -> Callable[[dict[str, Any]], None]:
    """main.py を「View.get だけ」と「残り」に分ける。合計は 7 のまま。

    2つの Day に出るファイルは、どちらの項目にも unit か range が要る（range の検査）。
    """

    def f(b: dict[str, Any]) -> None:
        day(b, 1)["files"][1] = entry("app/routes/main.py", rest, range=rest_range or [[1, 4], [7, 11]])
        day(b, 2)["files"].append(entry("app/routes/main.py", get_lines, "anchor", unit="View.get"))

    return f


def set_entry(n: int, i: int, **kv: Any) -> Callable[[dict[str, Any]], None]:
    def f(b: dict[str, Any]) -> None:
        day(b, n)["files"][i].update(kv)

    return f


def drop_key(n: int, i: int, key: str) -> Callable[[dict[str, Any]], None]:
    def f(b: dict[str, Any]) -> None:
        day(b, n)["files"][i].pop(key, None)

    return f


# base_budget の days から数えた shape（Day1・2 が写経の Day: 写経 14 行・30 分・概念 2 個）。
def with_shape(**kv: Any) -> Callable[[dict[str, Any]], None]:
    def f(b: dict[str, Any]) -> None:
        b["meta"]["shape"] = {
            "no_code_days": [],
            "lines_total": 14,
            "lines_per_coding_day": 7.0,
            "minutes_needed": 30,
            "minutes_capacity": 240,
            "minutes_over_total": 0,
            "minutes_left_on_other_days": 210,
            "concepts_on_coding_days": 2,
            **kv,
        }

    return f


def set_dist(i: int, **kv: Any) -> Callable[[dict[str, Any]], None]:
    def f(b: dict[str, Any]) -> None:
        b["distributed"][i].update(kv)
        for k, v in list(b["distributed"][i].items()):
            if v is None:
                del b["distributed"][i][k]

    return f


def with_file(rel: str, body: str) -> dict[str, str]:
    return {**FILES, rel: body}


def add_file(n: int, e: dict[str, Any]) -> Callable[[dict[str, Any]], None]:
    def f(b: dict[str, Any]) -> None:
        day(b, n)["files"].append(e)

    return f


def set_concept(cid: str, **kv: Any) -> Callable[[dict[str, Any]], None]:
    def f(b: dict[str, Any]) -> None:
        b["concepts"].setdefault(cid, concept()).update(kv)

    return f


def drop_step_key(n: int, i: int, key: str) -> Callable[[dict[str, Any]], None]:
    def f(b: dict[str, Any]) -> None:
        day(b, n)["steps"][i].pop(key, None)

    return f


def long_step(b: dict[str, Any]) -> None:
    day(b, 1)["steps"][0]["minutes"] = 200


MODEL_FILES = {**FILES, "app/models/m.py": "x = 1\n"}
LATE_FILES = {
    **FILES,
    "app/seed.py": "url_for('late.x')\n",
    "app/routes/late.py": "late_bp = Blueprint('late', __name__)\n",
}
# 前向きの参照: Day1 の main.py が、Day2 に書く late.py の名前・ビュー・テンプレートを指す
FWD_LATE = "late_bp = Blueprint('late', __name__)\n\n\ndef show():\n    return 1\n"
FWD_FILES = {**FILES, "app/routes/late.py": FWD_LATE, "app/templates/late.html": "<p>late</p>\n"}


def fwd(main_body: str) -> tuple[dict[str, Any], dict[str, str]]:
    files = {**FWD_FILES, "app/routes/main.py": main_body}
    nb = check_day_budget.nonblank(main_body.splitlines())

    def f(b: dict[str, Any]) -> None:
        day(b, 1)["files"][1] = entry("app/routes/main.py", nb)
        day(b, 2)["files"] += [entry("app/routes/late.py", 3), entry("app/templates/late.html", 1)]

    return mutate(f, files=files), files


RENDER = "services:\n  branch: develop\n"


def learner(ll: dict[str, Any] | None, step: str) -> tuple[dict[str, Any], dict[str, str]]:
    files = {**FILES, "render.yaml": RENDER}

    def f(b: dict[str, Any]) -> None:
        b["meta"]["policy"]["learner_branch"] = "main"
        e = entry("render.yaml", 2)
        if ll is not None:
            e["learner_lines"] = ll
        day(b, 2)["files"].append(e)
        day(b, 1)["steps"][0]["title"] = step

    return mutate(f, files=files), files


MIG_FILES = {**FILES, "migrations/env.py": "x = 1\n", "migrations/alembic.ini": "[a]\n"}


OVER11 = {"day": 1, "item": "copy_lines", "value": 11, "limit": 10, "excess": 1}

# (名前, budget, files, 追加の引数, 期待する rc, 期待する種類（None なら見ない）)
CASES: list[tuple[str, Any, dict[str, str] | None, list[str], int, set[str] | None]] = [
    # 陰性: 壊していない版は、ゲートでもレポートでも何も出さない。
    ("壊していない版はゲートを通る", base_budget(), None, [], 0, set()),
    ("壊していない版はレポートも 0", base_budget(), None, ["--report"], 0, set()),
    (
        "unit で分けても行の数が合っていれば通る",
        mutate(split_main(2, 5)),
        None,
        [],
        0,
        set(),
    ),
    (
        "デコレータ付きの関数はデコレータの行から数える",
        mutate(
            chain(
                split_main(0, 4, [[1, 8]]),
                lambda b: day(b, 2)["files"].__setitem__(
                    1, entry("app/routes/main.py", 3, "anchor", unit="index")
                ),
            )
        ),
        None,
        [],
        0,
        set(),
    ),
    (
        "range が合っていれば通る",
        mutate(chain(drop_key(2, 0, "unit"), set_entry(2, 0, range=[3, 5]))),
        None,
        [],
        0,
        set(),
    ),
    (
        "同じ Day に教える概念を使うのは early_use にならない",
        mutate(lambda b: day(b, 1)["early_use"].append("a")),
        None,
        [],
        0,
        set(),
    ),
    (
        "最上位の limits も読む",
        mutate(
            chain(
                lambda b: b["meta"].pop("limits"),
                lambda b: b.__setitem__("limits", {"copy_lines": 11}),
            )
        ),
        None,
        [],
        0,
        set(),
    ),
    # 陽性: 上限
    (
        "写経の行が上限を超えたら FATAL",
        mutate(set_limit("copy_lines", 10)),
        None,
        [],
        1,
        {"over", "over-unrecorded"},
    ),
    (
        "limits が無ければ既定の 200 で数える",
        mutate(
            chain(
                lambda b: b["meta"].pop("limits"),
                lambda b: day(b, 1)["files"][0].update(lines=201),
            )
        ),
        None,
        [],
        1,
        {"over", "over-unrecorded", "sync"},
    ),
    (
        "概念が4つで FATAL",
        mutate(
            chain(
                lambda b: day(b, 1)["concepts"].extend(["c", "d", "e"]),
                lambda b: b["concepts"].update(c=concept(), d=concept(), e=concept()),
            )
        ),
        None,
        [],
        1,
        {"over", "over-unrecorded"},
    ),
    (
        "ファイルが上限を超えたら FATAL",
        mutate(set_limit("files", 1)),
        None,
        [],
        1,
        {"over", "over-unrecorded"},
    ),
    (
        "見積もり分が上限を超えたら FATAL",
        mutate(set_limit("minutes", 15)),
        None,
        [],
        1,
        {"over", "over-unrecorded"},
    ),
    (
        "見積もり分の超過は accepted（reason と until）があればゲートを通る",
        mutate(
            chain(
                long_step,
                record(
                    {"day": 1, "item": "minutes", "value": 212, "limit": 120, "excess": 92,
                     "accepted": {"reason": "係数が実測ではない", "until": "Phase 3.8"}}
                ),
            )
        ),
        None,
        [],
        0,
        set(),
    ),
    (
        "accepted に until が無ければ FATAL",
        mutate(
            chain(
                long_step,
                record(
                    {"day": 1, "item": "minutes", "value": 212, "limit": 120, "excess": 92,
                     "accepted": {"reason": "係数が実測ではない"}}
                ),
            )
        ),
        None,
        [],
        1,
        {"over", "policy"},
    ),
    (
        "写経の行の超過は accepted を書いても FATAL",
        mutate(
            chain(
                set_limit("copy_lines", 10),
                record(dict(OVER11, accepted={"reason": "r", "until": "u"})),
            )
        ),
        None,
        [],
        1,
        {"over", "policy"},
    ),
    (
        "accepted の超過でも値がずれれば FATAL",
        mutate(
            chain(
                long_step,
                record(
                    {"day": 1, "item": "minutes", "value": 200, "limit": 120, "excess": 80,
                     "accepted": {"reason": "r", "until": "u"}}
                ),
            )
        ),
        None,
        [],
        1,
        {"over-stale"},
    ),
    (
        "後の Day に教える概念を先に使えば FATAL",
        mutate(lambda b: day(b, 1)["early_use"].append("b")),
        None,
        [],
        1,
        {"over", "over-unrecorded"},
    ),
    (
        "どの Day にも教えない概念を使っても FATAL",
        mutate(lambda b: day(b, 2)["early_use"].append("zzz")),
        None,
        [],
        1,
        {"over", "over-unrecorded", "concept"},
    ),
    # over の記録
    (
        "over に書いた超過はレポートでは 0",
        mutate(chain(set_limit("copy_lines", 10), record(OVER11))),
        None,
        ["--report"],
        0,
        {"over"},
    ),
    (
        "over に書いた超過もゲートでは 1",
        mutate(chain(set_limit("copy_lines", 10), record(OVER11))),
        None,
        [],
        1,
        {"over"},
    ),
    (
        "over に書いていない超過はレポートでも 1",
        mutate(set_limit("copy_lines", 10)),
        None,
        ["--report"],
        1,
        None,
    ),
    (
        "over の値が古ければレポートでも 1",
        mutate(chain(set_limit("copy_lines", 10), record({**OVER11, "value": 12}))),
        None,
        ["--report"],
        1,
        {"over", "over-stale"},
    ),
    (
        "もう超えていないのに over に残っていればレポートでも 1",
        mutate(record({"day": 2, "item": "copy_lines", "value": 3})),
        None,
        ["--report"],
        1,
        {"over-stale"},
    ),
    # 合計
    (
        "copy_lines が files の合計と違えば FATAL",
        mutate(lambda b: day(b, 1).update(copy_lines=99), totals=False),
        None,
        ["--report"],
        1,
        {"total"},
    ),
    (
        "minutes_total が steps の合計と違えば FATAL",
        mutate(lambda b: day(b, 1).update(minutes_total=1), totals=False),
        None,
        [],
        1,
        {"total"},
    ),
    (
        "file_lines_planned が lines の合計と違えば FATAL",
        mutate(set_entry(1, 0, file_lines_planned=5)),
        None,
        ["--report"],
        1,
        {"total"},
    ),
    # app/ との突き合わせ
    (
        "lines の合計が実ファイルと違えば FATAL",
        mutate(set_entry(1, 0, lines=5)),
        None,
        [],
        1,
        {"sync"},
    ),
    (
        "lines の合計の違いはレポートでは 0（ゲートでは FATAL と出す）",
        mutate(set_entry(1, 0, lines=5)),
        None,
        ["--report"],
        0,
        {"sync"},
    ),
    (
        "実ファイルに行が増えたら FATAL",
        base_budget(),
        with_file("app/__init__.py", APP_INIT + "x = 1\n"),
        [],
        1,
        {"sync", "totals-now"},
    ),
    (
        "空行だけ増えても写経の数は変わらない（物理行の合計 physical_now だけが変わる）",
        base_budget(),
        with_file("app/__init__.py", APP_INIT + "\n\n   \n"),
        [],
        1,
        {"totals-now"},
    ),
    (
        "app/ に無いファイルを書いたら FATAL",
        mutate(lambda b: day(b, 2)["files"].append(entry("app/templates/new.html", 3))),
        None,
        [],
        1,
        {"sync"},
    ),
    (
        "合計が同じでも unit の行の数が違えば FATAL",
        mutate(split_main(3, 4)),
        None,
        [],
        1,
        {"sync"},
    ),
    (
        "unit を並べれば合計で比べる",
        mutate(
            chain(
                lambda b: day(b, 1)["files"].__setitem__(1, entry("app/routes/main.py", 1, range=[1, 1])),
                lambda b: day(b, 2)["files"].append(
                    entry("app/routes/main.py", 6, "anchor", unit=["View", "index"])
                ),
            )
        ),
        None,
        [],
        0,
        set(),
    ),
    (
        "range を並べれば合計で比べる（空行は数えない）",
        mutate(
            chain(
                lambda b: day(b, 1)["files"].__setitem__(1, entry("app/routes/main.py", 4, range=[4, 9])),
                lambda b: day(b, 2)["files"].append(
                    entry("app/routes/main.py", 3, "anchor", range=[[1, 3], [10, 11]])
                ),
            )
        ),
        None,
        [],
        0,
        set(),
    ),
    (
        "同じ行を2つの Day が書けば FATAL",
        mutate(
            chain(
                lambda b: day(b, 1)["files"].__setitem__(
                    1, entry("app/routes/main.py", 4, range=[[1, 7]])
                ),
                lambda b: day(b, 2)["files"].append(
                    entry("app/routes/main.py", 3, "anchor", range=[[4, 6]])
                ),
            )
        ),
        None,
        [],
        1,
        {"sync"},
    ),
    (
        "range の形が壊れていれば FATAL",
        mutate(chain(drop_key(2, 0, "unit"), set_entry(2, 0, range=[[3]]))),
        None,
        [],
        1,
        {"sync"},
    ),
    (
        "unit が実ファイルに無ければ FATAL",
        mutate(set_entry(2, 0, unit="block nope")),
        None,
        [],
        1,
        {"sync"},
    ),
    (
        "range の行の数が違えば FATAL",
        mutate(chain(drop_key(2, 0, "unit"), set_entry(2, 0, range=[3, 4]))),
        None,
        [],
        1,
        {"sync"},
    ),
    (
        "range が実ファイルをはみ出したら FATAL",
        mutate(chain(drop_key(2, 0, "unit"), set_entry(2, 0, range=[5, 99]))),
        None,
        [],
        1,
        {"sync"},
    ),
    (
        "file_lines_now が実ファイルと違えば FATAL",
        mutate(set_entry(1, 0, file_lines_now=99)),
        None,
        [],
        1,
        {"sync"},
    ),
    (
        "骨組み配布の typed_lines と lines の合計が違えば FATAL",
        mutate(set_dist(1, distributed_lines=3, typed_lines=4)),
        None,
        [],
        1,
        {"sync"},
    ),
    (
        "骨組み配布の行と写経の行の和が実ファイルと違えば FATAL",
        mutate(set_dist(1, distributed_lines=5)),
        None,
        [],
        1,
        {"sync"},
    ),
    # 割り当て
    (
        "どこにも入っていない app/ の Python は FATAL",
        base_budget(),
        with_file("app/core/helper.py", "y = 2\n"),
        [],
        1,
        {"assign", "totals-now"},
    ),
    (
        "どこにも入っていないテンプレートも FATAL",
        base_budget(),
        with_file("app/templates/x/a.html", "<p></p>\n"),
        [],
        1,
        {"assign", "totals-now"},
    ),
    (
        "割り当て漏れはレポートでは 0（ゲートでは FATAL と出す）",
        base_budget(),
        with_file("app/core/helper.py", "y = 2\n"),
        ["--report"],
        0,
        {"assign", "totals-now"},
    ),
    (
        "「・」で並べた2つ目と glob も配布として読む（外すと 404.html が漏れる）",
        mutate(set_dist(0, path="app/seed.py")),
        None,
        [],
        1,
        {"assign"},
    ),
    (
        "distributed と days の両方にあれば FATAL",
        mutate(set_dist(1, typed_lines=None, distributed_lines=None)),
        None,
        [],
        1,
        {"dual", "sync"},
    ),
    # over の limit・excess
    (
        "over の excess が古ければレポートでも 1",
        mutate(chain(set_limit("copy_lines", 10), record({**OVER11, "excess": 5}))),
        None,
        ["--report"],
        1,
        {"over", "over-stale"},
    ),
    # 欄の型
    (
        "Step に minutes が無ければ 2",
        mutate(drop_step_key(1, 0, "minutes"), totals=False),
        None,
        [],
        2,
        None,
    ),
    (
        "lines が負なら 2",
        mutate(set_entry(1, 0, lines=-100), totals=False),
        None,
        [],
        2,
        None,
    ),
    (
        "lines が True なら 2",
        mutate(set_entry(1, 0, lines=True), totals=False),
        None,
        [],
        2,
        None,
    ),
    (
        "meta.policy が無ければ 2",
        mutate(lambda b: b["meta"].pop("policy"), totals=False),
        None,
        [],
        2,
        None,
    ),
    (
        "concepts が無ければ 2",
        mutate(lambda b: b.pop("concepts"), totals=False),
        None,
        [],
        2,
        None,
    ),
    # meta.totals
    (
        "nonblank_planned が days の合計と違えばレポートでも 1",
        mutate(lambda b: b["meta"]["totals"].update(nonblank_planned=1), totals=False),
        None,
        ["--report"],
        1,
        {"total"},
    ),
    (
        "nonblank_now が作業ツリーと違えばゲートで FATAL",
        mutate(lambda b: b["meta"]["totals"].update(nonblank_now=1), totals=False),
        None,
        [],
        1,
        {"totals-now"},
    ),
    # 概念の順番
    (
        "前提を後の Day に教えたら FATAL",
        mutate(set_concept("a", prereq=["b"])),
        None,
        ["--report"],
        1,
        {"prereq"},
    ),
    (
        "前提を early_use に書けば prereq にはならない（超過として数える）",
        mutate(
            chain(
                set_concept("a", prereq=["b"]),
                lambda b: day(b, 1)["early_use"].append("b"),
                record({"day": 1, "item": "early_use", "value": ["b"]}),
            )
        ),
        None,
        ["--report"],
        0,
        {"over"},
    ),
    (
        "同じ Day の後ろに置いた前提は FATAL",
        mutate(
            chain(
                lambda b: day(b, 2)["concepts"].insert(0, "c"),
                set_concept("c", prereq=["d"]),
                set_concept("d"),
                lambda b: day(b, 2)["concepts"].append("d"),
            )
        ),
        None,
        [],
        1,
        {"prereq"},
    ),
    (
        "use をどの Day にも置かなければ FATAL",
        mutate(lambda b: day(b, 2).update(use=[])),
        None,
        [],
        1,
        {"concept"},
    ),
    (
        "use の前提がその Day までに無ければ FATAL",
        mutate(set_concept("u", level="use", prereq=["zz"]), files=None),
        None,
        [],
        1,
        {"concept", "prereq"},
    ),
    (
        "teach を2回置いたら FATAL",
        mutate(lambda b: day(b, 2)["concepts"].append("a")),
        None,
        [],
        1,
        {"concept"},
    ),
    (
        "backstage を置いたら FATAL",
        mutate(lambda b: day(b, 2)["use"].append("x")),
        None,
        [],
        1,
        {"concept"},
    ),
    (
        "simplify で消える概念を置いたら FATAL",
        mutate(lambda b: day(b, 2)["use"].append("gone")),
        None,
        [],
        1,
        {"concept"},
    ),
    (
        "一覧に無い概念は FATAL",
        mutate(lambda b: day(b, 2)["concepts"].append("nope")),
        None,
        [],
        1,
        {"concept"},
    ),
    # 決まり
    (
        "祝賀の Day に機能と概念を入れたら FATAL",
        mutate(chain(lambda b: day(b, 3).update(features=["search"], use=["u"]))),
        None,
        ["--report"],
        1,
        {"policy"},
    ),
    (
        "祝賀の Day でも許した概念の外は FATAL",
        mutate(lambda b: day(b, 3)["concepts"].append("py.values")),
        None,
        ["--report"],
        1,
        {"concept", "policy"},
    ),
    (
        "必須の概念を消したら FATAL",
        mutate(lambda b: b["meta"]["policy"]["required_concepts"].append("git")),
        None,
        ["--report"],
        1,
        {"policy"},
    ),
    (
        "Day が重なったら FATAL",
        mutate(lambda b: day(b, 2).update(day=1)),
        None,
        [],
        1,
        None,
    ),
    (
        "祝賀の Day の後ろに Day があれば FATAL",
        mutate(lambda b: b["days"].append({"day": 4, "concepts": [], "files": [], "steps": []})),
        None,
        [],
        1,
        {"policy"},
    ),
    # Step の抜け
    (
        "migrate を教える Day に migrate の Step が無ければ FATAL",
        mutate(drop_step_key(1, 1, "kind")),
        None,
        [],
        1,
        {"migrate"},
    ),
    (
        "既存モデルへのアンカーに schema が無ければ FATAL",
        mutate(add_file(2, entry("app/models/m.py", 1, "anchor", range=[1, 1])), files=MODEL_FILES),
        MODEL_FILES,
        [],
        1,
        {"migrate"},
    ),
    (
        "表が変わる Day に migrate の Step が無ければ FATAL",
        mutate(
            add_file(2, entry("app/models/m.py", 1, "anchor", range=[1, 1], schema=True)),
            files=MODEL_FILES,
        ),
        MODEL_FILES,
        [],
        1,
        {"migrate"},
    ),
    (
        "表が変わらないアンカーなら migrate の Step は要らない",
        mutate(
            add_file(2, entry("app/models/m.py", 1, "anchor", range=[1, 1], schema=False)),
            files=MODEL_FILES,
        ),
        MODEL_FILES,
        [],
        0,
        set(),
    ),
    (
        "公開を教えた Day に push が無ければ FATAL",
        mutate(drop_step_key(2, 0, "kind")),
        None,
        ["--report"],
        1,
        {"git"},
    ),
    # 割り当ての範囲
    (
        "ルート直下の .py が漏れたら FATAL（meta.totals の now にも数える）",
        base_budget(),
        with_file("manage.py", "x = 1\n"),
        [],
        1,
        {"assign", "totals-now"},
    ),
    (
        "app/ の .js が漏れたら FATAL（meta.totals の now にも数える）",
        base_budget(),
        with_file("app/js/app.js", "x\n"),
        [],
        1,
        {"assign", "totals-now"},
    ),
    (
        "配布の app/static/ は now に数えない",
        base_budget(),
        with_file("app/static/extra.css", "a {}\nb {}\n"),
        [],
        0,
        set(),
    ),
    (
        "「・」の2つ目は1つ目のディレクトリを補って読む",
        mutate(
            lambda b: b["distributed"].append({"path": "migrations/env.py・alembic.ini"}),
            files=MIG_FILES,
        ),
        MIG_FILES,
        [],
        0,
        set(),
    ),
    # テスト
    (
        "日割りに無いテストは FATAL",
        base_budget(),
        with_file("tests/test_y.py", "def test_b():\n    pass\n"),
        ["--report"],
        1,
        {"tests"},
    ),
    (
        "tests/ に無いテストを日割りに書いたら FATAL",
        mutate(lambda b: day(b, 2).update(test_markers=["tests/test_x.py::test_nope"])),
        None,
        ["--report"],
        1,
        {"tests"},
    ),
    (
        "tests/ のマーカーが日割りと違えばゲートで FATAL",
        base_budget(),
        with_file("tests/test_x.py", TEST_X.replace("day(1)", "day(2)")),
        [],
        1,
        {"marker"},
    ),
    (
        "テストの先頭の import が後の Day のモジュールを読めば FATAL",
        mutate(add_file(2, entry("app/routes/late.py", 1)), files=LATE_FILES),
        {
            **LATE_FILES,
            "app/seed.py": "x = 1\n",
            "tests/test_x.py": "import app.routes.late\n" + TEST_X,
        },
        [],
        1,
        {"test-import"},
    ),
    # url_for の向き先
    (
        "配布物が後の Day の Blueprint を url_for で指せば FATAL",
        mutate(add_file(2, entry("app/routes/late.py", 1)), files=LATE_FILES),
        LATE_FILES,
        [],
        1,
        {"endpoint"},
    ),
    (
        "used_from_day より前に作る Blueprint なら通る",
        mutate(
            chain(
                add_file(2, entry("app/routes/late.py", 1)),
                lambda b: b["distributed"].insert(0, {"path": "app/seed.py", "used_from_day": 2}),
            ),
            files=LATE_FILES,
        ),
        LATE_FILES,
        [],
        0,
        set(),
    ),
    # 前向きの参照
    (
        "前の Day の行が後の Day に書く名前を import すれば FATAL",
        *fwd("from app.routes.late import show\n"),
        [],
        1,
        {"forward"},
    ),
    (
        "前の Day の行が後の Day に書くビューを url_for で指せば FATAL",
        *fwd("x = \"url_for('late.show')\"\n"),
        [],
        1,
        {"endpoint", "forward"},
    ),
    (
        "Blueprint が前の Day にあっても、ビューが後の Day なら url_for は FATAL",
        mutate(
            lambda b: (
                day(b, 1)["files"].__setitem__(1, entry("app/routes/main.py", 1)),
                day(b, 1)["files"].append(entry("app/routes/late.py", 1, range=[1, 1])),
                day(b, 2)["files"].append(entry("app/routes/late.py", 2, "anchor", unit="show")),
            ),
            files={**FILES, "app/routes/late.py": FWD_LATE, "app/routes/main.py": "x = \"url_for('late.show')\"\n"},
        ),
        {**FILES, "app/routes/late.py": FWD_LATE, "app/routes/main.py": "x = \"url_for('late.show')\"\n"},
        [],
        1,
        {"forward"},
    ),
    (
        "前の Day の行が後の Day に書くテンプレートを render_template で読めば FATAL",
        *fwd("x = render_template('late.html')\n"),
        [],
        1,
        {"forward"},
    ),
    (
        "同じ Day か前の Day のものを指すなら通る",
        *fwd("x = render_template('base.html')\n"),
        [],
        0,
        set(),
    ),
    (
        "anchor に unit も range も無ければ FATAL",
        mutate(drop_key(2, 0, "unit")),
        None,
        [],
        1,
        {"range"},
    ),
    # 学習者の枝
    (
        "learner_branch があり、render.yaml の branch を差し替えていなければ FATAL",
        *learner(None, "git init -b main"),
        [],
        1,
        {"learner"},
    ),
    (
        "最初の push までに git init -b main が無ければ FATAL",
        *learner({"2": "  branch: main"}, "git init"),
        [],
        1,
        {"learner"},
    ),
    (
        "learner_lines の行が実ファイルの別の項目を指せば FATAL",
        *learner({"1": "  branch: main"}, "git init -b main"),
        [],
        1,
        {"sync"},
    ),
    (
        "render.yaml の branch を main に差し替え、git init -b main があれば通る",
        *learner({"2": "  branch: main"}, "git init -b main"),
        [],
        0,
        set(),
    ),
    (
        "learner_lines の値に改行を入れて読者の版にだけ行を足しても、1行目の項目が合えば通る（plan: free を足す）",
        *learner({"2": "  branch: main\n  plan: free"}, "git init -b main"),
        [],
        0,
        set(),
    ),
    (
        "learner_lines の drop が実ファイルのその行と同じなら、読者の版から外せる",
        *learner({"1": {"drop": "services:"}, "2": "  branch: main"}, "git init -b main"),
        [],
        0,
        set(),
    ),
    (
        "learner_lines の drop が実ファイルのその行と違えば FATAL（本体の行がずれて別の行が黙って消える）",
        *learner({"1": {"drop": "  healthCheckPath: /health"}, "2": "  branch: main"}, "git init -b main"),
        [],
        1,
        {"sync"},
    ),
    # 本文との突き合わせ（body）
    ("本文と目次が日割りと同じなら通る", base_budget(), body_files(), [], 0, set()),
    (
        "本文の Step の分が steps と違えば body",
        base_budget(),
        body_files(**{"day01_x.md": body_md(1, "一日目", [10, 12], 22, 22)}),
        [],
        1,
        {"body"},
    ),
    (
        "本文の全部で約が minutes_total と違えば body",
        base_budget(),
        body_files(**{"day02_x.md": body_md(2, "二日目", [5], 9, 5)}),
        [],
        1,
        {"body"},
    ),
    (
        "全部で約の無い Day は合計時間を minutes_total に当てる",
        base_budget(),
        body_files(**{"day03_x.md": body_md(3, "三日目", [30], None, 31)}),
        [],
        1,
        {"body"},
    ),
    (
        "本文の Step の分だけが steps と違えば body（目次は本文と一致させて、日割りとの比較だけで落とす）",
        base_budget(),
        body_files(**{"day01_x.md": body_md(1, "一日目", [10, 12], 22, 20)}),
        [],
        1,
        {"body"},
    ),
    (
        "本文の全部で約だけが minutes_total と違えば body（目次は本文と一致させて、日割りとの比較だけで落とす）",
        base_budget(),
        body_files(
            **{
                "day02_x.md": body_md(2, "二日目", [5], 9, 5),
                "appendix_01_目次.md": "\n".join(
                    [toc_row(1, "一日目", 20, 22), toc_row(2, "二日目", 5, 9), toc_row(3, "三日目", 30, None)]
                )
                + "\n",
            }
        ),
        [],
        1,
        {"body"},
    ),
    (
        "全部で約も合計時間も無い本文は body",
        base_budget(),
        body_files(**{"day03_x.md": "# Day 3: 三日目\n\n| Step | 内容 | 時間 |\n|---|---|---|\n| Step 1 | s1 | 30分 |\n"}),
        [],
        1,
        {"body"},
    ),
    (
        "meta.shape が days と合っていれば通る",
        mutate(with_shape()),
        body_files(),
        [],
        0,
        set(),
    ),
    (
        "meta.shape の数が days から数え直した値と違えば shape",
        mutate(with_shape(minutes_needed=9999)),
        body_files(),
        [],
        1,
        {"shape"},
    ),
    (
        "目次の題が本文の見出しと違えば body",
        base_budget(),
        body_files(**{"appendix_01_目次.md": toc_row(1, "違う題", 20, 22) + "\n" + toc_row(2, "二日目", 5, 8) + "\n" + toc_row(3, "三日目", 30, None) + "\n"}),
        [],
        1,
        {"body"},
    ),
    (
        "目次の手を動かす時間が本文の合計時間と違えば body（Day 19・23・30 で実際にずれた所）",
        base_budget(),
        body_files(**{"appendix_01_目次.md": "\n".join([toc_row(1, "一日目", 20, 22), toc_row(2, "二日目", 7, 8), toc_row(3, "三日目", 30, None)]) + "\n"}),
        [],
        1,
        {"body"},
    ),
    (
        "目次の全部の目安が本文の全部で約と違えば body",
        base_budget(),
        body_files(**{"appendix_01_目次.md": "\n".join([toc_row(1, "一日目", 20, 21), toc_row(2, "二日目", 5, 8), toc_row(3, "三日目", 30, None)]) + "\n"}),
        [],
        1,
        {"body"},
    ),
    (
        "目次が「なし」の Day に本文の全部で約があれば body",
        base_budget(),
        body_files(**{"appendix_01_目次.md": "\n".join([toc_row(1, "一日目", 20, None), toc_row(2, "二日目", 5, 8), toc_row(3, "三日目", 30, None)]) + "\n"}),
        [],
        1,
        {"body"},
    ),
    (
        "ほかの Day の本文があるのに 1 日分の本文が無ければ body",
        base_budget(),
        without_body("day02_x.md"),
        [],
        1,
        {"body"},
    ),
    (
        "目次に無い Day があれば body",
        base_budget(),
        body_files(**{"appendix_01_目次.md": toc_row(1, "一日目", 20, 22) + "\n" + toc_row(2, "二日目", 5, 8) + "\n"}),
        [],
        1,
        {"body"},
    ),
    # 入口
    (
        "--material は未実装と出して 2",
        base_budget(),
        None,
        ["--material", "material/30days-curriculum"],
        2,
        None,
    ),
    ("JSON が壊れていれば 2", "{days:", None, [], 2, None),
    ("days が無ければ 2", json.dumps({"over": []}), None, [], 2, None),
]


def main() -> int:
    failed = 0
    for name, budget, files, extra, want_rc, want_kinds in CASES:
        rc, kinds, out = run(budget, files, extra)
        bad = rc != want_rc or (want_kinds is not None and kinds != want_kinds)
        if bad:
            failed += 1
            print(f"  ❌ {name}: 期待 rc={want_rc} {sorted(want_kinds or [])} / 実際 rc={rc} {sorted(kinds)}")
            print("     " + out.replace("\n", "\n     ")[:1500])
    # 未実装の入口が、何も言わずに緑にならないこと。
    _, _, out = run(base_budget(), None, ["--material", "x"])
    total = len(CASES) + 1
    if "未実装" not in out:
        failed += 1
        print("  ❌ --material の出力に「未実装」がありません")
    if failed:
        print(f"❌ check_day_budget 自己テスト {failed}/{total} 失敗")
        return 1
    print(f"✅ check_day_budget 自己テスト {total}/{total} 合格")
    return 0


if __name__ == "__main__":
    sys.exit(main())
