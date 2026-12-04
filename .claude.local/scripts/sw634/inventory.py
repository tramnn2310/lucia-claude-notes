"""SW-634 step 2: read-only inventory of the lucia repository.

Usage: python inventory.py <lucia repo> <output dir>

Writes items.csv (one row per tracked file in the inventoried areas), import_edges.csv,
branches.csv and branch_files.csv. Reads tracked files and git history only; changes nothing.
Notebooks: only code and markdown cell sources are read, never outputs.
"""
import ast
import collections
import csv
import datetime as dt
import json
import os
import re
import subprocess
import sys

REPO, OUT = sys.argv[1], sys.argv[2]
TODAY = dt.date.today()
RECENT_DAYS = 90
ACTIVE_BRANCH_DAYS = 60
AREAS = {"src", "scripts", "configs", "notebooks", "model_dashboard", "tests", "docs"}
TEXT_EXT = {".py", ".ipynb", ".md", ".yaml", ".yml", ".json", ".sh", ".txt", ".toml", ".ini", ".cfg"}


def git(*args):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace").stdout


def read(path):
    with open(os.path.join(REPO, path), encoding="utf-8", errors="replace") as handle:
        return handle.read()


def notebook_sources(path, kinds=("code",)):
    try:
        cells = json.loads(read(path)).get("cells", [])
    except (ValueError, OSError):
        return []
    out = []
    for cell in cells:
        if cell.get("cell_type") in kinds:
            src = cell.get("source", "")
            out.append("".join(src) if isinstance(src, list) else src)
    return out


def ext(path):
    base = os.path.basename(path)
    return "Dockerfile" if base.startswith("Dockerfile") else os.path.splitext(base)[1].lower()


head = git("rev-parse", "--short", "HEAD").strip()
tracked = git("ls-files").splitlines()
items = [p for p in tracked if p.split("/")[0] in AREAS or "/" not in p]
items = [p for p in items if not p.startswith(".")]

# ---- module names for every Python file -------------------------------------------------
module_files = collections.defaultdict(set)
for p in tracked:
    if p.endswith(".py"):
        parts = p[:-3].split("/")
        if parts[-1] == "__init__":
            parts = parts[:-1]
        for i in range(len(parts)):
            module_files[".".join(parts[i:])].add(p)


def package_of(path):
    parts = path[:-3].split("/")
    return parts[:-1]


REPO_ROOTS = {"src", "core", "visualization", "utils", "datasets", "model_dashboard", "stages"}


def resolve(name):
    """Exact match only: an import names a module, so a missing module is not its parent package."""
    return module_files.get(name, set())


def is_repo_name(name):
    return name.split(".")[0] in REPO_ROOTS


def imports_from_source(text, path):
    """Return (repo files imported, repo-looking module names that do not exist)."""
    found, missing = set(), set()

    def add_module(name):
        hit = resolve(name)
        if hit:
            found.update(hit)
        elif is_repo_name(name):
            missing.add(name)

    def add_from(base, alias):
        sub = resolve(f"{base}.{alias}") if base else resolve(alias)
        if sub:
            found.update(sub)
        elif base:
            add_module(base)

    try:
        tree = ast.parse(text)
    except SyntaxError:
        for line in text.splitlines():
            m = re.match(r"\s*(?:from\s+([\w.]+)\s+import\s+([\w, ]+)|import\s+([\w., ]+))", line)
            if m and m.group(1):
                for alias in m.group(2).split(","):
                    if alias.strip():
                        add_from(m.group(1), alias.strip())
            elif m:
                for mod in m.group(3).split(","):
                    if mod.strip():
                        add_module(mod.strip().split(" ")[0])
        return found, missing
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                add_module(alias.name)
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level and path.endswith(".py"):
                pkg = package_of(path)
                pkg = pkg[: len(pkg) - (node.level - 1)] if node.level > 1 else pkg
                base = ".".join(pkg + ([base] if base else []))
            for alias in node.names:
                add_from(base, alias.name)
        elif isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "import_module":
            if node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                add_module(node.args[0].value)
    return found, missing


def clean_cell(src):
    keep = [l for l in src.splitlines() if not l.lstrip().startswith(("%", "!")) and "get_ipython" not in l]
    return "\n".join(keep)


edges = set()
broken = collections.defaultdict(set)
for p in tracked:
    if p.endswith(".py"):
        texts = [read(p)]
    elif p.endswith(".ipynb"):
        texts = [clean_cell(s) for s in notebook_sources(p)]
    else:
        continue
    for text in texts:
        found, missing = imports_from_source(text, p)
        edges |= {(p, t) for t in found if t != p}
        broken[p] |= missing

imported_by = collections.defaultdict(set)
imports = collections.defaultdict(set)
for src, dst in edges:
    imported_by[dst].add(src)
    imports[src].add(dst)

# ---- references by name (strings, configs, docs, CI) -------------------------------------
corpus = {}
for p in tracked:
    e = ext(p)
    if e == ".ipynb":
        corpus[p] = "\n".join(notebook_sources(p, ("code", "markdown")))
    elif e in TEXT_EXT or e == "Dockerfile" or "/" not in p:
        try:
            corpus[p] = read(p)
        except OSError:
            pass


def tokens_for(path):
    base = os.path.basename(path)
    toks = {base}
    parts = path.split("/")
    if len(parts) > 1:
        toks.add("/".join(parts[-2:]))
    if path.endswith(".py"):
        dotted = path[:-3].replace("/", ".")
        if not dotted.endswith("__init__"):
            toks.add(".".join(dotted.split(".")[-2:]))
    if path.startswith("configs/") and ext(path) in (".yaml", ".yml", ".json"):
        stem = os.path.splitext(base)[0]
        if len(stem) > 6:
            toks.add(stem)
    if base in ("__init__.py", "README.md", "requirements.txt"):
        toks = {t for t in toks if t != base}
    return toks


