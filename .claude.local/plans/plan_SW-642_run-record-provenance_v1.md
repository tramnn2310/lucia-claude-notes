# Plan SW-642: save the missing information during training (v1, 2026-12-08)

Ticket: SW-642 (subtask; from SW-630 plan v3, ticket 5). Status: approved by Tram 2026-12-09. No code yet.

## Goal

A new run's **holdout manifest** (`<run>/holdout_runs/<holdout_run_id>/manifest.json`, written per training
experiment; links back to the run by `base_run_id` and `feature_run_id`), plus a `provenance.json` in each `holdout_XX/model_weights/`
folder when models are saved, answers *which data, which configuration, which code* on its own, without opening the parent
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
| Signal engineering / preprocessing version (T9) | nothing explicit; published dataset manifests have `contract_version` | Covered by dataset checksum + git commit + config (change 4) |

## Changes

1. **Input data record on both routes** (`v2_pipeline_run.py`, `create_run`, which both routes go through).
   For each `clinical_path`, record `path`, `size_bytes`, `sha256` (reuse `sha256_file`, `src/datasets/manifest.py:37`).
   If the config route gives a `dataset` block, keep it as is and fill empty `checksums` with the computed values.
   If the checksum can't be computed (file missing or unreadable): **warn** and record `sha256: null` with the
   reason (decided 2026-12-09: warn for now, see Decisions).
   Also capture `environment` (`capture_runtime_environment`) in `create_run`, so direct-route runs have it too
   (today only `create_run_from_config` does, L471).
2. **Uncommitted-code warning** (decided by Avichai: warn, not block). Uses the existing `capture_git_provenance`,
   in two places: when a run is created (`create_run`) and when holdout training starts (`holdout.py`, which captures
   git state again). If `git_dirty` is true: `warnings.warn` + log line naming the changed-file count; the run continues; the flag is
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
   (Five keys. No signal version field, see change 4.)
   Not in `provenance` (already in the holdout manifest): git state (`identity`), parent links (`base_run_id`,
   `feature_run_id`, `feature_run_path`).
   When models are saved, write one `provenance.json` into each `holdout_XX/model_weights/` folder (option A,
   Tram 2026-12-09): `holdout_run_id`, `holdout`, `base_run_id`, `feature_run_id`, `identity`, `provenance`.
   (Original idea, `_metadata.json` via `model_utils.py:100`, does not apply: that file is V1-only, and V2's
   `save_trained_model` writes no metadata at all; logged as a finding in `notes/SW-634_followups_v1.md`.)

   Resulting key order of the holdout manifest after Gilad's branch and SW-642:
   `schema_version`, `holdout_run_id`, `base_run_id`, `feature_run_id`, `feature_run_path`, `group_comparison`,
   `feature_unit`, `mode`, `n_holdouts`, `holdout_tags`, `selected_models`, `models_saved`, `n_jobs`,
   `training_groups` [Gilad], `estimation_groups` [Gilad], `n_estimation_rows` [Gilad], `selected_features`,
   `coverage_checks`, `identity` (+ `git_dirty_files` [SW-642]), `provenance` [SW-642], `status`, `created_at`,
   `completed_at`.
4. **T9 signal versions: covered, no separate field** (Avichai via Tram, 2026-12-09: signal engineering barely
   changes).
   - Signal engineering (outside lucia) produces the dataset; its output is identified by `dataset.dataset_id`,
     `contract_version` and the input file `sha256` (`input_data`). A change there gives a new dataset/checksum.
   - Signal preprocessing (inside lucia) is identified by the git commit (`identity`) plus the preprocessing
     settings in `effective_config`.
   - If a signal engineering version label is ever needed, it belongs in the published dataset manifest, not in
     each run record.

Out of scope (from the ticket): filling in old runs, blocking runs, building releases.

## Tests (`tests/unit/`)

- Direct-route run: manifest has `input_data` with the correct sha256 of a small temp file.
- Missing file: warning raised, `sha256` null with reason, run not blocked.
- Dirty repo (mock `capture_git_provenance`): warning raised, run continues, `git_dirty` true in the run manifest and the holdout manifest.
- Holdout manifest has a `provenance` dict with all five keys, and `identity.git_dirty_files` (small synthetic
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
2. ~~Where can the signal engineering version of a dataset be read? (T9)~~ **Not needed (2026-12-09):** signal
   engineering barely changes (Avichai); the dataset checksum identifies it. See change 4.
3. ~~Gilad: OK to extend the holdout manifest block?~~ **Heads-up only (Tram, 2026-12-09):** SW-642 adds one
   `provenance` key after `identity` (+ `git_dirty_files` inside it); his keys are after `n_jobs`. Ask him only if
   the test merge conflicts.
4. **Avichai:** should the direct route be phased out (see Follow-up)? Process decision, not part of SW-642.
   Tram raises it in the daily meeting 2026-12-09.

## Workstreams (stop after each commit for approval)

1. `run_provenance.py` + tests (input data record, warning, model provenance builder).
2. Call sites: `create_run` (input data, environment, dirty warning) and the holdout manifest (`provenance`,
   `git_dirty_files`), after a clean test merge with `gilad/relive_type5_beta`.
3. `provenance.json` per `model_weights` folder.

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
- 2026-12-09 (82104): workstream 1 tests pass (14). Workstream 2 committed `96854ed` (pushed): `create_run` records
  `input_data`, fills empty `dataset.checksums`, records `environment` on both routes, warns on dirty code,
  `identity.git_dirty_files`; holdout manifest gets `provenance` after `identity` + `git_dirty_files`, and also warns
  on dirty code at training start (Avichai's warn-not-block decision applies to both places; plan change 2 updated).
  Unit suite: 477 passed, 2 failed (both fail on clean master too, Windows paths:
  `test_delete_pipeline_run::test_resolve_run_dir_accepts_a_home_relative_lucia_runs_path`,
  `test_visualization_stage::test_visualization_skips_unavailable_optional_report_inputs`); parity and protocol6
  files excluded (known). Test merge with `gilad/relive_type5_beta`: SW-642 files merge cleanly; its 4 conflicts
  exist with master alone. Push of tags also published local tag `backup/win-training-defaults-old` (63e62b5); fine, the other backup
  tags (incl. `backup/training-defaults-prerebase`, same commit) were already on Bitbucket.
- 2026-12-09: workstream 2 approved. Workstream 3 committed `8fbaae1` (pushed): option A (Tram), one
  `provenance.json` per `holdout_XX/model_weights/` via `write_model_weights_provenance` (`run_provenance.py`), one
  call in `holdout.py` after the manifest write. Readers only load `*.joblib`; `results_store` uploads the file with
  the weights. Unit suite 479 passed, same 2 master failures. Test merge with `gilad/relive_type5_beta` clean for
  SW-642 files. V2 lost-metadata gap logged in `notes/SW-634_followups_v1.md` (not fixed here).
- 2026-12-09: workstream 3 approved. `etl_version` renamed `signal_engineering_version` (`bedc14d`; ETL = signal
  engineering, preprocessing is in lucia), then removed (`2557fbd`): signal engineering barely changes (Avichai),
  dataset checksum identifies it. `provenance` has 5 keys; change 4 and decision 2 updated. Unit suite 479 passed,
  same 2 master failures. All scope items done; ticket closes after PR review + merge. Ticket status unchanged
  (Tram changes it in the daily with Gilad).
- 2026-12-09: PR #62 opened by Tram (`tram/sw-642-run-provenance` -> master). Description:
  `notes/SW-642_pr_description.md`.
