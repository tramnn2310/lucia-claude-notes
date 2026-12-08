# SW-634 meeting with Gilad, 2026-12-08 16:00 (60 min)

**Goal:** Gilad's answers on his own rows and his comments on every problem, so the cleanup tickets
(SW-646 branches, SW-647 bucket, SW-648 repository, SW-649 docs) can start. Avichai makes the final call on the
problems; Gilad decides his own rows.

Open `SW-634_codebase-inventory.xlsx` and follow the workbook's review order: Files must still work after fix,
then Problems (with his rows for each one), then Proposed layout. Write answers as he gives them, or note them and
I fill them in after.

| Time | Part | Minutes |
|---|---|---|
| 16:00 | 0. Opening | 3 |
| 16:03 | 1. Files must still work after fix | 8 |
| 16:11 | 2. Problems P1 to P11, with his rows | 35 |
| 16:46 | 3. Proposed layout | 5 |
| 16:51 | 4. Wrap-up | 5 |
| 16:56 | Buffer | 4 |

## 0. Opening (3 min)

- Purpose: agree what to keep, archive or delete before any cleanup starts. Nothing gets deleted today.
- How decisions work: he decides his own rows; Avichai decides the problems; Gilad's comments go to Avichai.
- After the meeting: the answers go into four tickets (branches, bucket, repository, docs).

## 1. Files must still work after fix (8 min)

27 rows name Gilad as main user: 8 `lucia_pipeline.py` commands, 4 scripts, 11 notebooks in `notebooks/gilad/`,
4 production notebooks in `notebooks/pipeline/`.

- [ ] "Is there anything on this list you **no longer use**?" Every row he doesn't name counts as "yes".
- [ ] "Do you run anything that is **not** on this list?" (A missing row is the biggest risk: it would not be protected.)
- [ ] 2 notebooks in his folder are marked as Avichai's (`pipeline_v2_holdout_training.ipynb`, `..._rm_features.ipynb`). Correct?
- [ ] `scripts/lucia_pipeline_parallel.py` is on this list **and** proposed for archive (P4). Which is right?

## 2. Problems, with his rows (35 min)

### P1 Runs are hard to find (5 min)
- Explain: `runs list` finds only published runs. Most runs sit in `model_runs/<person>/` without a record of their dataset.
- [ ] Comment on options A (publish selected old runs), B (new runs only), C (index of old runs).
- [ ] **His bucket rows:** `model_runs/gilad/` (635 objects, 2 GB; mostly `relive_beta/`, plus
  `lucia 550 for report/` 1 GB) and `Gilad_data/` (15 objects, 4 relive dataset folders). Which runs are worth
  publishing with `publish-results`? Can the rest be removed?
- [ ] Heads-up, **SW-642**: new runs will record their data source and code state in the run record. This touches his
  `v2_pipeline_run.py` and `config/model.py`. Any objection, or anything he wants recorded?

### P2 Copies in the bucket (1 min)
- Not his folders (Avichai's and Eran's copies). Inform only; ask for a comment.

### P3 Notebooks that cannot run (3 min)
- You chose A (keep as archive, labelled not runnable).
- [ ] `src/core/Feature_Extraction_BB_June3_LUCIA.py` only re-exports functions for 7 old notebooks. OK to remove it
  once those notebooks are archived?

### P4 Unused and one-off code (7 min)
You chose B (move to an archive folder). Note: moving a `src/` module breaks the notebooks that import it, so if
he still uses those notebooks, the answer is "keep".

| File | Why it is flagged | His answer |
|---|---|---|
| `src/core/ensemble_decisions.py` | No caller; documented as a manual tool in `HOLDOUT_TRAINING.md` | |
| `src/core/sensor_fusion.py` | Only a test uses it | |
| `src/core/site_leading_features.py` (1,059 lines) | Only `site_leading_features.ipynb` uses it | |
| `src/visualization/heat_vis.py` (3,198 lines) | Only personal notebooks use it (6 files, e.g. `heatmaps_lucia*`) | |
| `scripts/lucia_pipeline_parallel.py` | Named nowhere (see part 1) | |
| `configs/pipeline/example_run_relive.yaml` | Named nowhere: keep as example or remove? | |

### P5 Duplicate code (2 min)
- `eran_preprocess.py` vs `grid_clean_preprocess.py` (71% identical); merge after Eran's branches merge.
- [ ] Comment? Does he use either?

