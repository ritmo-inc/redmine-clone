#!/usr/bin/env python3
"""`make zip-export` が作る ZIP と、sale_package の予測が一致することを確かめる退行テスト。

移植元（姉妹教材）の test_build_zip は `scripts/build-zip.sh` を前提にしていた。redmine-clone の
配布用 ZIP は `Makefile` の `zip-export` が作る。Phase 3.7 から zip-export は scripts/build-scaffold.sh で
Day0 の scaffold を作り、その中身だけを固める。それを実際に走らせて確かめる。

作業ツリーでは走らせない。作業ツリーには追跡外のファイル（`.venv` や `instance/site.db`）があり、
手元の状態で結果が変わる。`git archive HEAD` で取り出したきれいなコピーに git の索引を作り直し
（build-scaffold.sh は `git ls-files` で区分を確かめる）、その中で `make zip-export` を2回走らせる。

見ること:
1. `unzip -Z1` の一覧と、sale_package の予測（manifest の Day0 のファイルから Makefile の -x を引いたもの）が一致する
2. 完成品（写経のファイル・tests/）と作者の道具（AGENTS.md・.agents・scripts/curriculum-qa・material）が入っていない
3. 配布のファイルが全部入り、stub の base.html はナビの項目を抜いた形で入っている
4. 2回作った ZIP が1バイトも違わない
5. ZIP の中のどのファイルにも、manifest の forbidden_in_day0 の語（作者の個人情報・作者の道具の名前）が無い
"""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import scaffold_manifest  # noqa: E402
from sale_package import (  # noqa: E402
    REPO_ROOT,
    exclude_patterns,
    predict_entries,
    scaffold_entries,
)

ZIP_NAME = "dist/redmine-clone.zip"
MUST_OUT_PREFIX = ("AGENTS.md", ".agents/", "scripts/", "material/", "tests/", "app/routes/", ".venv/", "README.md", "render.yaml")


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
        # .gitignore に当たるのに tracked のファイル（.vscode/ など）も索引に戻すので -f を付ける
        subprocess.run(["git", "init", "-q", str(copy)], check=True)
        subprocess.run(["git", "-C", str(copy), "add", "-A", "-f"], check=True)
        # build-scaffold.sh は commit していない変更があると止まる（書きかけを ZIP に入れないため）
        git = ["git", "-C", str(copy), "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false"]
        subprocess.run([*git, "commit", "-q", "--no-gpg-sign", "-m", "archive"], check=True)

        patterns = exclude_patterns(copy / "Makefile", copy)
        predicted = predict_entries(list(scaffold_entries(copy)), patterns)
        _, budget, classes, _ = scaffold_manifest.load_all(copy)
        owner, _ = scaffold_manifest.cdb.line_owner(budget, copy)
        distributed = sorted(p for p, e in classes.items() if e["category"] == "配布")
        stubs = {p: scaffold_manifest.day0_content(copy, p, e, owner) for p, e in classes.items() if e.get("day0") == "stub"}
        written = sorted(p for p, e in classes.items() if e["category"] == "写経" and e.get("day0") != "stub")

        digests = []
        actual: list[str] = []
        stub_bytes: dict[str, bytes] = {}
        forbidden = [str(w).lower() for w in scaffold_manifest.load_json(copy / scaffold_manifest.MANIFEST_REL)["meta"]["forbidden_in_day0"]]
        found: list[str] = []
        for _ in range(2):
            built = subprocess.run(["make", "-s", "zip-export"], cwd=copy, capture_output=True, text=True)
            if built.returncode != 0:
                print("❌ make zip-export が失敗しました")
                print(built.stdout[-2000:], built.stderr[-2000:])
                return 1
            zip_path = copy / ZIP_NAME
            digests.append(hashlib.sha256(zip_path.read_bytes()).hexdigest())
            listing = subprocess.run(["unzip", "-Z1", str(zip_path)], check=True, capture_output=True, text=True).stdout.splitlines()
            actual = sorted(e for e in listing if not e.endswith("/"))
            for p in stubs:
                stub_bytes[p] = subprocess.run(["unzip", "-p", str(zip_path), p], capture_output=True).stdout
            found = []
            for p in actual:
                text = subprocess.run(["unzip", "-p", str(zip_path), p], capture_output=True).stdout.decode("utf-8", "replace").lower()
                found += [f"{p}: {w}" for w in forbidden if w in text]

    failed: list[str] = []
    only_actual = sorted(set(actual) - set(predicted))
    only_predicted = sorted(set(predicted) - set(actual))
    if only_actual:
        failed.append(f"予測に無いのに ZIP に入った {len(only_actual)} 件: {only_actual[:10]}")
    if only_predicted:
        failed.append(f"予測では入るのに ZIP に無い {len(only_predicted)} 件: {only_predicted[:10]}")
    leaked = sorted(e for e in actual if e.startswith(MUST_OUT_PREFIX) or e == ".git" or e.startswith(".git/"))
    if leaked:
        failed.append(f"入ってはいけないものが ZIP に入った: {leaked[:10]}")
    answers = sorted(set(actual) & set(written))
    if answers:
        failed.append(f"写経のファイル（完成品）が ZIP に入った: {answers[:10]}")
    missing = sorted(set(distributed) - set(actual))
    if missing:
        failed.append(f"配布のファイルが ZIP に無い: {missing}")
    for p, want in stubs.items():
        if stub_bytes.get(p) != want:
            failed.append(f"{p} が Day0 の stub と違う（完成品のナビが入ったか、作り方が変わった）")
    if not distributed:
        failed.append("manifest の配布が0件（取り出したコピーの読み方を疑う）")
    if found or not forbidden:
        failed.append(f"作者の個人情報・道具の名前が ZIP に残っている（または forbidden_in_day0 が空）: {found[:10]}")
    if len(set(digests)) != 1:
        failed.append(f"2回作った ZIP が違う: {digests}")

    total = 8
    for f in failed:
        print(f"❌ {f}")
    if failed:
        print(f"❌ build_zip 自己テスト {len(failed)}/{total} 失敗（ZIP {len(actual)} 件 / 予測 {len(predicted)} 件）")
        return 1
    print(f"✅ build_zip 自己テスト {total}/{total} 合格（ZIP {len(actual)} 件と予測が一致、配布 {len(distributed)} 件、2回とも同じ ZIP）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
