# SW-652 Saved Pipeline V2 models lose their per-model training details (v1, 2026-12-10)

Status: approved by Tram 2026-12-10 ("fix SW-652 only"). Branch `tram/sw-652-model-details` from
`origin/master` 61ed2a3, worked in a separate worktree (main checkout stays on SW-654).

## Log
- 2026-12-10: implemented, committed `06d8565`, pushed. Unit tests 480 passed, 2 failed (the SW-654 tests,
  same on master); 3 test files that cannot import on master were ignored. Merges cleanly with
  `gilad/relive_type5_beta` and `tram/sw-654-windows-tests`. Findings entry (proposed ID L20) waits for Tram's
  OK. PR not opened. Jira unchanged.
- 2026-12-10: Tram approved the L20 entry; committed `1e1818c`, pushed. Worktree removed. Left for Tram: open
  the PR. (`tram/sw-589-training-defaults` conflicts in the findings file, with or without this branch.)

## Change
- `save_trained_model` (`src/core/train.py`): replace the commented-out pickle write with a JSON file next to
  the model: `<model file stem>_metadata.json`, flat like the old pipeline format (`src/utils/model_utils.py`):
  `model_name`, `timestamp`, `model_file` (name only, no local path), `balanced_set`, `permutation`,
  `feature_names`, `n_features`, then the rest of the caller's metadata.
- Values converted to JSON types (numpy keys and values).
- Applies to both callers of `save_trained_model`.
- Unit test: file written, holds feature list and groups, works with numpy values; one test through
  `run_classification_analysis_v2` if cheap.
- `docs/pipeline_review_findings.md`: draft the entry, Tram reviews the wording before it is committed.

## Out of scope
Old runs. Model files themselves (unchanged).

## Done when
New holdout run writes one details file per model; tests pass; branch pushed; Tram opens the PR.
