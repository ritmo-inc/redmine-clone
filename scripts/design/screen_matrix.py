#!/usr/bin/env python3
"""リデザインの R1: 画面の直積表と、Day ごとの影響・余りを実物から作る。

出力（どちらも生成物。手で直さず、元データかこのスクリプトを直して作り直す）:
  docs/design/screen-matrix.md  ルート41本 × 役割5 × 状態5 の直積表（R-1 の空きマス0件を見る）
  docs/design/day-impact.md     Day ごとのスクショ・UI に触れる文・テンプレートの行・予算4軸の余り・マークアップの増分の上限

元データ:
  app/routes/*.py               ルートの一覧（@<bp>.route を AST で読む。アプリを起動しないので Python の版に依らない）
  docs/design/route-access.json ルートごとの役割の振る舞い（ガードを読んで手で書いたもの）
  material/_meta/day-budget.json 予算4軸の見積もりとファイルごとの行
  material/30days-curriculum/    本文とスクショ

使い方:
  python3 scripts/design/screen_matrix.py          # 2つの md を書き出す
  python3 scripts/design/screen_matrix.py --check
      # 書き出した md が最新か、ルートの食い違いが無いかだけ見る（CI 用）
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROUTES_DIR = ROOT / "app" / "routes"
ACCESS = ROOT / "docs" / "design" / "route-access.json"
BUDGET = ROOT / "material" / "_meta" / "day-budget.json"
MATERIAL = ROOT / "material" / "30days-curriculum"
OUT_MATRIX = ROOT / "docs" / "design" / "screen-matrix.md"
OUT_IMPACT = ROOT / "docs" / "design" / "day-impact.md"

ROLES = [
    ("admin", "管理者"),
    ("owner", "作成者"),
    ("member", "メンバー"),
    ("outsider", "非メンバー"),
    ("anon", "未ログイン"),
]
STATES = [
    ("empty", "空"),
    ("normal", "通常"),
    ("error", "エラー"),
    ("denied", "権限なし"),
    ("loading", "読み込み中"),
]
NEED = "**要デザイン**"

NA_REASON = {
    "empty": "該当なし（一覧や0件の表示を持たない）",
    "error": "該当なし（入力が無い。例外は共通のエラー画面）",
    "loading": "該当なし（HTMX を使わず、ページ全体を読み直す）",
}

# スクショのうち、ブラウザではなくターミナル・対話モード・エディタの画面のファイル名（先頭の一致）
TERMINAL_PREFIXES = (
    "flask-run",
    "flask-shell",
    "flask-db",
    "flask-routes",
    "git-",
    "repl-",
    "shell-",
    "python-start",
    "terminal-",
    "poetry-",
    "http-server-log",
    "directory-listing",
    "gunicorn",
    "migrate",
    "source",
)
TERMINAL_RE = re.compile(r"^s\d+-(shell|enum|form)")

# UI に触れる文（ボタン・色・配置への言及）。R1 の物差し②。教材の本文（コードブロックの外）の行で数える
UI_WORDS = re.compile(
    r"ボタン|配色|[^景特]色|配置|左上|右上|左側|右側|上部|下部|中央|横に並|縦に並|カード|バッジ|アイコン"
)

LIMITS = {"copy_lines": 200, "concepts": 3, "files": 5, "minutes": 120}


def scan_routes() -> list[tuple[str, list[str], list[str]]]:
    """(endpoint, ルールの一覧, メソッド) を返す。"""
    out = []
    for f in sorted(ROUTES_DIR.glob("*.py")):
        tree = ast.parse(f.read_text(encoding="utf-8"))
        bp_name: dict[str, tuple[str, str]] = {}
        for n in tree.body:
            if not (
                isinstance(n, ast.Assign)
                and isinstance(n.value, ast.Call)
                and isinstance(n.value.func, ast.Name)
                and n.value.func.id == "Blueprint"
                and isinstance(n.targets[0], ast.Name)
            ):
                continue
            name = ast.literal_eval(n.value.args[0])
            prefix = next(
                (
                    ast.literal_eval(k.value)
                    for k in n.value.keywords
                    if k.arg == "url_prefix"
                ),
                "",
            )
            bp_name[n.targets[0].id] = (name, prefix)
        for fn in tree.body:
            if not isinstance(fn, ast.FunctionDef):
                continue
            rules: list[str] = []
            methods = ["GET"]
            bp = ""
            for d in fn.decorator_list:
                if not (
                    isinstance(d, ast.Call)
                    and isinstance(d.func, ast.Attribute)
                    and d.func.attr == "route"
                    and isinstance(d.func.value, ast.Name)
                ):
                    continue
                bp, prefix = bp_name[d.func.value.id]
                rules.append(prefix + ast.literal_eval(d.args[0]))
                for k in d.keywords:
                    if k.arg == "methods":
                        methods = list(ast.literal_eval(k.value))
            if rules:
                out.append((f"{bp}.{fn.name}", rules, methods))
    return out


def cell(role_rule: str, state: str, states: list[str]) -> tuple[str, bool]:
    """(表に書く文字, 要デザインか)"""
    kind, _, note = role_rule.partition(":")
    if kind == "show":
        if state == "normal":
            return (NEED + (f"（{note}）" if note else ""), True)
        if state == "denied":
            # 「担当者だけ。それ以外は deny:task.detail」のように、同じ役割の一部だけが入れない画面
            m = re.search(r"それ以外は deny:(\S+)", note)
            if m:
                return (
                    f"条件に合わない人は転送先 `{m.group(1)}` の flash（error）で表す",
                    False,
                )
            return ("該当なし（この役割は見られる）", False)
        if state in states:
            return (NEED, True)
        return (NA_REASON[state], False)
    if kind == "deny":
        if state == "denied":
            return (f"転送先 `{note}` の flash（error）で表す", False)
        return ("該当なし（画面に入れない）", False)
    if kind == "403":
        if state == "denied":
            return ("共通のエラー画面（403）で表す", False)
        return ("該当なし（画面に入れない）", False)
    if kind == "login":
        if state == "denied":
            return ("ログイン画面へ転送（warning の flash）で表す", False)
        return ("該当なし（ログイン画面へ転送）", False)
    if kind == "na":
        return (f"該当なし（{note}）", False)
    raise ValueError(f"役割の書き方が違う: {role_rule!r}")


def build_matrix(routes, access) -> tuple[str, dict]:
    by_ep = {r["endpoint"]: r for r in access["routes"]}
    found = {ep for ep, _, _ in routes}
    missing = sorted(found - set(by_ep))
    extra = sorted(set(by_ep) - found)
    if missing or extra:
        raise SystemExit(
            f"route-access.json とルートが食い違う。足りない: {missing} / 余分: {extra}"
        )

    n_rules = sum(len(r) for _, r, _ in routes)
    screens = [(ep, rules, m) for ep, rules, m in routes if by_ep[ep].get("template")]
    no_screen = [
        (ep, rules, m) for ep, rules, m in routes if not by_ep[ep].get("template")
    ]
    total = need = 0
    blocks = []
    for ep, rules, methods in screens:
        a = by_ep[ep]
        lines = [
            f"### `{ep}` — {', '.join(f'`{r}`' for r in rules)}（{'・'.join(methods)}）",
            "",
            f"テンプレート: `app/templates/{a['template']}`",
            "",
        ]
        lines.append("| 役割 | " + " | ".join(s for _, s in STATES) + " |")
        lines.append("|---|" + "---|" * len(STATES))
        for rk, rname in ROLES:
            row = []
            for sk, _ in STATES:
                text, is_need = cell(a["roles"][rk], sk, a.get("states", []))
                row.append(text)
                total += 1
                need += is_need
            lines.append(f"| {rname} | " + " | ".join(row) + " |")
        blocks.append("\n".join(lines))

    templates = sorted({by_ep[ep]["template"] for ep, _, _ in screens})
    stats = {
        "rules": n_rules,
        "endpoints": len(routes),
        "screens": len(screens),
        "templates": len(templates),
        "cells": total,
        "need": need,
    }

    md = [
        "# 画面の直積表（R-1）",
        "",
        "> 生成物。`python3 scripts/design/screen_matrix.py` で作り直す。"
        "役割の振る舞いを直すときは `docs/design/route-access.json` を直す。",
        "",
        "## 数",
        "",
        "| 項目 | 数 |",
        "|---|---|",
        f"| URL のルール（`@route`） | {n_rules} |",
        f"| エンドポイント（関数） | {len(routes)} |",
        f"| 画面を持つエンドポイント | {len(screens)} |",
        f"| 画面を持たないエンドポイント（POST の処理と JSON） | {len(no_screen)} |",
        f"| 画面のテンプレート（部品と base を除く） | {len(templates)} |",
        f"| 直積のマス（画面を持つエンドポイント × 役割5 × 状態5） | {total} |",
        f"| うち要デザイン（R2a で埋める） | {need} |",
        f"| うち該当なし（理由付き） | {total - need} |",
        "| 空きマス | 0 |",
        "",
        "R-1 は「すべてのマスにデザインか該当なしの理由がある」こと。R1 の時点では、要デザインのマスが R2a の入力になる。",
        "配色はライトだけ（ダークモードは v0.2 の対象外。§3.2）。",
        "",
        "## 共通の部品（すべての画面にかかる）",
        "",
        "| 部品 | 状態 | 備考 |",
        "|---|---|---|",
        "| `base.html` のナビ | 未ログイン / ログイン済み / 管理者 | 管理者だけユーザー管理が出る |",
        "| flash | success / error / warning / info / danger | "
        "画面を持たない処理と、権限なしの転送はすべてこれで表す。"
        "`danger` と `error` が混在している（`task.py` の作業時間とタイマーは `danger`） |",
        "| `errors/error.html` | 403 / 404 / 500 | 例外と `abort(403)` の共通画面 |",
        "| `project/_form.html`・`task/_form.html`・`task/_table.html` | — | "
        "部品。使う側の画面の中で表す |",
        "",
        "## 画面を持たないエンドポイント",
        "",
        "| エンドポイント | ルール | メソッド | 扱い |",
        "|---|---|---|---|",
    ]
    for ep, rules, methods in no_screen:
        md.append(
            f"| `{ep}` | {', '.join(f'`{r}`' for r in rules)} | "
            f"{'・'.join(methods)} | {by_ep[ep].get('note', '')} |"
        )
    md += [
        "",
        "## R1 で見つけた、デザインの前に決めたいこと",
        "",
        "- `user.view_user`（`/user/<id>`）にガードが無く、"
        "ログイン済みなら誰でも他人の詳細を見られる。v0.1 からの振る舞いで、教材もこの前提。"
        "直すかは U-5 で決める（直すなら Day25 の作り直しに入る）",
        "- flash のカテゴリに `error` と `danger` が混在している。"
        "配布 CSS でどちらも同じ見た目にするか、`app/` を揃えるかを R2a で決める",
        "- `project.list_projects` は管理者でも自分がメンバーのものしか出ない。管理者の空の状態の文言をデザインで扱う",
        "",
        "## 画面ごとの直積",
        "",
    ]
    md.append("\n\n".join(blocks))
    return "\n".join(md) + "\n", stats


def strip_code(md: str) -> list[str]:
    out, fence = [], False
    for line in md.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
            continue
        if not fence:
            out.append(line)
    return out


def is_terminal_shot(name: str) -> bool:
    return name.startswith(TERMINAL_PREFIXES) or bool(TERMINAL_RE.match(name))


def build_impact(budget, screens_by_template) -> tuple[str, list[dict]]:
    rows = []
    first_day: dict[str, int] = {}
    for d in budget["days"]:
        for f in d["files"]:
            p = f["path"]
            if p.startswith("app/templates/") and p not in first_day:
                first_day[p] = d["day"]
    for d in budget["days"]:
        n = d["day"]
        md_path = next(MATERIAL.glob(f"day{n:02d}_*.md"))
        text = md_path.read_text(encoding="utf-8")
        prose = strip_code(text)
        shots_dir = MATERIAL / "screenshots" / f"day{n:02d}"
        shots = (
            sorted(p.name for p in shots_dir.glob("*.png"))
            if shots_dir.is_dir()
            else []
        )
        app_shots = [s for s in shots if not is_terminal_shot(s)]
        tpl_lines = sum(
            f["lines"] for f in d["files"] if f["path"].startswith("app/templates/")
        )
        copy = d["copy_lines"]
        minutes = d["minutes_total"]
        left_lines = LIMITS["copy_lines"] - copy
        cap = min(copy // 10, left_lines)
        new_screens = sorted(t for t, day in first_day.items() if day == n)
        rows.append(
            {
                "day": n,
                "shots": len(shots),
                "app_shots": app_shots,
                "ui_lines": sum(1 for line in prose if UI_WORDS.search(line)),
                "tpl_refs": text.count("templates/"),
                "copy": copy,
                "tpl_lines": tpl_lines,
                "concepts": len(d["concepts"]),
                "files": d["file_count"],
                "minutes": minutes,
                "left_lines": left_lines,
                "left_minutes": LIMITS["minutes"] - minutes,
                "cap": cap,
                "tight": left_lines < 30 or minutes > LIMITS["minutes"],
                "new_screens": [t.removeprefix("app/templates/") for t in new_screens],
            }
        )

    tight = [r["day"] for r in rows if r["tight"]]
    affected = [r["day"] for r in rows if r["app_shots"] or r["day"] == 1]
    heavy = [r["day"] for r in rows if r["tpl_refs"] >= 9]
    md = [
        "# Day ごとの影響と余り（R1）",
        "",
        "> 生成物。`python3 scripts/design/screen_matrix.py` で作り直す。"
        "予算の値は `material/_meta/day-budget.json` の見積もり（実測で直すまでは見積もり）。",
        "",
        "## 要約",
        "",
        "- リデザインで作り直す Day（ブラウザの画面のスクショがある Day と、完成品ツアーを足す Day01）: "
        f"**{len(affected)} Day**（{', '.join(f'{d:02d}' for d in affected)}）",
        "- ブラウザの画面のスクショが無い Day: "
        + ", ".join(f"{r['day']:02d}" for r in rows if not r["app_shots"]),
        "- 余りが少ない Day（写経の余りが30行未満、または120分超）: "
        f"**{len(tight)} Day**（{', '.join(f'{d:02d}' for d in tight)}）",
        f"- 本文中の `templates/` の参照が9件以上の Day: {len(heavy)} Day"
        f"（{', '.join(f'{d:02d}' for d in heavy)}）",
        "- マークアップの増分の上限 = min(写経の行の10%, 200 − 写経の行)（§3.2 の規則②）。R2a のデザイン役にはこの列を渡す",
        "",
        "スクショの分け方: ファイル名の先頭が "
        "`flask-run`・`flask-shell`・`git-`・`repl-`・`shell-` "
        "などのものはターミナルの画面として除いた"
        "（一覧は `scripts/design/screen_matrix.py` の `TERMINAL_PREFIXES`）。"
        "UI に触れる文は、本文（コードブロックの外）で"
        "「ボタン・色・配置・カード・バッジ・アイコン」などに触れる行の数。",
        "",
        "## Day ごとの表",
        "",
        "| Day | スクショ（全/画面） | UI に触れる行 | `templates/` 参照 | "
        "写経の行（うちテンプレート） | 概念 | ファイル | 分 | 写経の余り | 分の余り | "
        "増分の上限 | 初めて作る画面 |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        mark = " ⚠" if r["tight"] else ""
        md.append(
            f"| {r['day']:02d}{mark} | {r['shots']}/{len(r['app_shots'])} | "
            f"{r['ui_lines']} | {r['tpl_refs']} | {r['copy']}（{r['tpl_lines']}） | "
            f"{r['concepts']} | {r['files']} | {r['minutes']} | "
            f"{r['left_lines']} | {r['left_minutes']} | {r['cap']} | "
            f"{', '.join(f'`{s}`' for s in r['new_screens']) or '—'} |"
        )
    md += ["", "## 撮り直す画面のスクショ（Day ごと）", ""]
    for r in rows:
        if r["app_shots"]:
            md.append(
                f"- Day{r['day']:02d}: {', '.join(f'`{s}`' for s in r['app_shots'])}"
            )
    md += [
        "",
        "## まだ見積もりの Day（R1 で実測する予定だったもの）",
        "",
        "Day01（完成品ツアー）・Day29（HTMX の案 A）・Day30（着せ替え）の増分は、"
        "まだ本文に入れていないので上の表には入っていない。"
        "§3.2 の見積もりは Day01 約118分・Day29 約125〜135分・Day30 約114分。"
        "本文に入れた時点で day-budget.json に足して作り直す。",
    ]
    return "\n".join(md) + "\n", rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    routes = scan_routes()
    access = json.loads(ACCESS.read_text(encoding="utf-8"))
    budget = json.loads(BUDGET.read_text(encoding="utf-8"))
    matrix, stats = build_matrix(routes, access)
    impact, _ = build_impact(budget, None)
    if args.check:
        stale = [
            p.name
            for p, body in ((OUT_MATRIX, matrix), (OUT_IMPACT, impact))
            if not p.is_file() or p.read_text(encoding="utf-8") != body
        ]
        if stale:
            print(
                f"生成物が古い: {stale}。python3 scripts/design/screen_matrix.py で作り直す",
                file=sys.stderr,
            )
            return 1
        print(f"OK {stats}")
        return 0
    OUT_MATRIX.write_text(matrix, encoding="utf-8")
    OUT_IMPACT.write_text(impact, encoding="utf-8")
    print(
        f"wrote {OUT_MATRIX.relative_to(ROOT)} {OUT_IMPACT.relative_to(ROOT)} {stats}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
