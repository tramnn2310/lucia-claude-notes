# SW-634 step 2: automatic inventory (2026-12-04)

Repo: lucia master `3bb79ed` (fetched 2026-12-04). Script: `.claude.local/scripts/sw634/inventory.py`
(read-only; Python 3.12 on the TramNN2 machine). Re-run:
`python inventory.py "C:/10. NANOSE/lucia" "<notes>/SW-634_inventory"`.

## Files

| File | Contents |
|---|---|
| `items.csv` | 287 tracked files in `src`, `scripts`, `configs`, `notebooks`, `model_dashboard`, `tests`, `docs` and root: lines, first/last commit, main author, authors, commits in 90 days, entry point, imported by (all, tests, notebooks), broken imports, named by, canonical status, changes on active branches |
| `import_edges.csv` | 462 import links between repo files (Python and notebook code cells) |
| `branches.csv` | 97 remote branches: last commit, author, ahead/behind master, merged, active, files changed |
| `branch_files.csv` | Files changed per unmerged branch |
| `run_info.json` | Commit, date, counts, canonical lists parsed from the doc |

## First results (inputs to step 3, not decisions)

- **Unused code:** `src/core/feature_selection_stable.py` (786 lines, Eran, 2026-09-10): nothing imports or names it.
- **Only tests use it:** `src/core/eran_preprocess.py`, `src/core/sensor_fusion.py`,
  `scripts/delete_pipeline_run.py`, `scripts/pin_type278_gilad_datasets.py`, `scripts/run_pipeline_parity.py`
  (scripts are entry points, so still used by people).
- **Broken notebooks:** 19 notebooks import modules that no longer exist (17 in `notebooks/lenny/archive`,
  2 in `notebooks/avichai`), e.g. `src.core.train2`, `src.core.processing_aligned_june3`, `src.infra.labels`.
  They cannot run as they are.
- **Canonical doc is out of date:** of the 5 "not canonical" modules it lists, only
  `src/core/Feature_Extraction_BB_June3_LUCIA.py` still exists (imported by 7 notebooks); the other 4 are
  already deleted. It also mentions `training.py`, which no longer exists.
- **Very large files (over 2,000 lines):** `model_report.py` 8,737, `heat_vis.py` 3,198, `unit_report.py` 3,062,
  `feature_extraction.py` 2,755, `train.py` 2,255; plus `model_dashboard/service/app.py` 2,758.
- **Core files most used:** `v2_pipeline_run.py` (imported by 47 files: 19 notebooks, 15 tests),
  `model_report.py` (18), `feature_extraction.py` (13), `train.py` (10).
- **One-off scripts:** 4 `pin_*` dataset scripts (Eran, 2026-09-26); 3 not referenced anywhere.
  `scripts/lucia_pipeline_parallel.py` is not referenced anywhere either.
- **Requirements:** 5 files. `requirements_pipeline.txt` last changed 2025-07-15, `requirements_advanced.txt`
  2026-07-07; `requirements.txt` is named nowhere; the lock file is named in 8 places.
- **Dashboard:** `model_dashboard/` stands alone (nothing in `src` imports it), last changed 2026-09-19,
  one author; Tony's unmerged dashboard branch and Gilad's holdout grid dashboard also exist (SW-624).
- **Notebooks:** 62; 45 import repo modules. `notebooks/lenny/archive` (18) is already an archive.
  Personal folders: avichai 16, gilad 13, lenny 18, General 2; `pipeline/` 13 (thin and full, per
  `NOTEBOOK_MIGRATION.md`).
- **Configs:** all 27 are named somewhere; `validation_only.yaml` is changed on 13 active branches.
  `configs/experiments/feature_selection_mrmr_consensus.yaml` and `configs/pipeline/example_run_relive.yaml`
  are named nowhere.
- **Branches:** 97 remote; 39 merged (can be deleted after owners agree), 58 unmerged, 22 active
  (unmerged, commit in the last 60 days). Busiest conflict areas: `config/validate.py` (18 active
  branches), `stages/preprocessing.py` (13), `stages/features.py` (11), `grid_clean_preprocess.py` (10).
  Cleanup of these files must wait for those branches.

## Limits

