#!/usr/bin/env python3
"""check_zip_reference.py の退行テスト。

止めるもの（ZIP に入らない置き場と見比べさせる）と、止めてはいけないもの
（ZIP に入らない旨を添えてある／照合ではなく作成の指示／ZIP に入るファイルとの
照合／コードブロックの中）の両方を置く。

ZIP の中身は scaffold-manifest.json と Makefile の zip-export で決まる（Phase 3.7 から Day0 の scaffold だけ。
`prompt/`・`render.yaml`・`AGENTS.md`・完成品の `app/routes/`・`config.py`・`README.md` は入らず、
配布の `app/seed.py`・`pyproject.toml` と、stub の `app/templates/base.html` は入る）。ZIP の定義を変えたら、ここの例も見直す。
"""

import contextlib
import io
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from check_zip_reference import find_refs, main  # noqa: E402

CASES: list[tuple[str, str, list[int]]] = [
    (
        "ZIP に無い置き場との照合を指示したら止める",
        "完成形は、このリポジトリの `prompt/agents/planner.md` と同じです。"
        "手元のコードと見比べてください。\n",
        [1],
    ),
    (
        "ZIP に入らない旨を添えてあれば通す",
        "見比べるときは、この1か所は違って当たり前だと思って読んでください。"
        "（配布用 ZIP に `prompt/` は入っていません）\n",
        [],
    ),
    (
        "照合ではなく作成の指示は通す",
        "まず `prompt` の中に `notes` フォルダを作ります。\n",
        [],
    ),
    (
        "ZIP に入るファイルとの照合は通す",
        "`app/seed.py` を開き、教材のコードと見比べます。\n",
        [],
    ),
    (
        "完成品のコード（写経のファイル）との照合は止める",
        "`app/routes/task.py` の完成形と見比べてください。\n",
        [1],
    ),
    (
        "ZIP に入らない直下のファイルも止める",
        "`render.yaml` と見比べて確認してください。\n",
        [1],
    ),
    (
        "コードブロックの中は対象外",
        "```bash\n# prompt/prompt.md と見比べてください\n```\n",
        [],
    ),
    (
        "ディレクトリ名だけの文は置き場を指さない",
        "完成版の prompt/ と見比べる必要はありません。\n",
        [],
    ),
    (
        "折り返しで別の行に落ちても同じ段落なら止める",
        "完成形は、このリポジトリの `prompt/prompt.md` と\n見比べて確認してください。\n",
        [1],
    ),
    (
        "折り返しの断りも段落全体で読む",
        "`prompt/prompt.md` と\n見比べてください。\n"
        "（配布用 ZIP に `prompt/` は入っていません）\n",
        [],
    ),
    (
        "空行で切れていれば別の段落として扱う",
        "`prompt/notes.md` を作ります。\n\n出来上がりを見比べて確認します。\n",
        [],
    ),
    (
        "隣り合う箇条書きは別の項目として扱う",
        "- `prompt/notes.md` を作る\n- 出来上がりを見比べて確認する\n",
        [],
    ),
    (
        "表の行をまたいで同居させない",
        "| Step 1 | ファイルを作る | `prompt/notes.md` |\n"
        "| Step 2 | 動きを見比べて確認する | - |\n",
        [],
    ),
    (
        "ZIP に入るテンプレートとの照合は通す",
        "`app/templates/base.html` を開き、教材のコードと見比べます。\n",
        [],
    ),
    (
        "照合を打ち消している文は通す",
        "`prompt/prompt.md` と見比べる必要はありません。\n",
        [],
    ),
    (
        "打ち消しの言い回しが変わっても通す",
        "`prompt/prompt.md` と見比べないでください。\n"
        "`render.yaml` と照合せずに進めます。\n"
        "`prompt/notes.md` と比較して確認する必要ありません。\n",
        [],
    ),
    (
        "折り返しで打ち消しが次の行に落ちても通す",
        "完成形を `prompt/prompt.md` と見比べる\n必要はありません。\n",
        [],
    ),
    (
        "断りは、その断りが名指しした置き場にだけ効く",
        "`prompt/a.md` は ZIP には入っていません。"
        "一方、`prompt/b.md` と見比べて確認してください。\n",
        [1],
    ),
    (
        "断りと同じ文に在る置き場は通す",
        "完成版の `prompt/a.md` と見比べたくなりますが、ZIP には入っていません。\n",
        [],
    ),
    (
        "`./` 付きの置き場も判定に載せる",
        "完成形は `./prompt/prompt.md` と見比べて確認してください。\n",
        [1],
    ),
    (
        "先頭 `/` 付きの置き場も判定に載せる",
        "完成形は `/render.yaml` と見比べて確認してください。\n",
        [1],
    ),
    (
        "リポジトリ名から書いた置き場も判定に載せる",
        "`redmine-clone/AGENTS.md` と見比べて確認してください。\n",
        [1],
    ),
    (
        "前置き付きでも ZIP に入るファイルなら通す",
        "`./app/seed.py` と見比べます。\n",
        [],
    ),
    (
        "コードブロックが段落を切る",
        "`prompt/prompt.md` を作ります。\n"
        "```bash\npoetry run flask run\n```\n"
        "出来上がりを見比べて確認します。\n",
        [],
    ),
    (
        "打ち消しのない照合はこれまでどおり止める",
        "`prompt/prompt.md` と見比べる必要はありません。\n\n"
        "`prompt/notes.md` と見比べて確認してください。\n",
        [3],
    ),
    (
        "照合先が別の文なら、作成の指示に出てくる置き場は挙げない",
        "`prompt/missing.md` を作ります。"
        "次に `pyproject.toml` と見比べて確認してください。\n",
        [],
    ),
    (
        "同じ段落に作成と照合が並んだら、照合の文の置き場だけ挙げる",
        "`prompt/a.md` を作ります。"
        "次に `prompt/b.md` と見比べて確認してください。\n",
        [1],
    ),
    (
        "同じ文に照合先が2つ並べば両方挙げる",
        "`prompt/a.md` と `prompt/b.md` を見比べて確認してください。\n",
        [1, 1],
    ),
    (
        "教材自身（material/）も ZIP に入らない",
        "`material/sample/Python基礎知識ガイド.md` と見比べて確認してください。\n",
        [1],
    ),
    (
        "HTML コメントの中の照合指示は読者に見えない",
        "<!-- `prompt/prompt.md` と見比べて確認してください。 -->\n",
        [],
    ),
]