### P6 Requirements files (2 min)
- 5 requirements files; proposal: one requirements file plus the lock file.
- [ ] **His row:** `requirements_advanced.txt`. Still needed for anything, or OK to remove?

### P7 Docs out of date (4 min)
- Heads-up: a small docs PR will fix only the definite broken references (deleted modules, missing paths) in his
  docs: `pipeline_v2_canonical_modules.md`, `PIPELINE_V2_ARCHITECTURE.md` (2 lines), `REPRESENTATION_PROJECT_ONBOARDING.md` (1 line).
- [ ] `pipeline_v2_configuration.md` describes a "lab route" (L152-155, L172, L397) whose files have never been on
  master. Is it coming from one of his branches, or should the text be removed?
- [ ] `PIPELINE_V2_USER_GUIDE.md` and `Gilad relive beta pipeline run.md`: no broken paths, but do the descriptions
  still match the code? Should `Gilad relive beta pipeline run.md` (a run record) stay in `docs/`?

### P8 Too many branches (6 min)
- **16 merged branches** (fully in master): tell him they will be deleted. No decision needed.
- [ ] **4 active branches:** `gilad/relive_type5_beta`, `gilad/pipeline_sensor_clusters`, `gilad_pr_9_NOV`,
  `pipeline_v2_pr_clean_code`. **When can each be merged or closed?** Shared files (`train.py`, `holdout.py`,
  `model_report.py`, `feature_extraction.py`, configs) are only cleaned after they merge, to avoid conflicts.
- [ ] **9 stale branches** (last commit 2026-08-26 or older): "OK to delete all 9 unless you name one to keep?"
  `gilad/limonene_spiking` has a separate history (not based on master).

### P9 Unpublished datasets in use (2 min)
- 5 dataset folders have no manifest. Results exist for 2 (`LI_TYPE2_BP`, `RI_TYPE2`); 3 are used by nothing found.
- [ ] Does he know these datasets? Should the 2 used ones be published with his `publish_clinical_dataset.py`, and by whom?

### P10 Very large files (1 min)
- Most are his (`model_report.py` 8,737 lines, `heat_vis.py`, `unit_report.py`, `feature_extraction.py`, `train.py`).
- [ ] Agree: no split in this cleanup, a later ticket.

### P11 Dashboard (2 min)
- Proposal: keep `model_dashboard/` as the shared viewer and fix it to read Pipeline V2 runs (today it ignores
  `Test_*` results and looks for old-pipeline file names, so V2 runs show no headline metrics and no ROC).
- [ ] His grid dashboard (`holdout_grid_dashboard.py` on `gilad/relive_type5_beta`) is a different, live tool.
  **Move it to master as a separate tool, or keep it on his branch?** (SW-624 comment from 2026-11-30 unanswered.)

## 3. Proposed layout (5 min)

Walk the 12 rows of the sheet. Avichai agrees the target; ask Gilad for comments, mainly on:
- [ ] `src/` keeps its structure, items marked Remove removed.
- [ ] `notebooks/<person>/` kept by owners; non-runnable ones per P3.
- [ ] Bucket: `datasets_models/<study>/results/` holds all kept runs (published); `model_runs/<person>/` becomes a
  working area only.

## 4. Wrap-up (5 min)

- Read back the decisions and the open items, with who and by when (e.g. active-branch merge dates).
- Anything he wants to check later: agree a date to reply.

## If time runs short

Protect these, in order: P8 active-branch dates and stale-branch OK (blocks SW-646), P4 keep/archive table
(blocks SW-648), Files must still work after fix (protects his work), P1 his bucket folders (blocks SW-647).
P2, P5, P10 can be one-line comments.

## Before leaving the meeting, check you have

- [ ] Part 1: list of files he no longer uses, and anything missing from the list
- [ ] P1: which of his runs to publish; OK to remove the rest
- [ ] P4: one answer per row of the table (6)
- [ ] P6: `requirements_advanced.txt`
- [ ] P7: lab route text; his two docs
- [ ] P8: merge/close date for each of the 4 active branches; OK on the 9 stale ones
- [ ] P9: who publishes `LI_TYPE2_BP` / `RI_TYPE2`
- [ ] P11: where the grid dashboard lives

## After the meeting

Send me his answers; I fill in the workbook and update SW-646 to SW-649.
