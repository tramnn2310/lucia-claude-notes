"""SW-634 step 5: build the review workbook from the inventory CSVs.

Usage: python workbook.py <inventory dir> <output .xlsx>
"""
import csv
import os
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

INV, OUT = sys.argv[1], sys.argv[2]


def load(name):
    return list(csv.DictReader(open(os.path.join(INV, name), encoding="utf-8")))


items = {r["path"]: r for r in load("items.csv")}
flags = {r["path"]: r for r in load("flags.csv")}
branches = load("branches.csv")
prefixes = load("bucket_prefixes.csv")

ALIASES = {"Gilad Feinberg": "Gilad", "giladf": "Gilad", "Lenny Aharon": "Lenny", "lenny aharon": "Lenny",
           "tramnn2310": "Tram", "Nguyen Ngoc Tram": "Tram", "AvichaiToubi": "Avichai", "avichait": "Avichai",
           "Eran Fishbein": "Eran", "ndthanh20": "Tony"}


def owner(name):
    return ALIASES.get(name, name)


FOLDER_OWNERS = {"avichai": "Avichai", "gilad": "Gilad", "lenny": "Lenny"}


def item_owner(path, author):
    parts = path.split("/")
    if parts[0] == "notebooks" and len(parts) > 2 and parts[1] in FOLDER_OWNERS:
        return FOLDER_OWNERS[parts[1]]
    return owner(author)


HEAD = PatternFill("solid", fgColor="1F4E78")
PROBLEM = PatternFill("solid", fgColor="FCE4D6")
WRAP = Alignment(wrap_text=True, vertical="top")
wb = Workbook()


def sheet(title, header, rows, widths, decision_col=None, answer_col=None, answer_values=None):
    ws = wb.create_sheet(title)
    ws.append(header)
    for row in rows:
        ws.append(row)
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = HEAD
        cell.alignment = WRAP
    for col, width in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(col)].width = width
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = WRAP
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions
    if answer_col and answer_values and ws.max_row > 1:
        letter = get_column_letter(answer_col)
        dv = DataValidation(type="list", formula1='"' + ",".join(answer_values) + '"', allow_blank=True)
        dv.add(f"{letter}2:{letter}{ws.max_row}")
        ws.add_data_validation(dv)
    return ws