def check_exit_code() -> tuple[int, int]:
    def run(args: list[str]) -> int:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return main(args)

    failed = 0
    cases = [
        ("照合の指示が残っていれば 1 を返す", "`prompt/prompt.md` と見比べてください。\n", 1),
        ("問題が無ければ 0 を返す", "`prompt/prompt.md` を作ります。\n", 0),
    ]
    for name, body, want in cases:
        with tempfile.TemporaryDirectory() as d:
            Path(d, "day05_x.md").write_text(body, encoding="utf-8")
            if run(["check_zip_reference.py", d]) != want:
                failed += 1
                print(f"  ❌ {name}")
    if run(["check_zip_reference.py", "/no/such/path"]) != 2:
        failed += 1
        print("  ❌ 見つからないパスで 2 を返さない")
    with tempfile.TemporaryDirectory() as d:
        if run(["check_zip_reference.py", d]) != 2:
            failed += 1
            print("  ❌ 対象0件で 2 を返さない")
    return failed, len(cases) + 2


def main_test() -> int:
    failed = 0
    for name, body, expected in CASES:
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "day05_x.md"
            p.write_text(body, encoding="utf-8")
            got = [i for _, i, _, _ in find_refs([p])]
        if sorted(got) != sorted(expected):
            failed += 1
            print(f"  ❌ {name}: 期待 {expected} / 実際 {got}")
    exit_failed, exit_total = check_exit_code()
    failed += exit_failed
    total = len(CASES) + exit_total
    if failed:
        print(f"❌ check_zip_reference 自己テスト {failed}/{total} 失敗")
        return 1
    print(f"✅ check_zip_reference 自己テスト {total}/{total} 合格")
    return 0


if __name__ == "__main__":
    sys.exit(main_test())
