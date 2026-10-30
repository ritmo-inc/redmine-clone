#!/usr/bin/env python3
"""`make zip-export` が作る ZIP と、sale_package の予測が一致することを確かめる退行テスト。

移植元（姉妹教材）の test_build_zip は `scripts/build-zip.sh` を前提にしていた。redmine-clone の
配布用 ZIP は `Makefile` の `zip-export` が作るので、それを実際に走らせて確かめる。

作業ツリーでは走らせない。`zip -r .` は追跡外のファイル（`.venv` や `instance/site.db`）まで
拾うので、作業ツリーの状態で結果が変わる。`git archive HEAD` で取り出したきれいな
コピーの中で `make zip-export` を走らせ、`unzip -Z1` の一覧と、同じコピーのファイル一覧に
sale_package の除外規則を当てた予測とを突き合わせる。

ZIP の中身が正しいか（完成品を入れてよいか）はここでは問わない。それは Phase 3.7 で
ZIP を設計し直すときの問いで、ここは「検査側の ZIP の読み方が、実際の zip と同じか」だけを見る。
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from sale_package import (  # noqa: E402
    REPO_ROOT,
    exclude_patterns,
    predict_entries,
)

ZIP_NAME = "dist/redmine-clone.zip"


def _files_under(root: Path) -> list[str]:
    return sorted(
        str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() or p.is_symlink()
    )


def main() -> int:
    for tool in ("git", "make", "zip", "unzip"):
        if shutil.which(tool) is None:
            print(f"❌ {tool} がありません（この検査は実際に ZIP を作って確かめる）")
            return 1

    with tempfile.TemporaryDirectory() as d:
        copy = Path(d) / "repo"
        copy.mkdir()
        archive = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "archive", "--format=tar", "HEAD"],
            check=True, capture_output=True,
        ).stdout
        subprocess.run(["tar", "-x", "-C", str(copy)], input=archive, check=True)

        before = _files_under(copy)
        patterns = exclude_patterns(copy / "Makefile", copy)
        predicted = predict_entries(before, patterns)

        built = subprocess.run(
            ["make", "-s", "zip-export"], cwd=copy, capture_output=True, text=True,
        )
        if built.returncode != 0:
            print("❌ make zip-export が失敗しました")
            print(built.stdout[-2000:], built.stderr[-2000:])
            return 1
        listing = subprocess.run(
            ["unzip", "-Z1", str(copy / ZIP_NAME)], check=True, capture_output=True, text=True,
        ).stdout.splitlines()
        actual = sorted(e for e in listing if not e.endswith("/"))

    failed = 0
    only_actual = sorted(set(actual) - set(predicted))
    only_predicted = sorted(set(predicted) - set(actual))
    if only_actual:
        failed += 1
        print(f"❌ 予測に無いのに ZIP に入った {len(only_actual)} 件（sale_package の除外規則が広すぎる）")
        for e in only_actual[:20]:
            print(f"   + {e}")
    if only_predicted:
        failed += 1
        print(f"❌ 予測では入るのに ZIP に無い {len(only_predicted)} 件（sale_package の除外規則が狭すぎる）")
        for e in only_predicted[:20]:
            print(f"   - {e}")

    # 除外が効いていることを、Makefile の宣言どおりの代表で確かめる。
    # 予測と実物が両方とも空になる壊れ方（zip が何も入れない）を、一致だけでは捕まえられない。
    for must_out in ("AGENTS.md", "Makefile", "render.yaml"):
        if must_out in actual:
            failed += 1
            print(f"❌ Makefile で除外しているのに ZIP に入った: {must_out}")
    if not any(e.startswith("material/") for e in before):
        failed += 1
        print("❌ 取り出したコピーに material/ が無い（git archive の取り出しを疑う）")
    if any(e.startswith("material/") for e in actual):
        failed += 1
        print("❌ material/ が ZIP に入った")
    if "README.md" not in actual:
        failed += 1
        print("❌ README.md が ZIP に入っていない")

    total = 6
    if failed:
        print(f"❌ build_zip 自己テスト {failed}/{total} 失敗（ZIP {len(actual)} 件 / 予測 {len(predicted)} 件）")
        return 1
    print(f"✅ build_zip 自己テスト {total}/{total} 合格（ZIP {len(actual)} 件と予測が一致）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