# ---- Problems ---------------------------------------------------------------------------------
problems = [
    ("P1", "Runs are hard to find",
     "runs list finds 3 of about 104 distinct runs. 85% of bucket objects are in personal model_runs/ folders; "
     "91 runs use an older manifest without a dataset block, so they could not be listed even if published.",
     "Publish runs worth keeping with publish-results; new runs always record their dataset (SW-642).",
     "A: publish selected old runs and leave the rest. B: new runs only; old runs stay where they are. "
     "C: add a simple index of where old runs are, without moving them."),
    ("P2", "Copies in the bucket",
     "model_runs/avichait has 3 folders identical to 3 in model_runs/eran (2,384 objects, 3.6 GB). "
     "processed/clustered/features_all pickles repeat 10-60 times inside runs (about 10 GB extra).",
     "Delete confirmed copies; agree one place per run.",
     "A: delete the avichait copies only. B: also stop saving repeated intermediates (code change, later ticket)."),
    ("P3", "Notebooks that cannot run",
     "19 notebooks import modules that no longer exist (17 in notebooks/lenny/archive, 2 in notebooks/avichai).",
     "Owners choose per folder.",
     "A: keep as an archive, labelled not runnable. B: delete from master (they stay in git history). C: fix the imports."),
    ("P4", "Unused and one-off code",
     "feature_selection_stable.py: nothing uses it. ensemble_decisions.py: no caller. 4 pin_* dataset scripts and "
     "lucia_pipeline_parallel.py are named nowhere. 2 configs are named nowhere.",
     "Remove after the owner confirms (kept in git history).",
     "A: delete. B: move to an archive folder."),
    ("P5", "Duplicate code",
     "eran_preprocess.py and grid_clean_preprocess.py are 71% identical; Eran's copy is used only by tests but is "
     "changed on 9 active branches. Preprocessing, features and scoring also exist twice: lucia and the prediction code.",
     "Merge eran_preprocess into grid_clean_preprocess once Eran's branches are merged. The lucia/prediction "
     "duplicate gets its own ticket (Avichai's decision: prediction must handle all lucia features).", ""),
    ("P6", "Which requirements file to install",
     "5 requirements files. requirements_pipeline.txt last changed 2025-07-15; requirements.txt is named nowhere; "
     "the lock file is named in 8 places.",
     "One requirements file plus the lock file; remove the others.",
     "A: keep requirements.txt + lock. B: keep only the lock file."),
    ("P7", "Documentation out of date",
     "8 docs name files changed after the doc. The canonical modules doc lists 4 modules already deleted. "
     "PIPELINE_V2_ARCHITECTURE.md shows a bucket layout that differs from the bucket (sites_ level, models/ prefix).",
     "Update the docs in the cleanup ticket.", ""),
    ("P8", "Too many branches",
     "97 remote branches: 39 merged, 58 unmerged, 22 active. Shared files are changed on many active branches "
     "(config/validate.py on 18).",
     "Delete merged branches; owners merge, keep or delete stale ones; clean shared files only after active branches merge.", ""),
    ("P9", "Unpublished datasets in use",
     "5 dataset folders have no manifest (not published per PIPELINE_V2_ARCHITECTURE.md), yet results exist for 2. "
     "16 clinical_pin folders copy datasets into run folders.",
     "Publish datasets that are used; runs reference the published copy.", ""),
    ("P10", "Very large files",
     "model_report.py 8,737 lines; heat_vis.py, unit_report.py, feature_extraction.py, train.py and the dashboard app over 2,000.",
     "No split in this cleanup (behaviour risk); note for a later ticket.", ""),
    ("P11", "Which dashboard is current",
     "model_dashboard/ (last change 2026-09-19), an unmerged dashboard branch, and Gilad's holdout grid dashboard (SW-624).",
     "Decide in SW-624; this cleanup keeps model_dashboard/ until then.", ""),
]
ws = sheet("Problems", ["#", "Problem", "Evidence", "Proposed solution", "Options", "Your choice", "Comment"],
           [list(p) + ["", ""] for p in problems], [6, 26, 60, 45, 50, 14, 30])

# ---- decisions per item ----------------------------------------------------------------------
def decide(p, f):
    fl = f["flags"]
    if p in ("src/core/eran_preprocess.py",):
        return "Merge into grid_clean_preprocess.py (after Eran's branches merge)", "P5"
    if p == "src/core/ensemble_decisions.py":
        return "Owner: keep or remove (documented as a manual tool in HOLDOUT_TRAINING.md, no CLI)", "P4"
    if "unused" in fl or "reached by no entry point" in fl:
        return "Remove (owner confirms)", "P4"
    if "one-off" in fl or p == "scripts/lucia_pipeline_parallel.py":
        return "Remove or archive (owner confirms)", "P4"
    if "config named nowhere" in fl:
        return "Owner: keep as example or remove", "P4"
    if "not canonical" in fl:
        return "Remove after the 7 notebooks stop using it", "P3"
    if "broken imports" in fl:
        return "Option A/B/C (see P3)", "P3"
    if "doc may be stale" in fl:
        return "Update", "P7"
    if p.startswith("model_dashboard/"):
        return "Keep until SW-624 decides", "P11"
    if p.startswith("requirements"):
        return "See P6", "P6"
    if "only personal notebooks or tests" in fl or "only tests use it" in fl:
        return "Owner: keep or remove", "P4"
    if p.startswith("notebooks/pipeline/"):
        return "Keep (production notebooks)", ""
    if p.endswith(".ipynb"):
        return f"Owner decides (see {USE_SHEET})", ""
    return "Keep", ""


def risk(f):
    out = []
    if "conflict risk" in f["flags"]:
        out.append("changed on active branches: wait for them")
    if "very large" in f["flags"]:
        out.append("very large (P10)")
    return "; ".join(out)


# Renamed by Tram on 2026-12-07 (was "Must keep working"); placed right after Read me.
USE_SHEET = "Files must still work after fix"
ANSWERS = ["Agree", "Change", "Keep instead", "Remove instead"]


