# SW-653 Check the data file against the config; store the feature run link without a local path (v1, 2026-12-10)

Status: approved by Tram 2026-12-10. Branch `tram/sw-653-run-record-checks` from `origin/master` 61ed2a3,
worked in a separate worktree (main checkout stays on SW-654).

## Log
- 2026-12-10: implemented as below, committed `3e4070c`, pushed. 19 new tests pass; full unit suite 497 passed,
  2 failed (the SW-654 tests, same on master); 3 test files that cannot import on master were ignored. Merges
  cleanly with master, `gilad/relive_type5_beta`, SW-652 and SW-654 branches. Worktree removed. PR not opened,
  Jira unchanged. Open: Avichai to confirm warn vs block.

## 1. Checksum mismatch warning
`run_provenance.py`: `check_dataset_checksums(dataset, input_data)`, called in `create_run` before
`fill_dataset_checksums`. Warns (`ProvenanceWarning`), never blocks. Avichai to confirm warn vs block.
- A loaded file whose name is listed in the config but whose SHA-256 differs: warn.
- A loaded file whose name and SHA-256 are both unlisted, while a listed file was not loaded (a different file
  under another name): warn, naming both.
- No config checksums, empty entries, unreadable file, direct route: no warning.
- Same content under another name: no warning.

## 2. Feature run link
- `stages/holdout.py`: write `feature_run_path` relative to the run folder (`feature_runs/<id>`, or `.`);
  a feature run outside the run folder stays absolute.
- `holdout_estimation.py`: resolve it. Relative: against the run folder (parent of `holdout_runs`, which may
  have a `<run_group>` level below it). Absolute (old records): used if it exists, else try
  `<run folder>/feature_runs/<feature_run_id>`.

## Out of scope
`feature_run_path` in model-run and feature-run manifests (loaders don't read it). Old records are not rewritten.

## Done when
Mismatch warns naming both files; a copied run folder finds its feature run; unit tests for both; test merge
with `gilad/relive_type5_beta`; branch pushed; Tram opens the PR.
