# Plan SW-642: save the missing information during training (v1, 2026-12-08)

Ticket: SW-642 (subtask; from SW-630 plan v3, ticket 5). Status: approved by Tram 2026-12-09. No code yet.

## Goal

A new run's **holdout manifest** (`<run>/holdout_runs/<holdout_run_id>/manifest.json`, written per training
experiment; links back to the run by `base_run_id` and `feature_run_id`), plus each saved model's `_metadata.json` when
`SAVE_MODELS=True`, answers *which data, which configuration, which code* on its own, without opening the parent
run folders. Starting a run with uncommitted code warns and is recorded. This also serves SW-634 P1 (meeting
2026-12-08): runs must record their dataset so the published ones can be found with `runs list`.

## Two ways to start a run

- **Config route** (`create_run_from_config`, `v2_pipeline_run.py:457`): starts from a pipeline config (YAML) that
  names the dataset, owner and settings, adds those sections to the run manifest, then calls `create_run`. Used on
  master by `notebooks/pipeline/01_preprocessing.ipynb`, `notebooks/pipeline/full/01_preprocessing.ipynb` and
  `pipeline_runner.py:233` (CLI).
- **Direct route** (`create_run` without a config, `v2_pipeline_run.py:287`): only a pickle path. Records the path and
  git state, nothing else. On master only `scripts/run_pipeline_parity.py` uses it (on purpose, old-vs-new
  comparison). Still used on 15 older branches (10 `eran/*`, `save_trying`, `lenny/pipeline-v2-focused`,
  `lenny/new_pipe`, `gilad/pipeline_v2_merge`; checked 2026-12-09), mainly for ad-hoc local datasets that have no
  `dataset_id` to put in a config (e.g. `RI_TYPE2_BP_with_state.pkl`, SW-634 P9).
- The config route can also take a local pickle: then the `dataset` block says what the config claims, and nothing
  checks the file. Hence change 1 checksums the file on both routes.

## What master already records (checked 2026-12-08, `origin/master` `3bb79ed`)

| Item | Where | Gap |
|---|---|---|
| Git commit, branch, dirty flag | every run: `create_run` (`v2_pipeline_run.py:329`); holdout manifest `identity` (`holdout.py:1429`) | **No warning** when dirty (nothing warns) |
| Dataset ID, contract version, source URIs, checksums | run manifest `dataset` block, **config route only** (`manifest_metadata`, `config/model.py:87`) | Direct-route runs (older branches, see above) record only the file path. `checksums` is optional and often empty |
| Effective config + sha256 | run manifest, config route only | Not in the holdout manifest |
| Environment (Python, package versions) | run manifest, config route only (`v2_pipeline_run.py:471`) | Not in the holdout manifest; not on the direct route |
| Owner | run manifest `identity.owner`, config route only | Not in the holdout manifest |
| Parent links | holdout manifest: `base_run_id`, `feature_run_id`, `feature_run_path` | OK (keep) |
| Signal preprocessing version (T9) | nothing; published dataset manifests have `contract_version` only (no ETL version) | Needs the data side |

## Changes

1. **Input data record on both routes** (`v2_pipeline_run.py`, `create_run`, which both routes go through).
   For each `clinical_path`, record `path`, `size_bytes`, `sha256` (reuse `sha256_file`, `src/datasets/manifest.py:37`).
   If the config route gives a `dataset` block, keep it as is and fill empty `checksums` with the computed values.
   If the checksum can't be computed (file missing or unreadable): **warn** and record `sha256: null` with the
   reason (decided 2026-12-09: warn for now, see Decisions).
   Also capture `environment` (`capture_runtime_environment`) in `create_run`, so direct-route runs have it too
   (today only `create_run_from_config` does, L471).
2. **Uncommitted-code warning** (same place, uses the existing `capture_git_provenance`).
   If `git_dirty` is true: `warnings.warn` + log line naming the changed-file count; the run continues; the flag is
   already recorded. Also record `git_dirty_files` (count only, not contents) in the run manifest and in the
   holdout manifest's `identity` block, next to `git_dirty`.
3. **Self-contained holdout manifest** (`holdout.py`, holdout manifest block ~1412-1440).
   Add **one key, `"provenance": build_model_provenance(run),`**, between `identity` and `status`. The helper lives
   in a **new module** `src/core/run_provenance.py`, so the edit in `holdout.py` is one line (keeps conflicts small).
   `provenance` dict (approved 2026-12-09):
   - `input_data`: list, one dict per input pickle: `path`, `size_bytes`, `sha256` (or null), `sha256_error`
     (reason or null). Both routes.
   - `dataset`: copy of the run's `dataset` block (`dataset_id`, `contract_version`, `include_sites`,
     `selection_id`, `source_uris`, `checksums`); null on the direct route.
   - `effective_config`: `path` (`resolved_config.yaml`), `sha256`; null on the direct route.
   - `environment`: `python_version`, `python_implementation`, `platform`, `package_versions`. Both routes.
   - `owner`: str; null on the direct route.
   - `etl_version`: null (T9 placeholder, change 4).
   Not in `provenance` (already in the holdout manifest): git state (`identity`), parent links (`base_run_id`,
   `feature_run_id`, `feature_run_path`).
   When `SAVE_MODELS=True`, write the same `provenance` dict into each saved model's `_metadata.json`
   (`model_utils.py:100`).

   Resulting key order of the holdout manifest after Gilad's branch and SW-642:
   `schema_version`, `holdout_run_id`, `base_run_id`, `feature_run_id`, `feature_run_path`, `group_comparison`,
   `feature_unit`, `mode`, `n_holdouts`, `holdout_tags`, `selected_models`, `models_saved`, `n_jobs`,
   `training_groups` [Gilad], `estimation_groups` [Gilad], `n_estimation_rows` [Gilad], `selected_features`,
   `coverage_checks`, `identity` (+ `git_dirty_files` [SW-642]), `provenance` [SW-642], `status`, `created_at`,
   `completed_at`.
