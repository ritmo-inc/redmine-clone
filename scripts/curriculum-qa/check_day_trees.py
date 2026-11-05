#!/usr/bin/env python3
"""日割り（material/_meta/day-budget.json）どおりに Day ごとのツリーを組み、その Day の終わりにアプリが動くかを見る。

check_day_budget.py は行数と上限を数えるが、組み上がったコードを動かしてはいない。日割りでは
「前の Day のファイルが後の Day の名前を import している」「Day N のテンプレートが Day N+2 のビューを
url_for で指している」「モデルを書いたのに create_app から import されず、flask db migrate が表を
見つけない」が、行数の合計を崩さずに起きる。どれも読者の手元では flask run が落ちるか、画面が 500 になる。

やること（写経のある Day ごと）:

1. ツリーを組む: days[].files の unit・range が指す行をその Day の行にし、Day N 以下の行だけを残す
   （空行は残す）。unit・range の無い whole はファイル全体がその Day。最初の Day が N より後のファイルは消す。
   配布物（distributed の typed_lines を持つ base.html）の、どの Day も書かない行は配布の骨組みとして残す。
   写経のファイルで、どの Day も書かない行があれば FATAL（ツリーが組めない）。
2. 起動と画面: create_app を一時ファイルの SQLite で作り、db があれば create_all。app/models/*.py の
   __tablename__ と db.Table の表が db.metadata に全部載っているか（載らない表は flask db migrate が作らない）。
   ユーザー・プロジェクト・タスク・コメントを、その Day にあるモデルだけで作り、未ログイン・管理者・
   メンバー・メンバー外の4人で GET のルートを全部開く。例外・500・テンプレートの未定義の名前を数える。
3. テスト: tests/ のうち @pytest.mark.day が N 以下のテストだけを回す（N 以下のテストが無いファイルは
   収集もしない。先頭の import が後の Day のモジュールを読むため）。
4. 最後の写経の Day のツリーが、作業ツリーの写経のファイルと1文字も違わないか（日割りが全行を覆っているか）。

使い方: python3 check_day_trees.py [--python 仮想環境の python] [--days 12,13] [--out build/day-trees]
Flask などが入った Python で動かす（既定は今の python）。ツリーは build/（.gitignore 済み）に作る。
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_day_budget as cdb  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
COPY = ("app", "tests", "config.py", "pytest.ini", "migrations")

# 4人（管理者・メンバー・メンバー外・未ログイン）とプロジェクト・タスク・コメントを、その Day にあるモデルだけで作る。
# 巡回（CRAWL）と loop-runner の verify_day（起動したアプリに入れるデータ）が同じものを使う。
# 呼び出し側で app_context の中から make_data(db, note) を呼ぶ
DATA = r'''
import traceback


def make_data(db, note):
    ids = {}
    users = {}

    def model(mod, name):
        try:
            return getattr(__import__(f"app.models.{mod}", fromlist=[name]), name, None)
        except ImportError:
            return None

    try:
        User = model("user", "User")
        Project = model("project", "Project")
        Task = model("task", "Task")
        Comment = model("comment", "Comment")
        if User is not None and hasattr(User, "set_password"):
            for who, admin in (("admin", True), ("member", False), ("outsider", False)):
                u = User()
                u.name, u.email, u.is_admin, u.is_active = who, f"{who}@example.com", admin, True
                u.set_password("testpass")
                db.session.add(u)
                db.session.flush()
                users[who] = u.id
            ids["user_id"] = users["member"]
        if Project is not None and users:
            p = Project()
            p.name, p.description, p.status, p.created_by = "Alpha", "first", "active", users["member"]
            if hasattr(Project, "members"):
                p.members.append(db.session.get(User, users["member"]))
            db.session.add(p)
            db.session.flush()
            ids["project_id"] = p.id
        if Task is not None and "project_id" in ids:
            t = Task()
            t.title, t.description, t.project_id = "Write report", "draft", ids["project_id"]
            t.created_by = t.assignee_id = users["member"]
            db.session.add(t)
            db.session.flush()
            ids["task_id"] = t.id
        if Comment is not None and "task_id" in ids:
            c = Comment()
            c.task_id, c.user_id, c.content = ids["task_id"], users["member"], "hello"
            db.session.add(c)
            db.session.flush()
            ids["comment_id"] = c.id
        db.session.commit()
    except Exception as e:
        note("データ作成", traceback.format_exception_only(e)[-1].strip())
    return ids, users
'''

# Day のツリーの中で動かす。ツリーの app を import するので、ここ（作業ツリー）では import しない
CRAWL = DATA + r'''
import logging, re, sys, tempfile, traceback
from pathlib import Path

problems = []
CHECK_TABLES = int(sys.argv[1]) if len(sys.argv) > 1 else 1


def note(where, err):
    problems.append(f"{where}: {err}")


class Collect(logging.Handler):
    def __init__(self):
        super().__init__()
        self.messages = []

    def emit(self, record):
        self.messages.append(record.getMessage())


try:
    import app as pkg

    tmp = tempfile.mkdtemp()
    config = {
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp}/day.db",
        "WTF_CSRF_ENABLED": False,
        "SECRET_KEY": "day-tree",
    }
    application = pkg.create_app(config, instance_path=f"{tmp}/instance")
except Exception as e:
    print("PROBLEM create_app: " + traceback.format_exception_only(e)[-1].strip())
    sys.exit(0)

db = getattr(pkg, "db", None)
ids = {}
users = {}
if db is not None:
    with application.app_context():
        expected = set()
        for f in sorted(Path("app/models").glob("*.py")):
            src = f.read_text(encoding="utf-8")
            expected |= set(re.findall(r'__tablename__\s*=\s*["\'](\w+)', src))
            expected |= set(re.findall(r'db\.Table\(\s*["\'](\w+)', src))
        missing = sorted(expected - set(db.metadata.tables))
        if missing and CHECK_TABLES:
            note("db.metadata", f"create_app の後に表 {missing} が載っていません（flask db migrate が作りません）")
        try:
            db.create_all()
        except Exception as e:
            note("db.create_all", traceback.format_exception_only(e)[-1].strip())
        ids, users = make_data(db, note)

collect = Collect()
logger = logging.getLogger("day_tree.undefined")
logger.addHandler(collect)
from jinja2 import make_logging_undefined

application.jinja_env.undefined = make_logging_undefined(logger)
can_login = getattr(pkg, "login_manager", None) is not None
roles = ["anonymous"] + ([w for w in ("admin", "member", "outsider") if w in users] if can_login else [])
for who in roles:
    client = application.test_client()
    if who != "anonymous":
        with client.session_transaction() as s:
            s["_user_id"] = str(users[who])
            s["_fresh"] = True
    for rule in application.url_map.iter_rules():
        if "GET" not in rule.methods or rule.endpoint in ("static", "user.logout"):
            continue
        url = rule.rule
        for key, value in ids.items():
            url = url.replace(f"<int:{key}>", str(value))
        if "<" in url:
            note(f"{who} {rule.rule}", "URL の引数に入れる id がありません（この Day にモデルが無い）")
            continue
        collect.messages.clear()
        try:
            r = client.get(url)
            if r.status_code >= 500:
                note(f"{who} GET {url}", f"status {r.status_code}")
        except Exception as e:
            note(f"{who} GET {url}", traceback.format_exception_only(e)[-1].strip())
        undefined = [m for m in collect.messages if not m.endswith("has no attribute 'csrf_token'")]
        for m in sorted(set(undefined)):
            note(f"{who} GET {url}", f"テンプレートの未定義: {m}")
for p in dict.fromkeys(problems):
    print("PROBLEM " + p)
print(f"CRAWLED roles={len(roles)} ids={sorted(ids)}")
'''

DAYFILTER = r'''
import ast, os
from pathlib import Path

N = int(os.environ["DAY_TREE_N"])


def _day(node):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "day":
        if node.args and isinstance(node.args[0], ast.Constant):
            return node.args[0].value
    return None


def pytest_ignore_collect(collection_path, config):
    p = Path(collection_path)
    if p.suffix != ".py" or not p.name.startswith("test_"):
        return None
    days = [d for n in ast.walk(ast.parse(p.read_text(encoding="utf-8"))) if (d := _day(n)) is not None]
    return None if any(d <= N for d in days) else True


def pytest_collection_modifyitems(config, items):
    keep, drop = [], []
    for it in items:
        m = it.get_closest_marker("day")
        (keep if m is not None and m.args[0] <= N else drop).append(it)
    items[:] = keep
    config.hook.pytest_deselected(items=drop)
'''


def line_days(budget: dict[str, Any], repo: Path) -> tuple[dict[str, dict[int, int]], dict[str, int], list[str]]:
    """ファイルごとの {行番号: Day}、ファイルの最初の Day、組めない理由を返す。"""
    owner, first = cdb.line_owner(budget, repo)
    errors: list[str] = []
    for d in budget["days"]:
        for f in d["files"]:
            p = f["path"]
            lines = cdb.read_lines(repo / p)
            if lines is None:
                errors.append(f"Day {d['day']}: {p} が作業ツリーにありません")
            elif f.get("unit") is not None or f.get("range") is not None:
                got, label = cdb.entry_lines(repo / p, lines, f)
                if got is None:
                    errors.append(f"Day {d['day']}: {p} の {label} が見つかりません")
    for p, own in owner.items():
        for i, line in enumerate(cdb.read_lines(repo / p) or [], 1):
            if line.strip() and i not in own:
                errors.append(f"{p}:{i} はどの Day も書いていません: {line.strip()[:60]}")
    return owner, first, errors


def build_tree(
    repo: Path, out: Path, n: int, owner: dict[str, dict[int, int]], first: dict[str, int], budget: dict[str, Any] | None = None
) -> None:
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc", "instance")
    for name in COPY:
        src = repo / name
        if src.is_dir():
            shutil.copytree(src, out / name, ignore=ignore)
        elif src.exists():
            shutil.copy2(src, out / name)
    for p, own in owner.items():
        target = out / p
        if first[p] > n:
            target.unlink(missing_ok=True)
            continue
        lines = cdb.read_lines(repo / p) or []
        learner = cdb.learner_map(budget, p) if budget is not None else {}
        keep = [x for i, line in enumerate(lines, 1) if not line.strip() or own.get(i, 0) <= n for x in learner.get(i, [line])]
        target.write_text("\n".join(keep) + "\n", encoding="utf-8")


def tested_days(repo: Path) -> set[int]:
    days, _ = cdb.collect_tests(repo)
    return {d for d in days.values() if d is not None}


def run_day(tree: Path, n: int, python: str, plugin_dir: Path, check_tables: bool, has_tests: bool) -> tuple[list[str], str]:
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "DAY_TREE_N": str(n)}
    env.pop("DATABASE_URL", None)
    problems: list[str] = []
    crawl = subprocess.run([python, "-c", CRAWL, str(int(check_tables))], cwd=tree, env=env, capture_output=True, text=True, timeout=600)
    for line in crawl.stdout.splitlines():
        if line.startswith("PROBLEM "):
            problems.append(line[len("PROBLEM ") :])
    if crawl.returncode != 0:
        problems.append(f"画面の巡回が rc={crawl.returncode} で止まりました: {crawl.stderr.strip().splitlines()[-1:]}")
    if not has_tests:
        return problems, "この Day までのテストなし"
    env["PYTHONPATH"] = str(plugin_dir)
    test = subprocess.run(
        [python, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "day_tree_filter", "-W", "ignore", "--tb=line", "-rfE"],
        cwd=tree,
        env=env,
        capture_output=True,
        text=True,
        timeout=900,
    )
    tail = (test.stdout.strip().splitlines() or [""])[-1]
    if test.returncode not in (0, 5):  # 5 は「その Day 以下のテストが無い」
        failed = [line for line in test.stdout.splitlines() if line.startswith(("FAILED", "ERROR"))]
        problems += [f"pytest {line}" for line in failed[:8]]
        if len(failed) > 8:
            problems.append(f"pytest ほか {len(failed) - 8} 件")
        problems.append(f"pytest rc={test.returncode}: {tail}")
    return problems, tail


def same_as_repo(repo: Path, tree: Path, owner: dict[str, dict[int, int]], budget: dict[str, Any] | None = None) -> list[str]:
    out = []
    for p in sorted(owner):
        if not (tree / p).exists():
            out.append(f"{p}: 最後の Day のツリーにありません")
            continue
        # learner_lines のあるファイル（render.yaml）は、読者の版が最後のツリーにあるべき中身
        a = (cdb.learner_text(budget, repo, p) if budget is not None else None) or (repo / p).read_text(encoding="utf-8")
        a = a.rstrip("\n")
        b = (tree / p).read_text(encoding="utf-8").rstrip("\n")
        if a != b:
            out.append(f"{p}: 最後の Day のツリーが作業ツリーと違います")
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("budget", nargs="?", default=str(cdb.DEFAULT_BUDGET))
    ap.add_argument("--repo", default=str(REPO))
    ap.add_argument("--python", default=sys.executable, help="Flask などが入った python")
    ap.add_argument("--days", help="見る Day（カンマ区切り）。既定は写経のある Day 全部")
    ap.add_argument("--out", help="ツリーの置き場（既定は <repo>/build/day-trees）")
    args = ap.parse_args(argv[1:])
    # サブプロセスは Day のツリーを cwd にして動かすので、相対パスの python は絶対パスにしておく
    if os.sep in args.python:
        args.python = str(Path(args.python).absolute())
    repo = Path(args.repo).resolve()
    budget = json.loads(Path(args.budget).read_text(encoding="utf-8"))
    out = Path(args.out) if args.out else repo / "build/day-trees"
    owner, first, errors = line_days(budget, repo)
    for e in errors:
        print(f"❌ FATAL [tree] {e}")
    if errors:
        print(f"❌ check_day_trees: ツリーを組めません（{len(errors)} 件）")
        return 1
    coding = [int(d["day"]) for d in budget["days"] if d["files"]]
    days = [int(x) for x in args.days.split(",")] if args.days else coding
    out.mkdir(parents=True, exist_ok=True)
    plugin_dir = out / "_plugin"
    plugin_dir.mkdir(exist_ok=True)
    (plugin_dir / "day_tree_filter.py").write_text(DAYFILTER, encoding="utf-8")
    # 表の検査は、flask db migrate を初めて実行する Day から（それより前はモデルを書くだけで表を作らない）
    migrate_days = [int(d["day"]) for d in budget["days"] if any(s.get("kind") == "migrate" for s in d.get("steps", []))]
    first_migrate = min(migrate_days) if migrate_days else 0
    test_days = tested_days(repo)
    total = 0
    for n in days:
        tree = out / f"day{n:02d}"
        build_tree(repo, tree, n, owner, first, budget)
        problems, tail = run_day(
            tree, n, args.python, plugin_dir, n >= first_migrate, any(d <= n for d in test_days)
        )
        if n == coding[-1]:
            problems += same_as_repo(repo, tree, owner, budget)
        total += len(problems)
        mark = "✅" if not problems else "❌"
        print(f"{mark} Day {n}: 問題 {len(problems)} 件／pytest: {tail}")
        for p in problems:
            print(f"    ❌ FATAL [tree] Day {n}: {p}")
    if total:
        print(f"❌ check_day_trees: FATAL {total} 件")
        return 1
    print(f"✅ check_day_trees: Day {days[0]}〜{days[-1]} のツリーで起動・画面・その Day までのテストが通りました")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
