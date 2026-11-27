#!/usr/bin/env python3
"""差し込みエンジン（flask_snapshots.py）の退行テスト。規則は material/_meta/fence-spec.md。

小さなツリーに (a) ファイル全体と (b) アンカー（置き換え・後に追加・前に追加・import に追加・block・ファイル全体）を当て、
期待した中身になることを見る。当てられない形（無い単位・無いファイル・同じ名前が2つ・文脈の行が2回現れる・
省略記号の置き場所の誤り・filepath 行が1行目に無い・言語の無いブロック）が、黙って当たらずに FenceError になることも見る。
最後に作業ツリーの日割りで、Day0 の scaffold に Day1〜29 の生成フェンスを当てると app/ と1バイトも違わないことを見る。
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))
import flask_snapshots as fs  # noqa: E402

results: list[tuple[str, bool, str]] = []


def case(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))


def md(*blocks: tuple[str, str]) -> str:
    return "\n".join(f"説明\n\n```{lang}\n{body}\n```\n" for lang, body in blocks)


def run(tree: Path, text: str) -> None:
    fs.apply_fences(tree, fs.parse_fences(text, "dayXX.md"))


def raises(name: str, fn: Callable[[], object], want: str) -> None:
    try:
        fn()
    except fs.FenceError as e:
        case(name, want in str(e), f"メッセージ: {e}")
        return
    case(name, False, "FenceError になりませんでした")


PY0 = """import os

from flask import Flask


db = None


def create_app():
    app = Flask(__name__)
    return app


class User:
    name = "x"

    def hello(self):
        return "hi"