4. **T9 signal preprocessing version:** record what lucia knows now: dataset `contract_version` and the lucia
   preprocessing settings hash (already inside `effective_config`). Add an `etl_version` field set to `null` with a
   note, until the data side says where it can be read (question below).

Out of scope (from the ticket): filling in old runs, blocking runs, building releases.

## Tests (`tests/unit/`)

- Direct-route run: manifest has `input_data` with the correct sha256 of a small temp file.
- Missing file: warning raised, `sha256` null with reason, run not blocked.
- Dirty repo (mock `capture_git_provenance`): warning raised, run continues, `git_dirty` true in the run manifest and the holdout manifest.
- Holdout manifest has a `provenance` dict with all six keys, and `identity.git_dirty_files` (small synthetic
  holdout run, as existing holdout tests do). Direct route: `dataset`, `effective_config`, `owner` null;
  `input_data` and `environment` filled.
- Existing tests unchanged and passing.

## Timing and conflicts

Open branches change the same files (checked 2026-12-08):
- **`gilad/relive_type5_beta` (active)** edits `holdout.py` at L1341 and **L1423, inside the holdout manifest block**
  (adds `training_groups`, `estimation_groups`, `n_estimation_rows` after `n_jobs`; checked 2026-12-09, branch tip
  `465baf0`), and `v2_pipeline_run.py` L241. SW-642's lines are after `identity`, with `selected_features` and
  `coverage_checks` in between, so no conflict is expected; confirm with a test merge (`git merge-tree`).
- `tram/sw-589-preprocess-features`, `tram/sw-589-training-defaults`: `holdout.py` L463 (no overlap).
- 5 Eran/Avichai branches edit `holdout.py`; 8 older branches edit `v2_pipeline_run.py` (mostly stale).

Order: write the new module and tests first (no conflict). Then the call-site edits, after a clean test merge
with `gilad/relive_type5_beta`; if the test merge conflicts, agree the edit with Gilad first.

## Decisions needed

1. ~~Missing dataset checksum: warn or block?~~ **Decided (Tram, 2026-12-09): warn for now.**
2. **Data side (Tony / signal engineering):** where can the ETL / signal-processing version of a dataset be read? (T9)
3. ~~Gilad: OK to extend the holdout manifest block?~~ **Heads-up only (Tram, 2026-12-09):** SW-642 adds one
   `provenance` key after `identity` (+ `git_dirty_files` inside it); his keys are after `n_jobs`. Ask him only if
   the test merge conflicts.
4. **Avichai:** should the direct route be phased out (see Follow-up)? Process decision, not part of SW-642.
   Tram raises it in the daily meeting 2026-12-09.

## Workstreams (stop after each commit for approval)

1. `run_provenance.py` + tests (input data record, warning, model provenance builder).
2. Call sites: `create_run` (input data, environment, dirty warning) and the holdout manifest (`provenance`,
   `git_dirty_files`), after a clean test merge with `gilad/relive_type5_beta`.
3. Saved model metadata (`model_utils.py`) + T9 placeholder.

## Follow-up (not in SW-642; new ticket if Avichai agrees)

Goal: the config route becomes the only public way to start a run, without leaving researchers stuck.
1. **Config route for ad-hoc local datasets:** a config can describe a derived dataset, e.g. `dataset_id` +
   `derived_from` (the published dataset) + the filters applied (the pin `_meta.json` files already record these).
   Then nobody needs the direct route for filtered data.
2. **Close the direct route** only after 1: make `create_run` internal (`_create_run`) or warn when called without
   a config; update `scripts/run_pipeline_parity.py`. Old branches move to the config route when they merge, or are
   archived (SW-646).
Closing the route before 1 exists would block work on filtered datasets or push people back to old branches.
SW-642 change 1 (checksum on both routes) is the safety net until then.

## Log

- 2026-12-08: v1 written.
- 2026-12-09: wording only: "model record" / "holdout (model) record" renamed to "holdout manifest" throughout.
- 2026-12-09: added "Two ways to start a run" (config route / direct route; "local-pickle route" renamed to direct
  route), corrected who uses the direct route (on master only the parity script; 15 older branches), added the
  Follow-up section and decision 4 for Avichai (Tram agreed).
- 2026-12-09: decisions: missing checksum warns (Tram); Gilad question downgraded to heads-up. Change 3 now one
  `provenance` key after `identity` with the field list; `environment` captured on both routes; `git_dirty_files`
  also in the holdout `identity`. **Plan approved by Tram.**
- 2026-12-09: workstream 1 committed on `tram/sw-642-run-provenance` (`79ae9c9`, pushed): `src/core/run_provenance.py`
  + `tests/unit/test_run_provenance.py` (14 tests). Tests NOT run yet (no lucia venv on TramNN2); Tram runs them on 82104.
