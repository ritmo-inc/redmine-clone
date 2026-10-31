#!/usr/bin/env python3
"""filepath 一致検査（プラン §3-2）。material-writing-gate.sh から、スキルを読んだセッションの
Day ファイルへの Write / Edit / MultiEdit のときだけ呼ばれる。

教材に載せるコードは作業ツリーの実ファイルから写す（AGENTS.md の恒久ルール）。それを機械で
確かめるのがこの検査で、照合先は reader-tree（`build/reader-tree`）の `day-NN-end` tag の
ツリー、tag が無ければ reader-tree の HEAD である。本体の `app/` は完成形なので、途中の Day の
コードとは一致しない。

前処理と判定の規則は material/_meta/fence-spec.md の §6 だけが定義で、実装は差し込みエンジン
（scripts/curriculum-qa/flask_snapshots.py の scan_fences・contained）を呼ぶ。ループとフックで
規則が割れないようにするため。

## やること

1. 入力の解析。Write は `content` 全体、Edit / MultiEdit は現ファイルに置換を当てて適用後の
   内容を組み立て直す。
2. filepath 付きブロックの抽出。Write は全ブロック、Edit / MultiEdit は変わった行に触れる
   ブロックだけ。
3. 対象 Day の特定（ファイル名の `dayNN_`）。
4. 照合先の解決。`day-NN-end`（無ければ HEAD）と、そこから `day-(NN-1)-end` までの間の commit。
5. 包含判定。(a) は全体一致、(b) は断片ごとの連続部分列。fence-spec に合わないブロックもここで落とす。

一致しないブロックが1つでもあれば deny する（permissionDecision）。

## 出力

- stdout: PreToolUse の JSON。deny のときは permissionDecision と理由、通るときは additionalContext に要約。
- ログ: `${TMPDIR:-/tmp}/redmine-clone-filepath-frame-<uid>.log` に1件1行の JSON。

## 契約

例外で落ちたときも deny する（判定できないまま通すと、手で打ったコードが黙って教材に入る）。
理由に例外の中身と、緊急停止（.claude/disable-material-writing-gate）を書く。
"""

from __future__ import annotations

import datetime
import difflib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(os.environ.get("ROOT") or os.environ.get("CLAUDE_PROJECT_DIR") or ".").resolve()
CURRICULUM = ROOT / "material" / "30days-curriculum"
READER_TREE = ROOT / "build" / "reader-tree"
DAY_FILE = re.compile(r"^day(\d{2})_.*\.md$")
LOG = Path(os.environ.get("TMPDIR", "/tmp")) / f"redmine-clone-filepath-frame-{os.getuid()}.log"

sys.path.insert(0, str(ROOT / "scripts" / "curriculum-qa"))
fs = None  # main() の中で読む。読めないときも下の例外処理で deny にするため


def apply_edits(before: str, edits: list[dict]) -> str | None:
    """Edit / MultiEdit の置換を順に当てる。当たらない置換があれば None（ツール側も失敗する）。"""
    text = before
    for e in edits:
        old = e.get("old_string", "")
        new = e.get("new_string", "")
        if old == "":
            # 新規ファイルへの Edit（old_string 空）は内容をそのまま置く。
            text = new if text == "" else text
            continue
        if old not in text:
            return None
        text = text.replace(old, new) if e.get("replace_all") else text.replace(old, new, 1)
    return text


def changed_lines(before: str, after: str) -> set[int]:
    """after 側で変わった行の番号（1始まり）。"""
    out: set[int] = set()
    sm = difflib.SequenceMatcher(a=before.splitlines(), b=after.splitlines(), autojunk=False)
    for tag, _i1, _i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        if j1 == j2:
            out.add(max(j1, 1))  # 削除だけのときは、削除位置の行を変わった行とみなす
        out.update(range(j1 + 1, j2 + 1))
    return out


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(READER_TREE), *args], capture_output=True, text=True, timeout=20)


def resolve_target(day: int) -> dict:
    """照合先を決める。day-NN-end tag（無ければ HEAD）と、前の Day の tag からそこまでの commit。"""
    if not (READER_TREE / ".git").exists():
        return {"ref": None, "commits": [], "status": "reader-tree がありません（python3 scripts/loop-runner/loop_runner.py init で作る）"}
    tag = f"day-{day:02d}-end"
    if git("rev-parse", "-q", "--verify", f"refs/tags/{tag}").returncode == 0:
        ref, status = tag, "tag"
    elif git("rev-parse", "-q", "--verify", "HEAD").returncode == 0:
        ref, status = "HEAD", f"tag {tag} が無いので HEAD"
    else:
        return {"ref": None, "commits": [], "status": "reader-tree に commit がありません"}
    head = git("rev-parse", ref).stdout.strip()
    commits = [head]
    prev = f"day-{day - 1:02d}-end"
    if day > 0 and git("rev-parse", "-q", "--verify", f"refs/tags/{prev}").returncode == 0:
        if git("merge-base", "--is-ancestor", prev, ref).returncode == 0:
            commits += [c for c in git("rev-list", f"{prev}..{ref}").stdout.split() if c != head]
    return {"ref": ref, "commits": commits, "status": status}


