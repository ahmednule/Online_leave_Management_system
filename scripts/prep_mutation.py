"""Split decorated views into wrapper + undecorated body so mutmut can mutate them.
Run from the repo root on a throw-away checkout (CI or the WSL copy), never commit the result."""
import ast
from pathlib import Path

p = Path("users/views.py")
src = p.read_text(encoding="utf-8")
lines = src.splitlines(keepends=True)
targets = {"apply", "cancel_leave", "admin_approve_leave", "admin_reject_leave"}
tree = ast.parse(src)
nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in targets]
for n in sorted(nodes, key=lambda n: -n.lineno):
    if f"def {n.name}_body(" in src:
        continue
    first = min([d.lineno for d in n.decorator_list] + [n.lineno])
    decs = lines[first - 1:n.lineno - 1]
    body_def = lines[n.lineno - 1].replace(f"def {n.name}(", f"def {n.name}_body(", 1)
    wrapper = decs + [
        f"def {n.name}(request, *args, **kwargs):\n",
        f"    return {n.name}_body(request, *args, **kwargs)\n",
        "\n\n",
    ]
    lines[first - 1:n.lineno] = wrapper + [body_def]
    print("split", n.name, "decorators:", len(n.decorator_list))
p.write_text("".join(lines), encoding="utf-8")