def item_rows(paths, kind):
    rows = []
    for p in paths:
        i, f = items[p], flags[p]
        decision, prob = decide(p, f)
        base = [p, f["purpose"], item_owner(p, i["main_author"]), i["last_commit"], i["lines"]]
        if kind == "code":
            base += [f["reached_from"], i["imported_by_n"], "yes" if i["imported_by_tests"] != "0" else "",
                     i["canonical"]]
        elif kind == "notebook":
            base += [i["imports_repo"], i["broken_imports"],
                     "yes" if "docs/NOTEBOOK_MIGRATION.md" in i["named_by"] else ""]
        elif kind == "plain":
            base += [i["named_by_n"]]
        rows.append(base + [f["flags"], decision, prob, risk(f), "", ""])
    return rows


src = sorted(p for p in items if (p.startswith("src/") or p.startswith("model_dashboard/"))
             and not p.endswith("__init__.py"))
code_head = ["Path", "Purpose", "Owner (proposed)", "Last change", "Lines", "Used by (entry points)",
             "Imported by (files)", "Tested", "Canonical"]
tail = ["Flags", "Proposed decision", "Problem", "Risk", "Owner answer", "Comment"]
sheet("Code", code_head + tail, item_rows(src, "code"),
      [44, 45, 14, 11, 7, 30, 9, 7, 11, 30, 30, 8, 26, 13, 25], answer_col=14, answer_values=ANSWERS)

scripts = sorted(p for p in items if p.startswith("scripts/"))
sheet("Scripts", code_head + tail, item_rows(scripts, "code"),
      [44, 45, 14, 11, 7, 30, 9, 7, 11, 30, 30, 8, 26, 13, 25], answer_col=14, answer_values=ANSWERS)

nbs = sorted(p for p in items if p.endswith(".ipynb"))
sheet("Notebooks", ["Path", "Purpose", "Owner (proposed)", "Last change", "Code lines", "Repo modules imported",
                    "Broken imports", "In NOTEBOOK_MIGRATION.md"] + tail, item_rows(nbs, "notebook"),
      [52, 10, 14, 11, 8, 9, 40, 10, 30, 30, 8, 26, 13, 25], answer_col=13, answer_values=ANSWERS)

configs = sorted(p for p in items if p.startswith("configs/"))
sheet("Configs", ["Path", "Purpose", "Owner (proposed)", "Last change", "Lines", "Named in (files)"] + tail,
      item_rows(configs, "plain"), [58, 10, 14, 11, 7, 9, 30, 30, 8, 26, 13, 25], answer_col=11, answer_values=ANSWERS)

other = sorted(p for p in items if p.startswith("docs/") or p.count("/") == 0)
sheet("Docs and root", ["Path", "Purpose", "Owner (proposed)", "Last change", "Lines", "Named in (files)"] + tail,
      item_rows(other, "plain"), [46, 10, 14, 11, 7, 9, 30, 30, 8, 26, 13, 25], answer_col=11, answer_values=ANSWERS)

# ---- Branches --------------------------------------------------------------------------------
def branch_decision(b):
    if b["merged"] == "True":
        return "Delete (merged)"
    if b["active"] == "True":
        return "Keep: merge or close before cleaning shared files"
    return "Owner: merge, keep or delete"


brows = [[b["branch"].replace("origin/", ""), owner(b["author"]), b["last_commit"], b["ahead"], b["behind"],
          b["files_changed"], "merged" if b["merged"] == "True" else ("active" if b["active"] == "True" else "stale"),
          branch_decision(b), "P8", "", ""] for b in branches]
sheet("Branches", ["Branch", "Owner (last committer)", "Last commit", "Commits ahead of master", "Behind master",
                   "Files changed", "Status", "Proposed decision", "Problem", "Owner answer", "Comment"],
      brows, [46, 14, 11, 9, 9, 9, 9, 40, 8, 13, 25], answer_col=10, answer_values=ANSWERS)

