Title: SW-642: Save the missing information during training (run and model provenance)
Source -> destination: tram/sw-642-run-provenance -> master

---

## What this changes

Every new run and every holdout training run now records which data, which configuration and which code it used. The holdout record can be read on its own, without opening the parent run folders.

**Run manifest** (`create_run`, used by both the config route and `create_run` without a config):
- `input_data`: path, size and SHA-256 of each input pickle. If a file can't be read, a warning is shown, the reason is recorded, and the run continues.
- `dataset.checksums`: empty entries are filled from the computed hashes (config route).
- `environment` (Python and package versions) is now recorded without a config too.
- `identity.git_dirty_files`: number of changed files. A warning is shown when the run starts from uncommitted code; the run continues.

**Holdout manifest** (`holdout_runs/<id>/manifest.json`):
- New `provenance` key after `identity`, with `input_data`, `dataset`, `effective_config`, `environment`, `owner`. Without a config, `dataset`, `effective_config` and `owner` are `null`.
- `identity.git_dirty_files`, and the same uncommitted-code warning when training starts.

**Saved models:** when `holdout.save_models` is on, each `holdout_XX/model_weights/` folder gets a `provenance.json` (holdout run IDs, git identity, `provenance`). Model loading is unchanged: readers only load `*.joblib` files.

The signal engineering output is identified by the dataset (`dataset_id` and the file SHA-256). Signal preprocessing is identified by the git commit plus `effective_config`. No separate version field.

## Files

- `src/core/run_provenance.py` (new): `record_input_data`, `fill_dataset_checksums`, `warn_if_dirty`, `build_model_provenance`, `write_model_weights_provenance`
- `src/core/v2_pipeline_run.py`: calls in `create_run`; `git_dirty_files` in `capture_git_provenance`
- `src/core/stages/holdout.py`: `provenance` key, `git_dirty_files`, warning, `provenance.json` per weights folder

## Tests

- New: `tests/unit/test_run_provenance.py` (16 tests). Added to: `test_v2_pipeline_run.py` (config route, no config, missing file, uncommitted code) and `test_holdout_stage.py` (holdout manifest and `provenance.json`, end to end).
- Unit suite on Windows: 479 passed. Two tests fail on master too (Windows paths, not related): `test_delete_pipeline_run::test_resolve_run_dir_accepts_a_home_relative_lucia_runs_path`, `test_visualization_stage::test_visualization_skips_unavailable_optional_report_inputs`. `test_pipeline_parity.py` and `test_protocol6_con_fact.py` not run (known issues).

## Notes for reviewers

- Old runs are not changed. Reading an old run still works; its missing keys are `null`.
- Merges cleanly with master and with `gilad/relive_type5_beta`; the holdout manifest keys from both branches go in different places.
- Hashing large pickles adds a few seconds per GB when a run is created.
- Not in this PR: blocking runs, filling in old runs, saving per-model training metadata (separate finding).
