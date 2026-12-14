# SW-635 Safety check for the codebase cleanup (v2, 2026-12-14)

Status: **draft, waiting for Tram's review.** No code written. Jira: In Progress.
Replaces v1, whose scenarios came from the existing system tests and missed GRID_CLEAN and the must-keep list.

## Goal

Let the codebase be cleaned up without changing what the pipeline produces or breaking what people use.
The check is only useful if a pass can be trusted.

Ticket (SW-635): choose reference runs and compare their results before and after a change. Out of scope:
full test coverage. Done when the comparison is repeatable, passes on the current code, and uncovered parts
are listed.

## Requirements

| # | Requirement | Source |
|---|---|---|
| R1 | Catches any change in splits, selected features, predictions or metrics | Goal |
| R2 | The same code twice gives no difference, and it passes today | Definition of Done |
| R3 | Covers what owners said must keep working | Workbook "Files must still work"; SW-648 Definition of Done |
| R4 | Covers the code the planned changes touch | P4, P5, P6, SW-656, SW-659, SW-660 |
| R5 | Still works when files are moved on purpose | SW-656 |
| R6 | States what isn't covered; commits no patient data | Definition of Done; data safety |

## Current state (origin/master 4ecc1a4)

- `tests/system/`: behaviour checks on synthetic data. No comparison between two versions of the code.
  Baseline (Windows, `.venv`, 2026-12-14): 18 passed in 13 min 42 s.
- `scripts/run_pipeline_parity.py`: needs four notebooks that are no longer on master, so it can't run.
  Left as it is (its workbook row is still blank).
- Randomness is seeded in training and holdout, so an exact comparison is realistic (to confirm in W1).

### Two preprocessing paths

| | Default | GRID_CLEAN (`preprocessing.grid_clean.enabled`) |
|---|---|---|
| Edges | database landmarks | detected again |
| Alignment | warps to fixed positions, length 482 | crops or pads the plateau only |
| Length filter | 450 to 700 samples | cohort median -60 / +120 |
| Normalization | L2 | z-score |
| Sensor types | all | `type_1`, `2`, `7`, `8`; others and non-sensor rows take the default path |

Synthetic runs today only use the default path.

Probe on origin/master 4ecc1a4 (2026-12-14, GRID_CLEAN functions called directly, not the full run):
the synthetic `type_2` traces go through GRID_CLEAN as they are (24 of 24), but the detector finds nothing
(amplitude about 1.0; it needs steps of 130) and every landmark falls back to the database value
(`new_*_source = db`). With signals scaled by 10000 every landmark is detected (`db_close`). There is no
State row, so the device-stage rule is off. So T3 needs: ADC-scale signals, a State row per breath with
`usage_number`, and database landmarks placed a few samples off the true edges so detection visibly moves
them.

## Approach

Run the same tests with the base ref (temporary git worktree) and with the working tree, on the same
machine, and compare the outputs. No expected results are stored in the repo (floating-point results differ
between machines).

```
python scripts/cleanup_check.py --base origin/master           # before/after
python scripts/cleanup_check.py --base HEAD --repeat           # same code twice: no difference
```

Synthetic data and reference configs come from the current tree for both sides, so only the code differs.
Runs are driven through the command line.

## Tests

| Test | What it does | Meets |
|---|---|---|
| T1 | LUCIA full `run`: preprocessing to training, holdout on, plus estimation | R1, R3 |
| T2 | The same run built with `run --to-stage preprocessing`, then `stage` per stage and `holdout --run-dir`; also compared with T1 | R3, R4 (SW-659, SW-660) |
| T3 | Run with GRID_CLEAN on and mixed sensor types (`type_1` and `type_5`) | R1, R4 (P5) |
| T4 | ReLIVE four-group holdout | R1 |
| T5 | The other must-keep commands (below) | R3 |

T3 must also check that the detector ran: each landmark records its source, and a silent fall-back to the
database value would hide a change in detection.

### T5: must-keep commands without a full run

| Item (owner's answer) | Check | Existing tests |
|---|---|---|
| `publish-results`, `publish-model(s)`, `runs list`, `runs pull` (rarely) | against a fake bucket | `test_results_store.py` |
| `delete_pipeline_run.py` (rarely) | run its tests | `test_delete_pipeline_run.py` |
| `estimate_holdout_run.py` (rarely) | run its tests | `test_holdout_stage.py`, `test_run_record_checks.py` |
| `lucia_pipeline_parallel.py` (yes) | starts; small dry run | none |
| `publish_clinical_dataset.py` (yes) | starts; publish to a fake bucket | none |

## What is compared

Outputs are matched by **what they are** (for example "holdout 3 predictions"), through one table that maps
each output to its path. SW-656 then updates the mapping and value changes stay visible (R5).

| Output | Rule |
|---|---|
| `.pkl` tables | DataFrame equality |
| `.csv` | same columns, rows and values (tolerance 1e-12) |
| `.json`, including the feature selector and `grid_clean_layout.json` | equal after dropping volatile keys (times, paths, commit, environment) |
| Removal audit | same traces removed, for the same reasons |
| Models | not byte-compared; their predictions are |
| Set of outputs | an output that is missing or new is a difference |

Any difference gives a non-zero exit and a report by test and output.

## Workstreams (stop after each for review)

1. **Feasibility.** Run T1 twice and record what differs (this fixes the volatile keys and confirms R2).
   Extend `build_clinical_frame` with optional ADC scale, State rows and offset database landmarks (defaults
   unchanged, so existing tests are unaffected), and check the detector's sources in a full GRID_CLEAN run.
2. **Comparison.** `scripts/cleanup_check.py`, the output mapping, unit tests for the comparison rules, T1.
3. **Remaining tests.** T2 to T5. Record the run time (each test runs twice).
4. **Proof it works.** `--repeat` gives no difference; a planted change in each path (default, GRID_CLEAN,
   training threshold) is reported. Measure with `coverage` which source files the tests execute.
5. **Docs.** `docs/`: when to run it, how to read the report, what isn't covered.

Branch `tram/sw-635-cleanup-safety-check` from `origin/master`; Tram opens the PR, then link it on SW-635.

`coverage` is not installed. It would be installed locally for W4 only, not added to the requirements files.

## Not covered

- Real data: real signal shapes, missing values, real study-group mixes.
- Real GCS: access, uploads, audit export (only a fake bucket).
- Plots: visualization, shape heatmaps, model-report images.
- `model_dashboard/` (must keep, but P11 says it doesn't yet read V2 outputs properly).
- `notebooks/gilad/site_leading_features.ipynb` (rarely used; SW-658 decides its fate).
- Requirements file removal (P6): both sides use the same environment, so it needs a fresh install.
- GPU training, `--resume`, `--force`, clustering off (no config in the repo turns it off).

W4's coverage result corrects this list.

## Open questions for Tram

1. **Real-data run?** Proposal: synthetic only in this ticket, with `--clinical-path` so anyone can run the
   same comparison on a published dataset by hand.
2. **Script in the repo** (proposal) or private in `.claude.local/`?
3. **Dashboard:** leave uncovered (proposal), or ask Tony for a reference output to compare?
