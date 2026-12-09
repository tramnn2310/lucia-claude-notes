# SW-634 follow-ups that need no decision (2026-12-07)

Work done after the review meeting while decisions are pending. Read-only checks; nothing in `lucia` or the
bucket was changed. Workbook: `.claude.local/docs/SW-634_codebase-inventory.xlsx`.

## P2: are the copies really identical? (bucket metadata only, 2026-12-07)

Compared name, size, CRC32C and MD5 of every object (`gcloud storage objects list`; no file was read).

| Copy | Original | Objects | GB | Result |
|---|---|---|---|---|
| `model_runs/avichait/lucia_197` | `model_runs/eran/H218_G45_NZ_TI12_PWBASE_TWO_RF29_20261129` | 1,175 | 2.80 | all identical |
| `model_runs/avichait/reliv_56` | `model_runs/eran/ERAN57_BP_W4_a050_XGB_REPORTS_PACK` | 750 | 0.32 | all identical |
| `model_runs/avichait/reliv_61` | `model_runs/eran/TYPE1_61_BP_W3_EE_gz350_650_SIX` | 459 | 0.45 | all identical |

- **Proven:** the 2,384 `avichait` objects are byte-identical copies (every object has an MD5). Deleting
  `model_runs/avichait/` loses nothing that is not in `model_runs/eran/`.
- **New:** `model_runs/avichai/{lucia_197, reliv_56, reliv_61}` *also* contain Eran's files (2,745 objects,
  3.6 GB identical in content), mixed with Avichai's own work that exists nowhere else
  (`retrained_with_joblibs/`, `retrained_with_joblibs_UNVERIFIED/`, `README_REPRODUCE.md`,
  `investor_report_model_56.docx`, a label-scheme JSON). These folders cannot be deleted as a whole; only the
  copied subfolders (`extractions/`, `master_run/`, `analysis_reports/`, `oof_cell/`, `clinical_pin/`) can,
  after Avichai confirms his work does not point at them.

## P1: why 91 (now 103) runs have no `dataset` block

Read only the key names and the input paths of the 107 `manifest.json` files in `model_runs/eran/`.

- **They are not an older format.** All 103 are written by the current code, `PipelineRun.to_manifest`
  (`src/core/v2_pipeline_run.py:202`): the run-folder record. The `dataset` block is added only by the
  config-driven runner (`manifest_metadata`, `src/core/config/model.py:104`), i.e. `lucia_pipeline.py run` with a
  dataset config. 52 of the 103 also record git branch/commit/dirty.
- **Root cause:** all 103 ran on Eran's VM (`run_path` under `/home/eranf`) from **local pickle files**, not a
  published dataset: 73 from `/home/eranf/data/GILAD/clinical_data_pickle_files`, 30 from a local
  `.local_artifacts/shadowing_healty_da...` folder. The folders were then copied to the bucket, not published with
  `publish-results`.
- **Correction to the P1 count:** they are not 103 separate runs. They are fold or cell runs (for example
  `folds/r1f01/`) inside **8 experiment folders**: `HEALTY_TYPE2_3models` (30), `H218_..._RF29_20261129` (20),
  `ABMERGE_..._20261102` (11), `ERAN57_BP_W4_...` (10), `TYPE1_61_BP_W3_...` (10),
  `TYPE1_61_CROP_..._20261102` (10), and two new ones from 2026-12-06 (`LUCIA1445_FULL_CROP_...` 10,
  `LUCIA1445_FULL_TIMEHALF_...` 2). The step-4 figure "about 104 distinct runs" counted each fold as a run.
- **Effect on the options:** these runs cannot be made listable by publishing them, because it is unknown which
  published dataset (if any) the local pickles correspond to. Option A for old runs is only possible if Eran can
  name the dataset for each experiment; otherwise option C (an index of where they are) fits.

## P9: which runs use the 5 datasets without a manifest

| Dataset folder | Contents (names, sizes) | Referred to by |
|---|---|---|
| `lucia/datasets/LI_TYPE2_BP` | `..._with_state.pkl` 6.8 MB, `_meta.json`, `_manual_drops.json` | `lucia/results/LI_TYPE2_BP/` (84 objects) |
| `lucia/datasets/RI_TYPE2` | `RI_TYPE2.pkl` 1.6 MB, `_meta.json`, `_manual_drops.json` | ~~probably `lucia/results/RI_TYPE2_BP/`~~ **corrected 2026-12-08:** nothing found; `results/RI_TYPE2_BP/` used a different, local-only pickle (see below) |
| `lucia/datasets/RI_LI_TYPE2_BP` | `..._with_state.pkl` 23.7 MB, `_meta.json` | nothing in the bucket or repo |
| `lucia/datasets/BB_type2_additional_cadidates_2026_12_03` | one 3.7 KB zip | nothing in the bucket or repo |
| `relive/datasets/eran_abmerge_rest75_exactonset` | `features/features_all.pkl` 8 MB + `SHA256SUMS.txt` | nothing by name; it is a **feature table**, not a raw dataset |

