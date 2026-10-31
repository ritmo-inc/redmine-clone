"""tests/ の @pytest.mark.day(N) を plan30.TEST_DAY に合わせて書き換える。"""
import ast, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from plan30 import TEST_DAY
repo = Path(sys.argv[1])
changed = 0
for path in sorted((repo / "tests").glob("test_*.py")):
    rel = path.relative_to(repo).as_posix()
    src = path.read_text(encoding="utf-8"); lines = src.splitlines(keepends=True)
    tree = ast.parse(src)
    def fix(node, tid):
        global changed
        want = TEST_DAY[tid]
        for dec in node.decorator_list:
            if isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute) and dec.func.attr == "day":
                i = dec.lineno - 1
                new = re.sub(r"mark\.day\(\d+\)", f"mark.day({want})", lines[i], count=1)
                if new != lines[i]:
                    lines[i] = new; changed += 1
                return
        raise SystemExit(f"マーカーがありません: {tid}")
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and n.name.startswith("test"):
            fix(n, f"{rel}::{n.name}")
        elif isinstance(n, ast.ClassDef) and n.name.startswith("Test"):
            for m in n.body:
                if isinstance(m, ast.FunctionDef) and m.name.startswith("test"):
                    fix(m, f"{rel}::{n.name}::{m.name}")
    path.write_text("".join(lines), encoding="utf-8")
print("changed", changed)