# ---- Bucket ----------------------------------------------------------------------------------
def bucket_decision(prefix):
    if prefix.startswith("model_runs/avichait/"):
        return "Delete: copies of model_runs/eran (owner confirms)", "P2"
    if prefix.startswith("model_runs/api models/"):
        return "Keep: only release; decide its permanent place (SW-630)", "P1"
    if prefix.startswith("model_runs/"):
        return "Owner: publish runs worth keeping, then remove the rest", "P1"
    if prefix.startswith("datasets_models/") and "/datasets/" in prefix:
        return "Keep; publish folders without a manifest", "P9"
    if prefix.startswith("datasets_models/") and "/results/" in prefix:
        return "Keep; runs without a record: owner decides", "P1"
    if prefix.startswith("Gilad_data/"):
        return "Owner decides", "P1"
    if prefix.startswith("_iam-smoke-tests"):
        return "Remove (test object)", ""
    return "Keep", ""


BUCKET_OWNERS = {"avichai": "Avichai", "avichait": "Avichai", "eran": "Eran", "gilad": "Gilad"}


def bucket_owner(prefix):
    parts = prefix.split("/")
    if parts[0] == "model_runs" and len(parts) > 2 and parts[1] in BUCKET_OWNERS:
        return BUCKET_OWNERS[parts[1]]
    if parts[0] == "Gilad_data":
        return "Gilad"
    return ""


bucket_rows = []
for r in prefixes:
    depth = int(r["depth"])
    if depth > 3 or (depth == 3 and not r["prefix"].startswith(("model_runs/", "datasets_models/"))):
        continue
    decision, prob = bucket_decision(r["prefix"])
    bucket_rows.append([r["prefix"], bucket_owner(r["prefix"]), r["objects"], r["gb"], r["oldest"], r["newest"], r["record_files"],
                        r["in_documented_layout"], decision, prob, "", ""])
sheet("Bucket", ["Folder (nanose_ml)", "Owner (proposed)", "Objects", "GB", "Oldest", "Newest", "Record files",
                 "In documented layout", "Proposed decision", "Problem", "Owner answer", "Comment"],
      bucket_rows, [62, 14, 9, 8, 11, 11, 40, 10, 44, 8, 13, 25], answer_col=11, answer_values=ANSWERS)

# ---- Files must still work after fix (was 'Must keep working') ------------------------------------------------------------------------
USE = ["Yes, weekly", "Yes, rarely", "No"]
cli = ["run", "stage", "holdout", "publish-results", "publish-model", "publish-models", "runs list", "runs pull"]
mk = [[f"lucia_pipeline.py {c}", "Pipeline command", "Gilad", ""] for c in cli]
for p in scripts:
    if items[p]["entry_point"] == "yes" and p != "scripts/lucia_pipeline.py":
        mk.append([p, "Script", owner(items[p]["main_author"]), flags[p]["purpose"]])
for p in nbs:
    if p.startswith("notebooks/pipeline/") or p.startswith("notebooks/gilad/"):
        mk.append([p, "Notebook", owner(items[p]["main_author"]), ""])
    elif f"see {USE_SHEET}" in decide(p, flags[p])[0]:
        # 2026-12-07: every notebook the Notebooks sheet sends here must be listed here
        mk.append([p, "Notebook", item_owner(p, items[p]["main_author"]), flags[p]["purpose"]])
for p in ("model_dashboard/builder.py", "model_dashboard/service/app.py", "cloudbuild.yaml"):
    mk.append([p, "Dashboard / build", owner(items[p]["main_author"]), flags[p]["purpose"]])
sheet(USE_SHEET, ["What", "Kind", "Main user (proposed)", "Purpose", "Do you still use this?", "Comment"],
      [r + ["", ""] for r in mk], [52, 16, 18, 50, 16, 30], answer_col=5, answer_values=USE)