Search: object names in the whole bucket (15,865), the 107 run records above, and `git grep` in lucia.
None of the 5 is named in the repo. Step 4 found that the two results folders hold mostly Eran's audit
spreadsheets (3 per experiment). Proposal input: only `LI_TYPE2_BP` and `RI_TYPE2` have results; the other 3 are
not used by anything found, so "publish what is used" means 2 datasets, and the owner decides about the other 3.

## P8: are unmerged branches already on master in content?

Method: for each remote branch not merged into `origin/master` (59 on 2026-12-07; 58 on 2026-12-04), compare
every file the branch changed since its merge-base with master's current version of that file (blob hash).
A branch whose changed files all match master is "on master in content" even if its commits are not.

- **None of the 59 is fully on master in content.** The list owners must answer cannot be shortened this way.
- **`tony/unified-model-dashboard-cloudbuild` is not fully on master**, although Tony said so on SW-624.
  `model_dashboard/service/app.py` matches master; `cloudbuild.yaml` does not: the branch has an extra build
  step `allow-service-to-run-model-dashboard-builder` (grants the Cloud Run service permission to run the
  dashboard builder job, `roles/run.jobsExecutorWithOverrides`) that master lacks. Ask Tony whether that
  permission is set some other way before deleting the branch.
- **4 branches have a separate history** (no common commit with master; all start from root `c7997709`,
  2026-01-21, while master starts from `d5fd0e09`): `eran/hive_tsf_blind_on_lab`,
  `eran/pipeline_for_lab_without_data2`, `gilad/limonene_spiking`, `save_trying` (50-73 commits each, last
  commits 2026-04 to 2026-08). They cannot be merged normally; owners decide keep (as a record) or delete.

## P7: exact stale places in the docs

Method: every `docs/*.md` and `README.md` checked for (a) repo paths that do not exist on master and (b)
`lucia_pipeline.py` subcommands or options the CLI does not define. Examples a reader is meant to create
(`configs/experiments/my_experiment.yaml`) are left out.

| Doc | Stale places | Kind |
|---|---|---|
| `PIPELINE_V2_ARCHITECTURE.md` | L131-195 bucket layout (`sites_` level, `models/` prefix not in the bucket); L376 links `docs/LAB_PIPELINE_END_TO_END.md` (does not exist); L769 `configs/manifests/artifacts` (does not exist) | Reference doc: update |
| `pipeline_v2_configuration.md` | L152-155, L172, L397: a "lab route" (`configs/lab_pipeline/lab_default.yaml`, `scripts/run_lab_pipeline.py`, `scripts/build_lab_reports.py`, `docs/LAB_PIPELINE_END_TO_END.md`) that has never been on master (no deletion in history; likely on an unmerged branch) | Reference doc: remove or mark "not merged" |
| `shared_datasets.md` | L98 `notebooks/General/algo_data_download.sh` (deleted 2026-11-03 by Avichai); L155 `notebooks/scripts` (does not exist) | Reference doc: update |
| `pipeline_v2_canonical_modules.md` | Lists 5 non-canonical modules; 4 are already deleted | Reference doc: update |
| `PIPELINE_V2_MERGE_HANDOFF.md` | 35 places: `oof` and `download-dataset` subcommands, `src/core/oof_runner.py`, 11 `notebooks/gilad/pipeline_v2_*` notebooks, `notebooks/eran/` | Handoff record of a 2026-11-01 merge: label as historical, do not update |
| `REPRESENTATION_PROJECT_ONBOARDING.md` | L361 `notebooks/gilad/lts_shapelets_type2.ipynb` | Update one line |
| `TYPE1_61_CROP_WP_M1_A070_PW2_HANDOFF.md` | L189 `scripts/run_nafld_final_only_1_16cell.py` | Handoff record: label as historical |
| `pipeline_review_findings.md` | 14 old paths | Findings log describing past state: leave as is |

`PIPELINE_V2_USER_GUIDE.md`, `NOTEBOOK_MIGRATION.md`, `SCHEMA_COLUMNS.md`, `PIPELINE_V2_OOF_TSF_MRMR.md` and
`Gilad relive beta pipeline run.md` were flagged in step 3 only because a file they name changed later; this check
found no broken path or command in them. Whether their *descriptions* still match the code needs a read-through.

