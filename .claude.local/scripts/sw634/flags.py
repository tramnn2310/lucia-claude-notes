"""SW-634 step 3: apply the flag rules to the step 2 inventory.

Usage: python flags.py <lucia repo> <inventory dir>
Reads items.csv and import_edges.csv; writes flags.csv. Read-only on the repo.
"""
import ast
import collections
import csv
import datetime as dt
import os
import re
import sys

REPO, INV = sys.argv[1], sys.argv[2]
TODAY = dt.date.today()
LARGE = 2000
STALE_DOC_DAYS = 14

items = {r["path"]: r for r in csv.DictReader(open(os.path.join(INV, "items.csv"), encoding="utf-8"))}
edges = collections.defaultdict(set)
for r in csv.DictReader(open(os.path.join(INV, "import_edges.csv"), encoding="utf-8")):
    edges[r["importer"]].add(r["imported"])


def purpose(path):
    """First line of the module docstring, else the first comment line."""
    if not path.endswith(".py"):
        return ""
    try:
        text = open(os.path.join(REPO, path), encoding="utf-8", errors="replace").read()
        doc = ast.get_docstring(ast.parse(text)) or ""
    except SyntaxError:
        doc = ""
    if doc:
        return doc.strip().splitlines()[0][:160]
    for line in text.splitlines()[:15]:
        if line.startswith("#") and not line.startswith("#!"):
            return line.lstrip("# ").strip()[:160]
    return ""


def reach(starts):
    seen, todo = set(), list(starts)
    while todo:
        p = todo.pop()
        for q in edges.get(p, ()):
            if q not in seen:
                seen.add(q)
                todo.append(q)
    return seen


groups = {
    "pipeline CLI": [p for p in items if p == "scripts/lucia_pipeline.py"],
    "other scripts": [p for p in items if p.startswith("scripts/") and p != "scripts/lucia_pipeline.py"],
    "pipeline notebooks": [p for p in items if p.startswith("notebooks/pipeline/") and p.endswith(".ipynb")],
    "personal notebooks": [p for p in items if p.startswith("notebooks/") and not p.startswith("notebooks/pipeline/")
                           and p.endswith(".ipynb")],
    "dashboard": [p for p in items if p.startswith("model_dashboard/")],
    "tests": [p for p in items if p.startswith("tests/")],
}
reached = {name: reach(starts) for name, starts in groups.items()}

# docs: newest change among the repo files a doc names
names_in_doc = collections.defaultdict(set)
for p, r in items.items():
    for q in filter(None, r["named_by"].split("; ")):
        if q.startswith("docs/"):
            names_in_doc[q].add(p)

rows = []
for p, r in items.items():
    flags, notes = [], []
    lines = int(r["lines"]) if r["lines"].isdigit() else 0
    last = dt.date.fromisoformat(r["last_commit"]) if r["last_commit"] else None
    recent = int(r["commits_90d"])
    used_by = [g for g, s in reached.items() if p in s]
    code = p.endswith(".py") and not p.startswith("tests/")
    if code and p.endswith("__init__.py"):
        code = False
    if code and r["imported_by_n"] == "0" and r["named_by_n"] == "0" and r["entry_point"] != "yes":
        flags.append("unused")
    if code and r["entry_point"] != "yes" and r["imported_by_n"] != "0" and r["imported_by_n"] == r["imported_by_tests"]:
        flags.append("only tests use it")
    if code and p.startswith("src/") and not used_by and r["entry_point"] != "yes":
        flags.append("reached by no entry point")
    elif code and p.startswith("src/") and used_by and set(used_by) <= {"tests", "personal notebooks"}:
        flags.append("only personal notebooks or tests")
    if r["canonical"] == "not canonical":
        flags.append("not canonical")
    if lines > LARGE and r["type"] in (".py", ".ipynb"):
        flags.append("very large")
    if p.startswith("scripts/") and (os.path.basename(p).startswith("pin_") or re.search(r"drop|_type\d", p)) \
            and r["named_by_n"] == "0":
        flags.append("one-off")
    if r["broken_imports"]:
        flags.append("broken imports")
        notes.append("imports missing: " + r["broken_imports"][:120])
    if p.startswith("configs/") and r["named_by_n"] == "0":
        flags.append("config named nowhere")
    if p.startswith("docs/") and last:
        newer = [q for q in names_in_doc.get(p, ()) if items[q]["last_commit"]
                 and (dt.date.fromisoformat(items[q]["last_commit"]) - last).days > STALE_DOC_DAYS]
        if newer:
            flags.append("doc may be stale")
            notes.append(f"{len(newer)} named files changed later, e.g. {sorted(newer)[0]}")
    if int(r["active_branches_n"]) >= 3:
        flags.append("conflict risk")
        notes.append(f"changed on {r['active_branches_n']} active branches")
    if p.endswith(".ipynb") and last and (TODAY - last).days > 90 and r["named_by_n"] == "0":
        flags.append("old notebook, named nowhere")
    rows.append({
        "path": p, "area": r["area"], "type": r["type"], "lines": r["lines"],
        "purpose": purpose(p), "main_author": r["main_author"], "last_commit": r["last_commit"],
        "commits_90d": recent, "entry_point": r["entry_point"],
        "reached_from": "; ".join(used_by), "imported_by_n": r["imported_by_n"],
        "canonical": r["canonical"], "flags": "; ".join(flags), "notes": " | ".join(notes),
    })

with open(os.path.join(INV, "flags.csv"), "w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
counts = collections.Counter(f for r in rows for f in filter(None, r["flags"].split("; ")))
print("flagged items:", sum(1 for r in rows if r["flags"]), "of", len(rows))
for f, n in counts.most_common():
    print(f"  {f}: {n}")