- Static analysis: dynamic use (strings built at run time, `sys.path` tricks) can be missed; owners confirm "unused".
- Git history without rename tracking: moved files show the move date as first commit
  (e.g. all of `notebooks/lenny/archive` shows 2026-09-07).
- Author names are not merged yet: Gilad / Gilad Feinberg / giladf, Lenny Aharon / lenny aharon,
  tramnn2310 / Nguyen Ngoc Tram. `ndthanh20` is the main author of `model_dashboard/`; identity to confirm.
- Notebook outputs were not read; only code and markdown cells.
- Bucket not covered yet (step 4).

# SW-634 step 3: flags (2026-12-04)

Script: `.claude.local/scripts/sw634/flags.py` (rules from the plan). Output: `flags.csv` (287 rows: purpose
from each module's docstring, which entry points reach it, flags, notes). 85 items flagged. A flag
proposes a decision; it does not make one.

| Flag | Items | Main cases |
|---|---|---|
| Conflict risk (changed on 3+ active branches) | 45 | `config/validate.py` (18), `stages/preprocessing.py` (13), `stages/features.py` (11), `grid_clean_preprocess.py` (10) |
| Broken imports | 19 | 17 notebooks in `notebooks/lenny/archive`, 2 in `notebooks/avichai` |
| Very large (over 2,000 lines) | 10 | 6 Python files (`model_report.py` 8,737 ...) and 4 notebooks |
| Doc may be stale | 8 | Docs naming files changed more than 14 days after the doc, incl. `pipeline_v2_canonical_modules.md`, `NOTEBOOK_MIGRATION.md`, `PIPELINE_V2_USER_GUIDE.md` |
| Only personal notebooks or tests use it | 5 | `heat_vis.py` (3,198 lines), `site_leading_features.py`, `Feature_Extraction_BB_June3_LUCIA.py`, `eran_preprocess.py`, `sensor_fusion.py` |
| One-off scripts | 4 | `scripts/pin_*` dataset pinning scripts (Eran, 2026-09-26) |
| Reached by no entry point | 2 | `feature_selection_stable.py` (also unused), `ensemble_decisions.py` (described in `HOLDOUT_TRAINING.md` as a manual tool, but no CLI) |
| Config named nowhere | 2 | `feature_selection_mrmr_consensus.yaml`, `example_run_relive.yaml` |
| Not canonical | 1 | `Feature_Extraction_BB_June3_LUCIA.py` (64-line re-export, 7 notebooks) |
| Old notebook named nowhere | 1 | `notebooks/avichai/co2_graph_analizer.ipynb` |

## How the code behaves (from the import graph)

- The pipeline CLI (`scripts/lucia_pipeline.py`) reaches 57 of the 71 `src` modules: the production path is
  the stage functions in `src/core/stages/` plus config, datasets and the canonical modules.
- The 14 `src` modules it does not reach are tuning code (3, used by `scripts/tune_*`), scoring of saved
  models (`saved_model_inference.py`, `holdout_estimation.py`, used by `scripts/estimate_holdout_run.py`),
  notebook-only analysis (`heat_vis.py`, `site_leading_features.py`, the re-export), Eran's preprocess and
  sensor fusion (tests only), and 2 with no caller.
- `model_dashboard/` is separate: nothing in `src` imports it and it imports nothing from `src`.

## Duplicate check (measured, not guessed)

| Pair | Line similarity | Verdict |
|---|---|---|
| `eran_preprocess.py` vs `grid_clean_preprocess.py` | 71% | **Duplicate**: same GRID_CLEAN defaults; Eran's copy is used only by tests but changed on 9 active branches |
| `saved_model_inference.py` vs `holdout_estimation.py` | 9% | Not a duplicate: the second builds on the first |
| `utils/config.py` vs `core/config/paths.py` | 2% | Not a duplicate in code; both hold paths, so check overlap of meaning |
| `utils/gcs_utils.py` vs `datasets/gcs_store.py` | 4% | Not a duplicate in code; two GCS helper modules (plus `model_dashboard/storage.py`) |
| `processing.py` vs `signal_alignment.py` | 8% | Different alignment methods |
| `feature_selection_stable.py` vs `feature_selection_poolsel.py` | 10% | Different methods; the first is unused |
| lucia scoring vs `nanose_infra.prediction` | not measured | Known duplicate across repos (SW-633): preprocessing, features, scoring |