# ---- Proposed layout -------------------------------------------------------------------------
layout = [
    ("src/", "core, core/stages, core/config, datasets, utils, visualization", "Same structure; remove items marked Remove", "P4, P5"),
    ("scripts/", "Pipeline command, tools, tuning, 4 one-off pin_* scripts", "Pipeline command and tools only; one-off scripts removed or archived", "P4"),
    ("notebooks/pipeline/", "Production notebooks (thin and full)", "Unchanged", ""),
    ("notebooks/<person>/", "avichai 16, gilad 13, lenny/archive 18, General 2", "Personal folders kept by their owners; non-runnable notebooks per P3", "P3"),
    ("configs/", "datasets, experiments, pipeline, pipeline/models", "Unchanged; configs named nowhere per owner", "P4"),
    ("Root requirements", "5 files", "One requirements file plus the lock file", "P6"),
    ("docs/", "21 docs, 8 may be stale", "Updated docs; bucket layout section matches the bucket", "P7"),
    ("Branches", "97 remote", "Merged branches deleted; stale ones decided by owners", "P8"),
    ("Bucket: datasets_models/<study>/datasets/", "13 published, 5 without manifest", "Every dataset in use has a manifest", "P9"),
    ("Bucket: datasets_models/<study>/results/", "3 listable runs", "All kept runs published here, with a dataset block", "P1"),
    ("Bucket: model_runs/<person>/", "85% of objects, copies", "Working area only; copies deleted; kept runs published", "P1, P2"),
    ("Bucket: release location", "model_runs/api models/", "Decided with SW-630 (release package)", "P1"),
]
sheet("Proposed layout", ["Area", "Today", "Proposed", "Problem", "Your choice", "Comment"],
      [list(r) + ["", ""] for r in layout], [36, 44, 56, 10, 14, 30], answer_col=5, answer_values=ANSWERS)

# ---- Read me ---------------------------------------------------------------------------------
rm = wb.active
rm.title = "Read me"
info = [
    ("SW-634: codebase inventory and cleanup proposal", ""),
    ("Goal", "Show what is in the lucia repository and the nanose_ml bucket, what is used, and propose a cleanup. "
             "Nothing is changed yet: the cleanup itself is a later ticket."),
    ("How to review", "1. Files must still work after fix: answer 'Do you still use this?' for every row you run, not only rows "
                      "with your name. Your answers decide what must be protected and what can be removed. "
                      "2. Problems: Avichai decides each problem (pick an option where there is one); Gilad comments. "
                      "3. Your rows: on Code, Scripts, Notebooks, Configs, Docs and root, Branches and Bucket, filter "
                      "'Owner (proposed)' for your name and answer in 'Owner answer'. "
                      "4. Proposed layout: Avichai agrees or changes the overall target."),
    ("Answers", "Agree / Change / Keep instead / Remove instead. Use Comment for details."),
    ("Owner (proposed)", "Personal notebook and bucket folders: the folder's person. Everything else: main author in git "
                         "history. Please correct it if wrong."),
    ("Used by (entry points)", "Which ways of running the code reach the file through imports: pipeline CLI, other scripts, "
                               "pipeline notebooks, personal notebooks, dashboard, tests."),
    ("Source", "lucia master 3bb79ed, bucket nanose_ml, both on 2026-12-04. Static analysis: code loaded "
               "in other ways may show as unused, so owners confirm before anything is removed."),
    ("Not covered", "Tests (kept as they are), notebook outputs (not read), bucket file contents (names and sizes only)."),
]
for a, b in info:
    rm.append([a, b])
rm["A1"].font = Font(bold=True, size=14)
for row in rm.iter_rows(min_row=2):
    row[0].font = Font(bold=True)
    for c in row:
        c.alignment = WRAP
rm.column_dimensions["A"].width = 24
rm.column_dimensions["B"].width = 110

for name in wb.sheetnames:
    if name == "Problems":
        for row in wb[name].iter_rows(min_row=2, max_col=2):
            for c in row:
                c.fill = PROBLEM
# Sheet order set by Tram on 2026-12-07 (review order: usage first, then problems, then file rows).
ORDER = ["Read me", USE_SHEET, "Problems", "Code", "Scripts", "Notebooks", "Docs and root", "Configs",
         "Branches", "Bucket", "Proposed layout"]
wb._sheets.sort(key=lambda ws: ORDER.index(ws.title))
wb.save(OUT)
print("saved", OUT, {n: wb[n].max_row - 1 for n in wb.sheetnames})