named_by = collections.defaultdict(set)
for p in items:
    patterns = [re.compile(r"(?<![\w-])" + re.escape(t) + r"(?![\w])") for t in tokens_for(p)]
    for q, text in corpus.items():
        if q != p and any(pat.search(text) for pat in patterns):
            named_by[p].add(q)

# ---- git history per file ----------------------------------------------------------------
history = collections.defaultdict(list)
current = None
for line in git("log", "--name-only", "--date=short", "--format=@@%ad|%an").splitlines():
    if line.startswith("@@"):
        current = line[2:].split("|", 1)
    elif line.strip() and current:
        history[line.strip()].append(current)

# ---- canonical status from docs/pipeline_v2_canonical_modules.md -------------------------
canon_text = read("docs/pipeline_v2_canonical_modules.md") if "docs/pipeline_v2_canonical_modules.md" in tracked else ""
canonical = set(re.findall(r"`(src/[\w/]+\.py)", canon_text))
alt_section = canon_text.split("## Alternatives", 1)[-1].split("##", 1)[0] if "## Alternatives" in canon_text else ""
not_canonical = set(re.findall(r"^- `([\w]+\.py)`", alt_section, re.M))

# ---- branches ----------------------------------------------------------------------------
branches = []
branch_files = []
for ref in git("for-each-ref", "--format=%(refname:short)|%(committerdate:short)|%(authorname)", "refs/remotes").splitlines():
    name, date, author = ref.split("|")
    if name in ("origin", "origin/HEAD", "origin/master"):
        continue
    counts = git("rev-list", "--left-right", "--count", f"origin/master...{name}").split()
    behind, ahead = (int(counts[0]), int(counts[1])) if len(counts) == 2 else (None, None)
    changed = git("diff", "--name-only", f"origin/master...{name}").splitlines() if ahead else []
    age = (TODAY - dt.date.fromisoformat(date)).days
    active = bool(ahead) and age <= ACTIVE_BRANCH_DAYS
    branches.append({"branch": name, "last_commit": date, "author": author, "ahead": ahead, "behind": behind,
                     "merged": ahead == 0, "active": active, "files_changed": len(changed)})
    branch_files += [{"branch": name, "path": f, "active": active} for f in changed]

active_on = collections.defaultdict(set)
for row in branch_files:
    if row["active"]:
        active_on[row["path"]].add(row["branch"].replace("origin/", ""))

# ---- items -------------------------------------------------------------------------------
rows = []
for p in items:
    e = ext(p)
    hist = history.get(p, [])
    dates = sorted(d for d, _ in hist)
    authors = collections.Counter(a for _, a in hist)
    recent = sum(1 for d, _ in hist if (TODAY - dt.date.fromisoformat(d)).days <= RECENT_DAYS)
    if e == ".ipynb":
        code = notebook_sources(p)
        lines = sum(len(c.splitlines()) for c in code)
    elif e in TEXT_EXT or e == "Dockerfile":
        lines = len(corpus.get(p, read(p) if e not in (".pptx",) else "").splitlines())
    else:
        lines = ""
    text = corpus.get(p, "") if e == ".py" else ""
    by = imported_by.get(p, set())
    names = named_by.get(p, set()) - by
    parts = p.split("/")
    rows.append({
        "path": p,
        "area": parts[0] if len(parts) > 1 else "root",
        "folder": "/".join(parts[:-1]) if len(parts) > 1 else "",
        "type": e or "none",
        "lines": lines,
        "first_commit": dates[0] if dates else "",
        "last_commit": dates[-1] if dates else "",
        "main_author": authors.most_common(1)[0][0] if authors else "",
        "n_authors": len(authors),
        f"commits_{RECENT_DAYS}d": recent,
        "entry_point": "yes" if re.search(r"__name__\s*==\s*['\"]__main__['\"]", text) else ("notebook" if e == ".ipynb" else ""),
        "imports_repo": len(imports.get(p, set())),
        "imported_by_n": len(by),
        "imported_by_tests": sum(1 for q in by if q.startswith("tests/")),
        "imported_by_notebooks": sum(1 for q in by if q.endswith(".ipynb")),
        "imported_by": "; ".join(sorted(by)[:20]),
        "broken_imports": "; ".join(sorted(broken.get(p, set()))),
        "named_by_n": len(names),
        "named_by": "; ".join(sorted(names)[:20]),
        "canonical": "canonical" if p in canonical else ("not canonical" if os.path.basename(p) in not_canonical else ""),
        "active_branches_n": len(active_on.get(p, set())),
        "active_branches": "; ".join(sorted(active_on.get(p, set()))),
    })

os.makedirs(OUT, exist_ok=True)


def write(name, data):
    with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)


write("items.csv", rows)
write("import_edges.csv", [{"importer": a, "imported": b} for a, b in sorted(edges)])
write("branches.csv", sorted(branches, key=lambda r: r["last_commit"], reverse=True))
write("branch_files.csv", branch_files or [{"branch": "", "path": "", "active": ""}])
with open(os.path.join(OUT, "run_info.json"), "w", encoding="utf-8") as handle:
    json.dump({"repo_head": head, "date": TODAY.isoformat(), "items": len(rows), "edges": len(edges),
               "branches": len(branches), "canonical_found": sorted(canonical),
               "not_canonical_found": sorted(not_canonical)}, handle, indent=1)
print(f"head {head}: {len(rows)} items, {len(edges)} import edges, {len(branches)} branches")
