#!/usr/bin/env python3
"""progress.json に1つの Day の記録を足す（並行で書く書き手どうしが上書きし合わないため）。

progress.json は全 Day で1ファイルなので、2人が「読む → 直す → 書く」を同時に行うと、後に書いた人が先の人の記録を消す。
ここでは build/locks/commit.lock の flock の中で読み・混ぜ・書き・commit までを行う（commit-lock.sh・loop_runner.py と同じ lock）。
書き手が触れてよいのは自分の Day の3か所だけにする。phase・next・decision のような全体の欄は統合担当が直す。

  steps.NN                     その Day の Step の一覧（置き換え）
  gates.NN                     その Day のゲートの記録（キーごとに混ぜる。入れ子の dict も混ぜ、list は置き換え）
  reader_tree.days.NN.material_commit   教材の commit

使い方:
  progress_update.py --day 6 --patch patch.json [--commit-msg-file msg.txt]
    patch.json は {"steps": [...], "gates": {...}, "material_commit": "abc1234"} の形（どれも省ける）。
    --commit-msg-file を渡すと、同じ lock の中で progress.json だけを commit する。
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import loop_runner as lr  # noqa: E402

ALLOWED = {"steps", "gates", "material_commit"}


def merge(base: dict[str, Any], patch: dict[str, Any]) -> dict[str, Any]:
    out = dict(base)
    for k, v in patch.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = merge(out[k], v)
        else:
            out[k] = v
    return out


def apply_patch(data: dict[str, Any], day: int, patch: dict[str, Any]) -> dict[str, Any]:
    extra = set(patch) - ALLOWED
    if extra:
        raise lr.LoopError(f"書き手が書けるのは {sorted(ALLOWED)} だけです。{sorted(extra)} は統合担当が直します")
    key = f"{day:02d}"
    if "steps" in patch:
        if not isinstance(patch["steps"], list):
            raise lr.LoopError("steps は Step の list で渡します")
        data.setdefault("steps", {})[key] = patch["steps"]
    if "gates" in patch:
        if not isinstance(patch["gates"], dict):
            raise lr.LoopError("gates は dict で渡します")
        gates = data.setdefault("gates", {})
        gates[key] = merge(gates.get(key, {}), patch["gates"])
    if "material_commit" in patch:
        days = data.setdefault("reader_tree", {}).setdefault("days", {})
        if key not in days:
            raise lr.LoopError(f"reader_tree.days に Day {key} がありません（reader-tree の snapshot が先です）")
        days[key]["material_commit"] = patch["material_commit"]
    return data


def update(day: int, patch: dict[str, Any], msg_file: Path | None, progress: Path | None = None) -> None:
    path = progress or lr.PROGRESS
    with lr.repo_lock("commit"):
        data = json.loads(path.read_text(encoding="utf-8"))
        data = apply_patch(data, day, patch)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if msg_file is not None:
            repo = path.parent
            rel = path.name
            subprocess.run(["git", "-C", str(repo), "add", "--", rel], check=True)
            r = subprocess.run(["git", "-C", str(repo), "commit", "-q", "-F", str(msg_file.resolve()), "--only", "--", rel], capture_output=True, text=True)
            if r.returncode != 0:
                raise lr.LoopError(f"progress.json の commit が rc={r.returncode}: {(r.stdout + r.stderr).strip()[-400:]}")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--day", type=int, required=True)
    ap.add_argument("--patch", required=True)
    ap.add_argument("--commit-msg-file")
    args = ap.parse_args(argv[1:])
    try:
        patch = json.loads(Path(args.patch).read_text(encoding="utf-8"))
        update(args.day, patch, Path(args.commit_msg_file) if args.commit_msg_file else None)
    except (lr.LoopError, json.JSONDecodeError, subprocess.CalledProcessError) as e:
        print(f"❌ {e}")
        return 1
    print(f"✅ progress.json の Day {args.day:02d} を更新しました" + ("（commit 済み）" if args.commit_msg_file else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
