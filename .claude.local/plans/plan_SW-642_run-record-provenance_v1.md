# Plan SW-642: save the missing information during training (v1, 2026-12-08)

Ticket: SW-642 (subtask; from SW-630 plan v3, ticket 5). Status: plan for Tram's approval. No code yet.

## Goal

A new run's **model record** (the holdout run's `holdout_manifest`, plus saved model metadata when
`SAVE_MODELS=True`) answers *which data, which configuration, which code* on its own, without opening the parent
run folders. Starting a run with uncommitted code warns and is recorded. This also serves SW-634 P1 (meeting
2026-12-08): runs must record their dataset so the published ones can be found with `runs list`.

## What master already records (checked 2026-12-08, `origin/master` `3bb79ed`)

| Item | Where | Gap |
|---|---|---|
| Git commit, branch, dirty flag | every run: `create_run` (`v2_pipeline_run.py:329`); holdout manifest `identity` (`holdout.py:1429`) | **No warning** when dirty (nothing warns) |
| Dataset ID, contract version, source URIs, checksums | run manifest `dataset` block, **config route only** (`manifest_metadata`, `config/model.py:87`) | Local-pickle runs (notebooks, Eran's VM runs) record only the file path. `checksums` is optional and often empty |
| Effective config + sha256 | run manifest, config route only | Not in the holdout (model) record |
| Environment (Python, package versions) | run manifest, config route only (`v2_pipeline_run.py:471`) | Not in the holdout (model) record; not on the local-pickle route |
| Owner | run manifest `identity.owner`, config route only | Not in the holdout record |
| Parent links | holdout manifest: `base_run_id`, `feature_run_id`, `feature_run_path` | OK (keep) |
| Signal preprocessing version (T9) | nothing; published dataset manifests have `contract_version` only (no ETL version) | Needs the data side |

## Changes

1. **Input data record on every route** (`v2_pipeline_run.py`, `create_run`).
   For each `clinical_path`, record `path`, `size_bytes`, `sha256` (reuse `sha256_file`, `src/datasets/manifest.py:37`).
   If the config route gives a `dataset` block, keep it as is and fill empty `checksums` with the computed values.
   If the checksum can't be computed (file missing or unreadable): **warn** and record `sha256: null` with the
   reason (default per SW-630 open point 5; Avichai may choose block instead, see Decisions).
2. **Uncommitted-code warning** (same place, uses the existing `capture_git_provenance`).
   If `git_dirty` is true: `warnings.warn` + log line naming the changed-file count; the run continues; the flag is
   already recorded. Also record `git_dirty_files` (count only, not contents).
3. **Self-contained model record** (`holdout.py`, holdout manifest block ~1412-1440).
   Copy into the holdout manifest: `input_data` (from 1), the run's `dataset` block if any, `effective_config`
   (path + sha256), `environment`, `owner`. Use one helper `build_model_provenance(run)` in a **new module**
   `src/core/run_provenance.py`, so the edit in `holdout.py` is one call (keeps conflicts small).
   When `SAVE_MODELS=True`, write the same block into each saved model's `_metadata.json` (`model_utils.py:100`).
4. **T9 signal preprocessing version:** record what lucia knows now: dataset `contract_version` and the lucia
   preprocessing settings hash (already inside `effective_config`). Add an `etl_version` field set to `null` with a
   note, until the data side says where it can be read (question below).

Out of scope (from the ticket): filling in old runs, blocking runs, building releases.

## Tests (`tests/unit/`)

- Local-pickle run: manifest has `input_data` with the correct sha256 of a small temp file.
- Missing file: warning raised, `sha256` null with reason, run not blocked.
- Dirty repo (mock `capture_git_provenance`): warning raised, run continues, `git_dirty` true in run and holdout records.
- Holdout manifest contains `input_data`, `effective_config`, `environment`, `owner`, `identity` (small synthetic
  holdout run, as existing holdout tests do).
- Existing tests unchanged and passing.

## Timing and conflicts

Open branches change the same files (checked 2026-12-08):
- **`gilad/relive_type5_beta` (active)** edits `holdout.py` at L1341 and **L1423, inside the holdout manifest block**,
  and `v2_pipeline_run.py` L241.
- `tram/sw-589-preprocess-features`, `tram/sw-589-training-defaults`: `holdout.py` L463 (no overlap).
- 5 Eran/Avichai branches edit `holdout.py`; 8 older branches edit `v2_pipeline_run.py` (mostly stale).

Proposal: write the new module and tests first (no conflict). Make the two call-site edits after
`gilad/relive_type5_beta` merges (Gilad gives merge dates on 2026-12-09), or agree the edit with Gilad.

## Decisions needed

1. **Avichai:** missing dataset checksum: warn (proposed) or block?
2. **Data side (Tony / signal engineering):** where can the ETL / signal-processing version of a dataset be read? (T9)
3. **Gilad:** OK to extend the holdout manifest block he is also changing on `gilad/relive_type5_beta`?

## Workstreams (stop after each commit for approval)

1. `run_provenance.py` + tests (input data record, warning, model provenance builder).
2. Call sites: `create_run` and the holdout manifest (after the Gilad merge or agreement).
3. Saved model metadata (`model_utils.py`) + T9 placeholder.

## Log

- 2026-12-08: v1 written.