## P3 + P4: draft cleanup ticket (not created in Jira yet)

**Title:** SW-634 follow-up: archive non-runnable notebooks and unused code

**Scope**
- P3 (Tram's choice A): keep the 19 notebooks whose imports no longer exist as an archive, labelled not runnable.
  - 17 are already in `notebooks/lenny/archive/`: add a `README.md` there saying the notebooks are kept for
    reference and cannot run on current master.
  - 2 are in `notebooks/avichai/` (`label_scheme_import.ipynb`, `lucia_data_analize.ipynb`): move to
    `notebooks/avichai/archive/` with the same README, after Avichai confirms.
- P4 (Tram's choice B): move unused and one-off code to an archive folder, after each owner confirms:
  - Scripts: the 4 `pin_*` scripts (Eran) and `lucia_pipeline_parallel.py` (Gilad) to `scripts/archive/`.
  - Code: `src/core/feature_selection_stable.py` (Eran; nothing uses it).
  - Configs: `configs/experiments/feature_selection_mrmr_consensus.yaml` (Eran),
    `configs/pipeline/example_run_relive.yaml` (Gilad), unless the owner keeps it as an example.
- Out of scope: items whose owner answers "keep"; `src/core/ensemble_decisions.py` (documented as a manual tool
  in `HOLDOUT_TRAINING.md`) unless Gilad says remove; `Feature_Extraction_BB_June3_LUCIA.py` (7 notebooks still
  import it); the other P4-row modules with "Owner: keep or remove" (`sensor_fusion.py`,
  `site_leading_features.py`, `heat_vis.py`) until their owner answers.

**Definition of Done**
- Every moved file has an owner confirmation recorded in the workbook ("Owner answer").
- Archive folders exist with a README stating "not maintained, may not run".
- Nothing outside the archive imports or names a moved file (re-run `scripts/sw634/inventory.py`).
- Pipeline tests pass; the `Files must still work after fix` items answered "Yes" still run.
- Docs that named a moved file are updated (P7 list below).

**Open points before creating it**
- Moving `src/` modules into an archive folder breaks any import of them. For `src/`, deleting (kept in git
  history) may be cleaner than an archive folder; check with Gilad.
- Do run records or reports name the `pin_*` scripts (dataset reproduction)? If so, archiving keeps them findable.
- **Correction to step 3:** `pin_type278_gilad_datasets.py` is *not* named nowhere.
  `tests/unit/test_gilad_cut_window.py:23` imports `apply_short_trace_cut_overrides` from it by bare module name
  (the test puts `scripts/` on the import path; the inventory resolver only matched `scripts.`-style imports).
  Moving it breaks that test: either move the function into `src/` first, or archive the test with it. The other
  3 `pin_*` scripts, `lucia_pipeline_parallel.py` and `feature_selection_stable.py` are named nowhere else
  (`grep`, 2026-12-07).

## P11 dashboard check (2026-12-08)

**1. Does `model_dashboard.builder` work on a Pipeline V2 run?** Partly.
- Ran the builder (master, `builder_requirements.txt`) on a made-up V2-shaped folder (no real data):
  `full_results_<suffix>.csv` + `patient_level_statistics_<suffix>.csv`, as `src/core/stages/holdout.py:1314-1322`
  writes them. It finds the run, writes the bundle, no missing expected files.
- **Gap 1, metrics:** `_parse_full_results` (`breath_v2_adapter.py:212`) reads only `Train_*` and `Validation_*`.
  V2 writes `Test_*` too (`src/core/train.py:342`). Test results are never shown, and the headline is empty when a
  run has no validation set.
- **Gap 2, old-pipeline files:** half of the patterns (`excel/blind/*_TEST.xlsx`, `models/model_blind_*`,
  `roc_points.csv`) are from the old `breath_pipeline_v2`; nothing on master writes them. V2-only files
  (`trace_level_statistics_*`, `predictions_long_all_holdouts.parquet`, `selected_features_*`,
  `file_write_time_*`) are not read. So no ROC curve for V2 runs unless an HTML report holds one.
- Minor: on Windows a local output folder that does not exist yet is taken as a bucket path
  (`storage.py:parse_location`). Linux/Cloud Run not affected.
- No tests for `model_dashboard/` on master.

**2. Grid dashboard (`gilad/relive_type5_beta`, `src/visualization/holdout_grid_dashboard.py`, 944 lines, last
commit 2026-12-03)** is a different tool, not a duplicate:
- Live, local Dash app on the VM while a holdout grid trains (`grid_cells.json`, `holdout.log` progress,
  `permutation_metrics.csv` per holdout). `model_dashboard` is a Cloud Run catalog of finished runs from GCS.
- Interactive per model: `low_acc` slider, draggable ROC operating point applied to train/validation/test/
  estimation, pooled as the `model_reports` stage does. `model_dashboard` draws a fixed greyzone sweet-spot chart.
- Has its own doc (`docs/HOLDOUT_GRID_DASHBOARD.md`) and launcher scripts; not on master.

**3. Tony's build step (P8 correction).** Master removed it on purpose: commit `40326c1` (2026-11-03, Tony,
"Remove model dashboard IAM binding step from Cloud Build"). The README on master says the CI account cannot set
IAM policy and the permission is granted once by hand. Tony's branch stops at 2026-09-19, before that commit, so
the "extra step" is old code, not missing work. The branch has nothing master needs.

**Proposal input for P11 (for the Gilad/Avichai decision):**
- Keep `model_dashboard/` as the shared viewer; fix the adapter for V2 (read `Test_*`, V2 file names), drop the
  old-pipeline patterns, add tests.
- Grid dashboard: Gilad decides whether it goes to master as a separate live tool (with its doc) or stays on his
  branch.

## P9 follow-up: how the unpublished datasets were filtered (2026-12-08)

Asked in the 2026-12-08 meeting. Method: GCS MD5 of every object under `datasets_models/{lucia,relive}/datasets/`
(128); keys, paths, hashes and counts of the `_meta.json` files and published `manifest.json` files. No pickle opened.
(The first structure print also showed the first entry of the two `_manual_drops.json` lists, which holds
pseudonymous patient IDs; those files were deleted locally and the IDs are not recorded here.)

- **No exact copies:** no unpublished pickle has the same MD5 as any published file. All are derived files.
- **`LI_TYPE2_BP` (traceable).** `_meta.json` records `source_gcs_uri` =
  `lucia/datasets/clinical-li-site1-ri-site1-2026-11-03/data/full_LI-Site1_2026-11-03.pkl`, and its `source_sha256`
  matches that file's sha256 in the published manifest (the identical file is also in `clinical-all-sites-2026-11-05`).
  Filter recorded in the meta: breath 2, sensor `type_2`; validity reasons (SHADOWING, scan not complete,
  small spike); a length gate (campaign `above` 122 vs global default 90); manual drops from a local file
  (`/home/eranf/data/lucia_ds_scan/li_b2_manual_drops.json`; uploaded copy: 2 whole exams, 86 channels dropped,
  72 channels force-included); 2 late drops. Result: 388 traces, 72 patients, 73 exams.
- **`RI_TYPE2` (not traceable).** `_meta.json` has no source URI or source hash. Its input is a local file
  (`source_measurements` = `/home/eranf/data/lucia_ds_scan/ri_b2_rise.pkl`); manual drops from a local file
  (uploaded copy: 5 whole exams, 36 channels, 21 force-included). 938 traces, 104 patients, 109 exams. Which
  published RI-Site1 file it came from is not recorded: only Eran can say.
- **Correction: `results/RI_TYPE2_BP/` does not use `RI_TYPE2`.** `RI_LI_TYPE2_BP_meta.json` names a separate pickle
  `RI_TYPE2_BP_with_state.pkl` (sha256 `c8148dff...`, 937 traces), which is **not in the bucket at all** (searched
  by name). `RI_TYPE2` in the bucket is a different file (sha256 `9e148fa0...`, 938 traces). So the RI results
  were trained on a dataset that exists only on Eran's VM.
- **`RI_LI_TYPE2_BP`:** union of the local-only `RI_TYPE2_BP` and `LI_TYPE2_BP` (hash matches the bucket copy).
  1,325 traces, 176 patients. Used by nothing found.
- **`eran_abmerge_rest75_exactonset`:** a feature table with its own `SHA256SUMS.txt`; no source recorded.
- **`BB_type2_additional_cadidates_2026_12_03`:** one 3.7 KB zip, no metadata; owner unknown.
- Pattern: these follow the `pin_*` scripts (filtered copy + `_meta.json` with source and hash), but were made on
  Eran's VM and uploaded by hand, not published. `lab-pins-2026-09-26` shows pins *can* be published with a manifest.

**Proposal input for P9:**
- `LI_TYPE2_BP`: can be published as is: the source is a published file and the filter is recorded.
- `RI_TYPE2` / `RI_TYPE2_BP`: ask Eran (a) which published RI-Site1 file was the source, (b) to upload
  `RI_TYPE2_BP_with_state.pkl`, the file the RI results actually used. Without (b) those results cannot be reproduced
  from the bucket.
- The 3 unused ones: owner decides (keep, publish or remove).

## Broken test on master (found 2026-12-08)

`tests/unit/test_protocol6_con_fact.py` imports `scripts.protocol6_con_fact`, which is not on master (nor on
`tram/sw-589-training-defaults`). The unit test run stops at collection unless it is skipped. Candidate for SW-648
(test without its script) or the owner; the test came in with `cf21806` (2026-11-01, Avichai, "notebook updates"); the script is on no branch at all (`git log --all`), so it was never committed.

## Saved V2 models lose their metadata (found 2026-12-09, SW-642 workstream 3)

Pipeline V2 holdout training saves each model with `save_trained_model` (`src/core/train.py:206`). It writes only
the `.joblib` model file. `run_classification_analysis_v2` builds a metadata dict for every saved model
(`train.py:1947-1965`: `group1`, `group2`, `group_mapping`, `columns_features`, `target_column`,
`val_file_write_times`, `test_file_write_times`, `threshold`, `threshold_metric`, `shuffle_labels`, `val_size`) and
passes it in, but `save_trained_model` only puts it into `model_data` and never writes it: the write is commented
out (`train.py:241-243`). So per-model training details (validation/test files, threshold settings) are lost.
The threshold itself survives inside the fitted model (`ThresholdClassifier.threshold_`).
- `src/utils/model_utils.py` (`save_model`, `_metadata.json`) is used only by the old V1 `run_classification_analysis`
  (`train.py:581`), not by V2.
- Not fixed in SW-642 (Tram, 2026-12-09). SW-642 only writes one `provenance.json` per `holdout_XX/model_weights/`
  folder (run, data, config, code, environment). Candidate owner: the saved-model / release package work (SW-630).
- Not yet in `docs/pipeline_review_findings.md`: adding a row from the SW-642 branch would conflict with the open
  SW-589 PR branches that edit that file. Add it after they merge.

## More findings from SW-642 (2026-12-09, not fixed)

Found while adding run and model provenance on `tram/sw-642-run-provenance`. None is caused by SW-642; each is
existing behaviour on master.

1. **Dataset checksum mismatch is not detected.** On the config route the config can give `dataset.checksums`
   (e.g. `61_TYPE1.pkl: <sha256>`), and the run may load a different local pickle. SW-642 records both values
   (`dataset.checksums` and `input_data[].sha256`) but only fills empty entries, so a mismatch passes without a
   warning. Question B below.
2. **`feature_run_path` is an absolute local path in the holdout manifest** (`holdout.py` manifest block,
   `str(feature_run.feature_run_path)`, resolved with `.resolve()`). After the run folder is copied to the bucket or
   another machine the path points nowhere; only `base_run_id` and `feature_run_id` still link the runs. Question D.
3. **Two unit tests fail on Windows on clean master:**
   `test_delete_pipeline_run.py::test_resolve_run_dir_accepts_a_home_relative_lucia_runs_path` and
   `test_visualization_stage.py::test_visualization_skips_unavailable_optional_report_inputs`. The second compares
   a path with `'/visualization/valid'` and fails on `\` separators; the first is probably the same kind of problem
   (not investigated). Checked in a clean `origin/master` worktree on 82104.
4. **Outdated `create_run` docstring** (`src/core/v2_pipeline_run.py:306`): it says to call `create_run` from
   `pipeline_v2_preprocessing.ipynb`, which no longer exists; master notebooks use `create_run_from_config`. Minor,
   but it points readers to the direct route.

### Open questions from SW-642

- **A. Phase out the direct route?** (Avichai; Tram raises it in the daily 2026-12-09.) Runs started with
  `create_run` and only a pickle path record no dataset, config or owner; 15 older branches still start runs this
  way. Proposed order: first let a config describe a derived local dataset, then make `create_run` internal.
  Details: `plans/plan_SW-642_run-record-provenance_v1.md`, "Follow-up".
- **B. Should a dataset checksum mismatch warn?** (Tram / Avichai.) Finding 1 above. It would follow the same
  warn-not-block rule as a missing checksum and is a few lines in `create_run`.
- **C. Who fixes the lost per-model metadata?** (Tram.) Section "Saved V2 models lose their metadata" above;
  suggested owner: the saved-model / release package work (SW-630).
- **D. Store `feature_run_path` relative to the run folder?** (Tram.) Finding 2 above. The base run and the
  feature run live in the same run folder, so a relative path (`feature_runs/<id>`) would survive copying.
