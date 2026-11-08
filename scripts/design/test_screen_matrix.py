#!/usr/bin/env python3
"""screen_matrix.py の退行テスト。`python3 scripts/design/test_screen_matrix.py` で動く。

止めるもの: route-access.json と app/routes の食い違い、役割の書き方の誤り、生成物の古さ。
止めてはいけないもの: 「担当者だけ」のように同じ役割の一部だけが入れない画面（権限なしのマスを flash で表す）。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import json  # noqa: E402

from screen_matrix import ACCESS, build_matrix, cell, scan_routes  # noqa: E402

CELLS = [
    # (役割の振る舞い, 状態, 持つ状態, 期待する文の頭, 要デザインか)
    ("show", "normal", [], "**要デザイン**", True),
    ("show", "empty", ["empty"], "**要デザイン**", True),
    ("show", "empty", [], "該当なし（一覧", False),
    ("show", "loading", [], "該当なし（HTMX", False),
    ("show", "denied", [], "該当なし（この役割は見られる）", False),
    (
        "show:担当者だけ。それ以外は deny:task.detail",
        "denied",
        [],
        "条件に合わない人は転送先 `task.detail`",
        False,
    ),
    ("deny:project.detail", "denied", [], "転送先 `project.detail`", False),
    ("deny:project.detail", "normal", [], "該当なし（画面に入れない）", False),
    ("403", "denied", [], "共通のエラー画面（403）", False),
    ("login", "denied", [], "ログイン画面へ転送（warning", False),
    ("na:対象が無い画面", "normal", [], "該当なし（対象が無い画面）", False),
]


def main() -> int:
    fails = 0
    for rule, state, states, head, need in CELLS:
        text, is_need = cell(rule, state, states)
        if not text.startswith(head) or is_need != need:
            print(f"FAIL cell({rule!r}, {state!r}) -> {text!r} {is_need}")
            fails += 1
    try:
        cell("allow", "normal", [])
        print("FAIL 知らない書き方を通した")
        fails += 1
    except ValueError:
        pass

    routes = scan_routes()
    access = json.loads(ACCESS.read_text(encoding="utf-8"))
    _, stats = build_matrix(routes, access)
    # プラン §3.2 の「ルート41本」と、画面25（task.list_tasks と my_tasks は同じテンプレート）
    if stats["rules"] != 41 or stats["screens"] != 25:
        print(
            f"FAIL 数が変わった: {stats}（ルートを足したら route-access.json とプランの数を直す）"
        )
        fails += 1

    broken = {"routes": [r for r in access["routes"] if r["endpoint"] != "task.detail"]}
    try:
        build_matrix(routes, broken)
        print("FAIL route-access.json にルートが足りないのを通した")
        fails += 1
    except SystemExit as e:
        if "task.detail" not in str(e):
            print(f"FAIL 足りないルートの名前が出ない: {e}")
            fails += 1

    print("OK" if fails == 0 else f"{fails} 件失敗")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
