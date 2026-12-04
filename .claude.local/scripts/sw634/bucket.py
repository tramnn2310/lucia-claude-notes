"""SW-634 step 4: bucket inventory from an object listing (names, sizes, dates only).

Usage:
  gcloud storage ls -l "gs://nanose_ml/**" > listing.txt      (keep listing.txt outside the repos)
  python bucket.py listing.txt <inventory dir>

Writes bucket_prefixes.csv (totals per folder) and bucket_folders.csv (one row per experiment-level
folder with the record files it holds). No object is opened; only folder names are written out.
"""
import collections
import csv
import os
import re
import sys

LISTING, OUT = sys.argv[1], sys.argv[2]
BUCKET = "gs://nanose_ml/"
RECORDS = {
    "manifest.json": "lucia run or dataset manifest",
    "realtime-release-manifest.json": "release manifest",
    "publication.json": "ad hoc publication record",
    "study.json": "ad hoc study record",
    "resolved_config.yaml": "resolved config",
    "run_config.json": "holdout run config",
}

objects = []
line_re = re.compile(r"^\s*(\d+)\s+(\d{4}-\d{2}-\d{2})T\S*\s+(gs://.+?)\s*$")
for line in open(LISTING, encoding="utf-8", errors="replace"):
    m = line_re.match(line)
    if m and m.group(3).startswith(BUCKET):
        objects.append((int(m.group(1)), m.group(2), m.group(3)[len(BUCKET):]))


def ext_of(name):
    base = name.rsplit("/", 1)[-1]
    return os.path.splitext(base)[1].lower() or "(none)"


def summarize(rows):
    exts = collections.Counter(ext_of(n) for _, _, n in rows)
    names = collections.Counter(n.rsplit("/", 1)[-1] for _, _, n in rows)
    return {
        "objects": len(rows),
        "gb": round(sum(s for s, _, _ in rows) / 1e9, 3),
        "oldest": min(d for _, d, _ in rows),
        "newest": max(d for _, d, _ in rows),
        "joblib": exts[".joblib"],
        "pkl": exts[".pkl"],
        "record_files": "; ".join(f"{k} x{names[k]}" for k in RECORDS if names[k]),
        "top_types": ", ".join(f"{e} {n}" for e, n in exts.most_common(4)),
    }


def area(name):
    parts = name.split("/")
    if parts[0] == "datasets_models" and len(parts) > 2:
        return "/".join(parts[:3])
    if parts[0] == "model_runs" and len(parts) > 1:
        return "/".join(parts[:2])
    return parts[0] if len(parts) > 1 else "(bucket root)"


# ---- totals per prefix (depth 1-3, plus the per-person and per-dataset levels) -------------
by_prefix = collections.defaultdict(list)
for row in objects:
    parts = row[2].split("/")[:-1]
    for depth in range(1, min(len(parts), 4) + 1):
        by_prefix["/".join(parts[:depth]) + "/"].append(row)
    if not parts:
        by_prefix["(bucket root)"].append(row)

documented = ("datasets_models/lucia/datasets/", "datasets_models/lucia/results/", "datasets_models/lucia/models/")
prefix_rows = []
for prefix, rows in sorted(by_prefix.items()):
    depth = prefix.count("/")
    if depth > 4:
        continue
    prefix_rows.append({"prefix": prefix, "depth": depth,
                        "in_documented_layout": "yes" if prefix.startswith(documented) else "",
                        **summarize(rows)})

# ---- experiment-level folders: what record each one has ---------------------------------------
def folder_key(name):
    parts = name.split("/")
    if parts[:2] == ["datasets_models", parts[1]] and len(parts) > 3 and parts[2] == "results":
        rest = parts[3:]
        # documented: <dataset>/<owner>/<experiment>/<run>; seen: <dataset>/sites_<...>/<owner>/<experiment>/<run>
        level = 4 if len(rest) > 1 and rest[1].startswith("sites_") else 3
        return "/".join(parts[:3 + level]), "results (selection level)" if level == 4 else "results"
    if parts[:2] == ["datasets_models", parts[1]] and len(parts) > 3 and parts[2] == "datasets":
        return "/".join(parts[:4]), "dataset"
    if parts[0] == "model_runs" and len(parts) > 3:
        return "/".join(parts[:3]), "model_runs"
    if parts[0] == "Gilad_data" and len(parts) > 2:
        return "/".join(parts[:2]), "Gilad_data"
    return None, None


folders = collections.defaultdict(list)
kinds = {}
for row in objects:
    key, kind = folder_key(row[2])
    if key:
        folders[key].append(row)
        kinds[key] = kind

folder_rows = []
for key, rows in sorted(folders.items()):
    s = summarize(rows)
    names = {n.rsplit("/", 1)[-1] for _, _, n in rows}
    if "realtime-release-manifest.json" in names:
        record = "release manifest"
    elif "manifest.json" in names:
        record = "lucia manifest"
    elif names & {"publication.json", "study.json"}:
        record = "ad hoc record"
    else:
        record = "none"
    folder_rows.append({"folder": key, "kind": kinds[key], "record": record, **s})

os.makedirs(OUT, exist_ok=True)
for fname, data in (("bucket_prefixes.csv", prefix_rows), ("bucket_folders.csv", folder_rows)):
    with open(os.path.join(OUT, fname), "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)

print(f"{len(objects)} objects, {sum(s for s, _, _ in objects) / 1e9:.1f} GB")
for a, n in collections.Counter(area(n) for _, _, n in objects).most_common():
    print(f"  {a}: {n}")
print("folders by kind and record:")
for (k, r), n in sorted(collections.Counter((f["kind"], f["record"]) for f in folder_rows).items()):
    print(f"  {k} / {r}: {n}")
