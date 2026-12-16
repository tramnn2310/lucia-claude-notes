# SW-666 Warn when a run uses unpublished data (v1, 2026-12-15)

Status: PR #73 open and linked on SW-666. Master (PR #71, PR #72) merged into the branch (ec9efc6). All planned work done, waiting for PR review.
Branch: `tram/sw-666-unpublished-data-warning` from `origin/master` (checked at d96c2d9), in a worktree.
Goal: a run started on data that isn't published shows a warning, continues, and records it. Blocking comes later
(no ticket yet).

## Today (checked on master d96c2d9)
- Without `--clinical-path`, `cache_dataset` downloads the published files and verifies each checksum. Nothing to add.
- With `--clinical-path` (CLI) or `CLINICAL_PATHS` (notebook `01_preprocessing`), any local file is accepted. Both go
  through `create_run_from_config`.
- `create_run` already computes each input file's sha256 (`input_data`, SW-642).
- 14 of the 16 dataset manifests use the publisher's format and 1 (`lab-pins-2026-09-26`) its own; all 15 list a
  sha256 per file. `eran_61_type1` lists no files, so it can't be checked.

## Findings from the edge-case review (2026-12-15)
- **Warnings are hidden today.** `feature_extraction.py` L49 and `Single_signal_cluster.py` L19 call
  `warnings.filterwarnings("ignore")` when imported. `lucia_pipeline.py` imports both, so it shows no Python warning at
  all. Tested: `record_input_data` on a missing file warns on its own, but not after importing the command. The SW-642
  and SW-653 warnings are hidden the same way.
- `--clinical-path` together with `--run-dir` is ignored without a message: the run keeps its own files.
- A rerun of preprocessing reads the original path again, even if the file changed since the run was created.
- `run_preprocessing(run, clinical_paths, config)` accepts other files than the ones recorded for the run.

## Change
1. **Make the warnings visible** (`src/core/run_provenance.py`): one helper that shows a `ProvenanceWarning` even when
   other modules turned warnings off. Used for the existing warnings too. The two blanket "ignore" lines stay: removing
   them would also show unrelated library warnings.
2. **Check where the data is read**: in `run_preprocessing`, just before the files are loaded, not in
   `create_run_from_config`. This covers the command, the notebook, reruns and different files with one check. The files
   are hashed again there, because they may have changed.
3. **Repeat the recorded result** when training or holdout starts on an existing run (`--run-dir`), from the run's
   manifest, without contacting the bucket.
4. **Record it** in the run manifest as `data_publication`: `status` (`published`, `unpublished`, `unknown`),
   `dataset_id`, `dataset_uri`, `files` (name, sha256, status), `reason`, `checked_at`.

## Cases
When preprocessing reads the data:

| # | Case | Status | Warn |
|---|---|---|---|
| 1 | Every file is in the config's dataset (same content) | published | no |
| 2 | Renamed copy of a published file | published | no |
| 3 | No file matches | unpublished | yes |
| 4 | Some files match, some don't | unpublished | yes, names the ones that don't |
| 5 | Same name as a published file, different content (filtered or saved again) | unpublished | yes |
| 6 | File belongs to another published dataset | unpublished | yes: publish it, or correct `dataset_id` |
| 7 | The dataset has no `manifest.json` | unpublished | yes |
| 8 | Config points to another bucket or folder than the study's shared one | unpublished | yes, names the location |
| 9 | Bucket can't be reached, no login, no permission | unknown | yes, with the reason |
| 10 | Manifest broken, or without checksums (`eran_61_type1`) | unknown | yes |
| 11 | Input file can't be read for its checksum | unknown | yes |
| 12 | Rerun, and the file changed since the run was created | as checked now | yes, says it changed |
| 13 | Preprocessing gets other files than the run recorded | as checked now | yes, says they differ |

One file unpublished and another unknown: the run is `unpublished`.

Later, on an existing run:

| # | Case | Warn |
|---|---|---|
| 14 | Training or holdout on a run recorded as unpublished or unknown | yes, repeats it |
| 15 | Training or holdout on an older run with no record | yes: "not recorded whether the data is published" |
| 16 | `--clinical-path` given with `--run-dir` | yes: ignored, the run keeps its own files |

The warning never stops the run. (In case 11 the load itself will usually fail right after.) One message per check, not
per file.

## Not covered
- Notebooks and scripts that read a pickle themselves and don't use the pipeline's preprocessing.
- `--dry-run`: no data is read.
- `include_sites` is not applied to local files, so a run can use more sites than its config says. The data can still be
  published, so this is a separate problem (no ticket yet).

## Tests
- One unit test per case above, with a fake storage client.
- Case 1 has no warning; every other case continues to the end.
- The warning is visible after importing `scripts/lucia_pipeline.py` (run in a separate process).
- Existing tests that call `run_preprocessing` must not contact the real bucket: shared fixture in `tests/conftest.py`.
- Full unit suite before and after.

## Conflict risk
`gilad/relive_type5_beta` and `gilad/eran-tsf-thirds-on-master` both edit `run_preprocessing` near where the files are
loaded (master L447-461), and both edit `holdout.py`. Keep the change there to one call; the logic stays in
`run_provenance.py`. Trial merge with both before each push.

## Steps
1. W1: check, tests, commit, push, stop for review.
2. W2: docs, commit, push, stop for review. `PIPELINE_V2_ARCHITECTURE.md` "Personal folders" says the pipeline doesn't
   check this; that text arrives with PR #71 (SW-649), so W2 starts after #71 merges.
3. Trial merge, Tram opens the PR, link it on SW-666.

## Decision for Tram
1. Compare with the config's dataset only, or with every published dataset of the study? Proposed: the config's dataset
   only. It is one small download, and it also catches a config that names the wrong dataset.

## Log
- 2026-12-15: plan written.
- 2026-12-15: edge-case review: cases table, hidden warnings, check moved to `run_preprocessing`.
- 2026-12-15: Tram approved the plan (compare with the config's dataset only). W1 done in 2480049, worktree
  `C:\10. NANOSE\lucia-sw-666`. 30 new tests. Full suite before the last small fixes: 765 passed, 2 failed. One test now
  ignores provenance warnings; the other failed only because the changes were uncommitted. Then the 10 related test
  files passed (165). Two test files already fail to import without this change: `test_pipeline_parity.py` (`nbclient`
  not installed here) and `test_protocol6_con_fact.py` (`scripts/protocol6_con_fact.py` is not on master).
  Checked with the 20 real dataset folders: 15 can be compared, 4 have no manifest, 1 unknown (`eran_61_type1`).
  Trial merges with both Gilad branches and SW-649 are clean.
  The record also has `input_changes`. Training and holdout warn once per process.
- 2026-12-15: Tram approved W1. Checked with the real command and bucket after the Python login: unpublished file and dataset without manifest both warn, run continues.
- 2026-12-15: Tram asked to do W2 without waiting. Done in 02f9a47: configuration doc ("Unpublished data") and user guide. LEFT: after PR #71 merges, change "the pipeline doesn't check this" in `PIPELINE_V2_ARCHITECTURE.md` "Personal folders". If SW-666 merges first, do it in PR #71 instead.
- 2026-12-16: PR #73 conflicted with PR #72 (two import lines in `preprocessing.py`); kept both. Fixed the "Personal folders" sentence from PR #71 in the same merge (ec9efc6). Tests pass. On the TramNN2 machine, long Windows paths break the tests: use venv `~/venvs/lucia`, a short `--basetemp`, and for `tests/system` a `\\?\C:\...` basetemp.