"""

TPL0 = """{% extends "base.html" %}
{% block title %}一覧{% endblock %}
{% block content %}
<h1>一覧</h1>
<p>本文</p>
{% endblock %}
"""


def fresh(d: str) -> Path:
    tree = Path(tempfile.mkdtemp(dir=d))
    (tree / "app/templates/x").mkdir(parents=True)
    (tree / "app/models").mkdir(parents=True)
    (tree / "app/__init__.py").write_text(PY0, encoding="utf-8")
    (tree / "app/templates/x/list.html").write_text(TPL0, encoding="utf-8")
    return tree


def main() -> int:
    with tempfile.TemporaryDirectory() as d:
        # (a) ファイル全体
        t = fresh(d)
        run(t, md(("python", "# filepath: app/models/user.py\nclass User:\n    pass")))
        case("(a) 新しいファイルを作る", (t / "app/models/user.py").read_text() == "class User:\n    pass\n")
        run(t, md(("python", "# filepath: app/models/user.py\nclass User:\n    id = 1")))
        case("(a) 既にあるファイルを全体で置き換える", (t / "app/models/user.py").read_text() == "class User:\n    id = 1\n")

        # (b) 関数の置き換え（省略記号つき）
        t = fresh(d)
        run(t, md(("python", "# filepath: app/__init__.py\n# ◆ User を置き換え\nclass User:\n    # ...\n    def hello(self):\n        return \"hi\"\n\n    def bye(self):\n        return \"bye\"")))
        got = (t / "app/__init__.py").read_text()
        case(
            "(b) 置き換え: 省略記号は既にある行のまま残る",
            got.endswith('class User:\n    name = "x"\n\n    def hello(self):\n        return "hi"\n\n    def bye(self):\n        return "bye"\n'),
            got,
        )
        t = fresh(d)
        run(t, md(("python", "# filepath: app/__init__.py\n# ◆ create_app を置き換え\ndef create_app():\n    app = Flask(__name__)\n    app.config['A'] = 1\n    return app")))
        got = (t / "app/__init__.py").read_text()
        case("(b) 置き換え: 省略記号なしは単位全体を置き換える", "    app = Flask(__name__)\n    app.config['A'] = 1\n    return app\n" in got, got)
        # 後に追加・前に追加（空行は隣の単位との間から取る）
        t = fresh(d)
        run(t, md(("python", "# filepath: app/__init__.py\n# ◆ create_app の後に追加\ndef helper():\n    return 1\n# ◆ User.hello の後に追加\n    def bye(self):\n        return 'bye'\n# ◆ db の前に追加\nBASE = 1")))
        got = (t / "app/__init__.py").read_text()
        case("(b) 後に追加: モジュール直下は2行空ける", "    return app\n\n\ndef helper():\n    return 1\n\n\nclass User:" in got, got)
        case("(b) 後に追加: クラスの中は1行空ける", '        return "hi"\n\n    def bye(self):\n        return \'bye\'\n' in got, got)
        case("(b) 前に追加: 空行は前の単位との間の数", "from flask import Flask\n\n\nBASE = 1\n\n\ndb = None" in got, got)

        # import に追加
        t = fresh(d)
        run(t, md(("python", "# filepath: app/__init__.py\n# ◆ import に追加\nimport os\nimport re\n# ...\nfrom flask import Flask\nfrom flask_login import LoginManager")))
        got = (t / "app/__init__.py").read_text()
        case("import に追加: 足場の後ろへ1行ずつ合流する", got.startswith("import os\nimport re\n\nfrom flask import Flask\nfrom flask_login import LoginManager\n\n\ndb"), got)
        t = fresh(d)
        run(t, md(("python", "# filepath: app/__init__.py\n# ◆ import に追加\nimport json\nimport os")))
        got = (t / "app/__init__.py").read_text()
        case("import に追加: 足場より前の行は足場の直前に入る", got.startswith("import json\nimport os\n\nfrom flask"), got)
        raises(
            "import に追加: 足場が無ければエラー（位置が決まらない）",
            lambda: run(fresh(d), md(("python", "# filepath: app/__init__.py\n# ◆ import に追加\nimport json"))),
            "位置が決まらない",
        )
        raises(
            "import に追加: 別の位置に既にある import はエラー（二重）",
            lambda: run(fresh(d), md(("python", "# filepath: app/__init__.py\n# ◆ import に追加\nfrom flask import Flask\nimport os"))),
            "二重の import",
        )

        # Jinja の block とファイル全体
        t = fresh(d)
        run(t, md(("jinja", "{# filepath: app/templates/x/list.html #}\n{# ◆ block content を置き換え #}\n{% block content %}\n<h1>一覧</h1>\n<a href=\"#\">新規</a>\n<p>本文</p>\n{# ... #}")))
        got = (t / "app/templates/x/list.html").read_text()
        case("(b) Jinja の block を置き換える", "<h1>一覧</h1>\n<a href=\"#\">新規</a>\n<p>本文</p>\n{% endblock %}" in got, got)
        t = fresh(d)
        run(t, md(("jinja", "{# filepath: app/templates/x/list.html #}\n{# ◆ ファイルを書き換え（... の行は残す） #}\n{% extends \"base.html\" %}\n{% block head %}{% endblock %}\n{% block title %}一覧{% endblock %}\n{# ... #}")))
        got = (t / "app/templates/x/list.html").read_text()
        case("(b) ファイルを書き換え（先頭の断片と省略記号）", got.startswith('{% extends "base.html" %}\n{% block head %}{% endblock %}\n{% block title %}'), got)

        # エラーになる形
        raises("旧い「ファイル全体を置き換え」はエラー", lambda: fs.parse_fences(md(("python", "# filepath: app/x.py\n# ◆ ファイル全体を置き換え\nx = 1\n# ...")), "d"), "は使いません")
        raises("空白のある旧い形もエラー", lambda: fs.parse_fences(md(("python", "# filepath: app/x.py\n# ◆ ファイル全体 を置き換え\nx = 1\n# ...")), "d"), "は使いません")
        raises("省略記号の無い「ファイルを書き換え」はエラー", lambda: fs.parse_fences(md(("python", "# filepath: app/x.py\n# ◆ ファイルを書き換え（... の行は残す）\nx = 1")), "d"), "省略記号")
        raises("無い単位はエラー", lambda: run(fresh(d), md(("python", "# filepath: app/__init__.py\n# ◆ nothing を置き換え\ndef nothing():\n    pass"))), "見つかりません")
        raises("無い block はエラー", lambda: run(fresh(d), md(("jinja", "{# filepath: app/templates/x/list.html #}\n{# ◆ block side を置き換え #}\n{% block side %}{% endblock %}"))), "見つかりません")
        raises("アンカーで無いファイルはエラー", lambda: run(fresh(d), md(("python", "# filepath: app/routes/none.py\n# ◆ x を置き換え\nx = 1"))), "ファイルがまだありません")

        def dup() -> None:
            t2 = fresh(d)
            (t2 / "app/__init__.py").write_text(PY0 + "\n\ndef create_app():\n    return None\n", encoding="utf-8")
            run(t2, md(("python", "# filepath: app/__init__.py\n# ◆ create_app を置き換え\ndef create_app():\n    pass")))

        raises("同じ名前の単位が2つあればエラー（あいまい）", dup, "あいまい")

        def amb() -> None:
            t2 = fresh(d)
            (t2 / "app/__init__.py").write_text("def f():\n    a = 1\n    return a\n    b = 2\n    return a\n", encoding="utf-8")
            run(t2, md(("python", "# filepath: app/__init__.py\n# ◆ f を置き換え\ndef f():\n    # ...\n    return a")))

        raises("省略記号の直後の文脈が2回現れればエラー（あいまい）", amb, "あいまい")
        raises(
            "省略記号の隣が既にある行でなければエラー",
            lambda: run(fresh(d), md(("python", "# filepath: app/__init__.py\n# ◆ create_app を置き換え\ndef create_app():\n    # ...\n    new_line = 1"))),
            "見つかりません",
        )
        raises("印の無いブロックに省略記号はエラー", lambda: fs.parse_fences(md(("python", "# filepath: app/x.py\nx = 1\n# ...")), "d"), "省略記号は書けません")
        raises("後に追加に省略記号はエラー", lambda: fs.parse_fences(md(("python", "# filepath: app/x.py\n# ◆ x の後に追加\ny = 1\n# ...")), "d"), "省略記号は書けません")
        raises("filepath 行が1行目に無ければエラー", lambda: fs.parse_fences(md(("python", "x = 1\n# filepath: app/x.py")), "d"), "1行目")
        raises("言語の無い写経ブロックはエラー", lambda: fs.parse_fences(md(("", "# filepath: app/x.py\nx = 1")), "d"), "言語")
        raises("読めない印はエラー", lambda: fs.parse_fences(md(("python", "# filepath: app/x.py\n# ◆ x を消す\nx = 1")), "d"), "印の書式")
        raises("印が1行目に無ければエラー", lambda: fs.parse_fences(md(("python", "# filepath: app/x.py\nx = 1\n# ◆ x の後に追加\ny = 1")), "d"), "1行目")
        case("書き込み先でないブロックは読まない", fs.parse_fences(md(("text", "# filepath: 読み比べ用サンプル\nx")), "d") == [])

        # 書式の違う印・省略記号、filepath 行、改行、空行、構文（§2〜§5）
        P = "@bp.route('/')\ndef a():\n    x = 1\n    return x\n"
        J = "{% block content %}\nx\n{% endblock %}\n"

        def got(path: str, before: str | None, body: str, lang: str = "python") -> str:
            out = before
            for f in fs.parse_fences(f"```{lang}\n{body}\n```\n", "d"):
                out = fs.apply_text(f.path, out, f.sections)
            assert out is not None
            return out

        for name, path, before, body, lang, want in (
            ("Jinja のファイルに # の印", "app/templates/a.html", J, "{# filepath: app/templates/a.html #}\n# ◆ block content を置き換え\ny", "jinja", "印の書式"),
            ("Jinja のファイルに HTML の印", "app/templates/a.html", J, "{# filepath: app/templates/a.html #}\n<!-- ◆ block content を置き換え -->\ny", "jinja", "印の書式"),
            ("Python のファイルに Jinja の印", "app/x.py", "a = 1\n", "# filepath: app/x.py\n{# ◆ a を置き換え #}\na = 2", "python", "印の書式"),
            ("◆ の打ち間違い（◇）", "app/x.py", "a = 1\n", "# filepath: app/x.py\n# ◇ a を置き換え\na = 2", "python", "印の書式"),
            ("空白2つの省略記号", "app/x.py", P, "# filepath: app/x.py\n# ◆ a を置き換え\n@bp.route('/')\n#  ...\n    return x", "python", "省略記号は # ..."),
            ("… の省略記号", "app/x.py", P, "# filepath: app/x.py\n# ◆ a を置き換え\n@bp.route('/')\n# …\n    return x", "python", "省略記号は # ..."),
            ("Jinja の全体ブロックに # の省略記号", "app/templates/a.html", J, "{# filepath: app/templates/a.html #}\n<p>\n# ...\n</p>", "jinja", "省略記号は {# ... #}"),
            ("当てた結果が Python として読めない", "app/x.py", "def a():\n    return 1\n", "# filepath: app/x.py\n# ◆ a を置き換え\ndef a():\nreturn 1", "python", "Python として読めません"),
            ("置き換えでデコレータが全部消える", "app/x.py", P, "# filepath: app/x.py\n# ◆ a を置き換え\ndef a():\n    return 2", "python", "デコレータ"),
            ("省略記号だけの節", "app/x.py", P, "# filepath: app/x.py\n# ◆ a を置き換え\n# ...", "python", "省略記号のほかの行がありません"),
        ):
            raises(f"エラー: {name}", lambda path=path, before=before, body=body, lang=lang: got(path, before, body, lang), want)
        for name, text, want in (
            ("filepath の全角コロン", "```python\n# filepath：app/x.py\nx = 1\n```\n", "filepath 行が読めません"),
            ("filepath が ./ で始まる", "```python\n# filepath: ./app/x.py\nx = 1\n```\n", "./ や /"),
            ("# File: の行", "```python\n# File: app/x.py\nx = 1\n```\n", "filepath 行が読めません"),
            ("filepath 行の無い python のブロック", "```python\nx = 1\n```\n", "filepath 行がありません"),
            ("閉じていない写経のブロック", "```python\n# filepath: app/x.py\nx = 1\n", "閉じていません"),
        ):
            raises(f"エラー: {name}", lambda text=text: fs.parse_fences(text, "d"), want)
        case("CRLF の教材を当てても \\r を書き込まない", got("app/x.py", "def a():\n    return 1\n", "# filepath: app/x.py\r\n# ◆ a を置き換え\r\ndef a():\r\n    return 5") == "def a():\n    return 5\n")
        case("全体ブロックの末尾の空行と行末の空白は書き込まない", got("app/x.py", None, "# filepath: app/x.py\nx = 1   \n\n\n") == "x = 1\n")
        case("節の末尾の空行は数えない（空行はエンジンが決める）", got("app/x.py", "a = 1\n", "# filepath: app/x.py\n# ◆ a の後に追加\nb = 2\n\n\n# ◆ import に追加\nimport os") == "import os\n\na = 1\n\n\nb = 2\n")
        case("import の無いファイルへの import に追加は前後1行の空行", got("app/x.py", '"""doc"""\n\nx = 1\n', "# filepath: app/x.py\n# ◆ import に追加\nimport os") == '"""doc"""\n\nimport os\n\nx = 1\n', repr(got("app/x.py", '"""doc"""\n\nx = 1\n', "# filepath: app/x.py\n# ◆ import に追加\nimport os")))

        # 日割りからの生成でも、新しい印の条件（省略記号が1本以上）を守る
        dense_path = "app/x.py"
        dense_lines = ["a", "x", "b", "y", "c"]
        dense_owner = {i: (1 if line in {"x", "y"} else 0) for i, line in enumerate(dense_lines, 1)}
        dense_plan = fs.Plan({}, fs.REPO, {dense_path: dense_owner}, {dense_path: 0}, {dense_path: dense_lines}, {})
        dense_secs = fs.generate_file(dense_plan, dense_path, 1)
        dense_error = None
        try:
            fs.parse_fences("説明\n\n" + fs.render_fence(dense_path, dense_secs), "generated.md")
        except fs.FenceError as e:
            dense_error = str(e)
        case(
            "生成: 省略記号の無いファイル全体の置き換えは印の無いブロックへ倒す",
            [s.op for s in dense_secs] == ["whole"] and dense_error is None,
            f"sections={[(s.op, s.target, s.lines) for s in dense_secs]} parse_error={dense_error}",
        )

        sparse_lines = ["a", "x", "y", "z", "b", "c"]
        sparse_owner = {i: (1 if line in {"x", "y", "z"} else 0) for i, line in enumerate(sparse_lines, 1)}
        sparse_plan = fs.Plan({}, fs.REPO, {dense_path: sparse_owner}, {dense_path: 0}, {dense_path: sparse_lines}, {})
        sparse_secs = fs.generate_file(sparse_plan, dense_path, 1)
        sparse_error = None
        try:
            fs.parse_fences("説明\n\n" + fs.render_fence(dense_path, sparse_secs), "generated.md")
        except fs.FenceError as e:
            sparse_error = str(e)
        case(
            "生成: 省略記号のあるファイル全体の置き換えは新しい印のまま読める",
            [s.op for s in sparse_secs] == ["replace"]
            and sparse_secs[0].target == fs.WHOLE_FILE
            and any(fs.is_ellipsis(line, "hash") for line in sparse_secs[0].lines)
            and sparse_error is None,
            f"sections={[(s.op, s.target, s.lines) for s in sparse_secs]} parse_error={sparse_error}",
        )

        # 作業ツリーの日割りで一周する
        plan = fs.Plan.load()
        scaffold = Path(d) / "scaffold"
        fs.build_day0(fs.REPO, scaffold)
        problems = fs.roundtrip(plan, scaffold, Path(d) / "roundtrip")
        case("日割りの生成フェンスを Day0 に当てると各 Day のツリーと app/ になる", not problems, "\n".join(problems[:10]))

    failed = [r for r in results if not r[1]]
    for name, ok, detail in results:
        print(f"  {'✅' if ok else '❌'} {name}")
        if not ok:
            print("     " + detail.strip().replace("\n", "\n     ")[:1200])
    if failed:
        print(f"❌ flask_snapshots 自己テスト {len(failed)}/{len(results)} 失敗")
        return 1
    print(f"✅ flask_snapshots 自己テスト {len(results)}/{len(results)} 合格")
    return 0


if __name__ == "__main__":
    sys.exit(main())