def judge(sc: fs.Scanned, target: dict) -> tuple[bool, str]:
    if sc.error is not None:
        return False, f"fence-spec に合いません: {sc.error}"
    assert sc.fence is not None
    if target["ref"] is None:
        return False, f"照合先がありません: {target['status']}"
    seen_file = False
    last = ""
    for c in target["commits"]:
        shown = git("show", f"{c}:{sc.fence.path}")
        if shown.returncode != 0:
            continue
        seen_file = True
        ok, why = fs.contained(sc.fence, shown.stdout)
        if ok:
            return True, f"{why}（{c[:10]}）"
        last = why
    if not seen_file:
        return False, f"照合先（{target['ref']}）に {sc.fence.path} がありません。reader-tree で先にコードを書いて commit します"
    return False, f"{last}。照合先（{target['ref']} と、この Day の Step の commit）と一致しません。reader-tree の実ファイルから写します"


def emit(record: dict, deny: bool, lines: list[str]) -> None:
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    out: dict = {"hookEventName": "PreToolUse"}
    if deny:
        out["permissionDecision"] = "deny"
        out["permissionDecisionReason"] = "\n".join(lines)
    else:
        out["additionalContext"] = "\n".join(lines)
    print(json.dumps({"hookSpecificOutput": out}, ensure_ascii=False))


def main() -> int:
    global fs
    import flask_snapshots as fs  # noqa: PLC0415

    payload = json.loads(sys.stdin.read() or "{}")
    tool = payload.get("tool_name", "")
    ti = payload.get("tool_input") or {}
    file_path = ti.get("file_path") or ""
    if tool not in ("Write", "Edit", "MultiEdit") or not file_path:
        return 0
    path = Path(file_path)
    if not path.is_absolute():
        path = ROOT / path
    path = path.resolve()
    if path.parent != CURRICULUM.resolve():
        return 0
    m = DAY_FILE.match(path.name)
    if not m:
        return 0
    day = int(m.group(1))

    before = path.read_text(encoding="utf-8") if path.is_file() else ""
    if tool == "Write":
        after = ti.get("content", "")
        touched = None  # Write は全ブロックを見る
    else:
        edits = ti.get("edits") if tool == "MultiEdit" else [ti]
        after = apply_edits(before, edits or [])
        if after is None:
            return 0
        touched = changed_lines(before, after)

    found = fs.scan_fences(after, path.name)
    if touched is not None:
        found = [b for b in found if any(b.start <= n <= b.end for n in touched)]

    target = resolve_target(day)
    judged = [(b, *judge(b, target)) for b in found]
    bad = [(b, why) for b, ok, why in judged if not ok]
    record = {
        "time": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "session_id": payload.get("session_id"),
        "tool": tool,
        "file": str(path.relative_to(ROOT)),
        "day": day,
        "target": {"ref": target["ref"], "status": target["status"], "commits": len(target["commits"])},
        "blocks": [{"start": b.start, "end": b.end, "path": b.target, "ok": ok, "why": why} for b, ok, why in judged],
        "judgement": "deny" if bad else "allow",
    }
    head = [
        f"[filepath 一致検査] {tool} {record['file']}（Day {day:02d}）",
        f"照合先: {target['ref'] or 'なし'}（{target['status']}）、対象ブロック {len(found)} 件",
    ]
    if bad:
        lines = head + [f"- L{b.start}-{b.end} {b.target}: {why}" for b, why in bad] + [
            "",
            "教材のコードは reader-tree（build/reader-tree）の実ファイルから写します（fence-spec §6）。",
            "過去の Day を直すときは、reader-tree で Step を直し、後続の Day を rebase して tag を打ち直してから教材を直します。",
        ]
        emit(record, True, lines)
        return 0
    if found:
        emit(record, False, head + [f"- L{b.start}-{b.end} {b.target}: {why}" for b, _ok, why in judged])
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001 — 判定できないまま通さない（契約）
        msg = f"[filepath 一致検査] 検査が例外で止まりました: {exc!r}"
        print(msg, file=sys.stderr)
        try:
            with LOG.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"error": msg}, ensure_ascii=False) + "\n")
        except OSError as log_error:
            print(f"[filepath 一致検査] ログにも書けません: {log_error!r}", file=sys.stderr)
        reason = msg + "\n検査を直すまで止める場合は .claude/disable-material-writing-gate を作ります（同じチェックアウトの他セッションにも効きます）。"
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}, ensure_ascii=False))
        sys.exit(0)
