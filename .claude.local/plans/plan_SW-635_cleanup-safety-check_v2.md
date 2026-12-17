# SW-635 Safety check for the codebase cleanup (v2, 2026-12-14)

Status: **W3 in progress (paused 2026-12-17).** W1 and W2 approved. See `handover/handover_SW-635_2026-12-17.md`.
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

## Current state (origin/master 2c97a68, updated 2026-12-17)

- `tests/system/`: behaviour checks on synthetic data. No comparison between two versions of the code.
  Baseline (Windows, `.venv`, 2026-12-14, on the older 4ecc1a4): 18 passed in 13 min 42 s. Not re-run on
  2c97a68; W1 does that.
- `scripts/run_pipeline_parity.py`: needs four notebooks that are no longer on master, so it can't run.
  Left as it is (its workbook row is still blank).
- Randomness is seeded in training and holdout, so an exact comparison is realistic (to confirm in W1).

### Two preprocessing paths

`preprocessing.trace_method` picks the path (code: `src/core/trace_preprocessing.py`).

| | `rh_triggers` (default) | `lp`, `bp`, `bp1` (GRID_CLEAN) |
|---|---|---|
| Edges | database landmarks | detected again (database +/-15, then +/-150, else database value) |
| Alignment | warps to fixed positions, length 482 | crops or pads the plateau only |
| Length filter | 450 to 700 samples | cohort median -60 / +120 |
| Normalization | L2 | z-score |
| Sensor types | all | `type_1`, `2`, `7`, `8`; others and non-sensor rows take `rh_triggers` |

`lp` (last plateau) anchors DOWN on the last plateau sample of each trace. `bp` (breath point) measures one UP
and one DOWN point per breath on the step depth. `bp1` is `bp` with DOWN one sample earlier.

Synthetic system runs use the default path. `tests/unit/test_trace_preprocessing.py` compares against stored
reference output; W1 checks how much of T3 it already covers.

Probe on 2c97a68 (2026-12-17):
- Synthetic traces as generated (amplitude about 1.0; detection needs steps of 130 for `type_1`/`2`) pass
  through, but every landmark keeps the database value (`new_*_source = db`).
- Signals scaled by 10000: every landmark is detected (`db_close`), in all three methods.
- Database landmarks shifted by 6: detection moves them back (UP 6, DOWN 5). Shifted by 100: found by the
  wide search (`db_wide`). Shifted by 40: still `db_close`, but the point lands partway up the slope, so the
  source alone doesn't show the edge is right.
- Command-line run to preprocessing with `type_1` and `type_5`, all three methods: 40 `type_1` traces took the
  GRID_CLEAN path, 40 `type_5` the default path, none dropped. Later stages not tried.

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

| Test | In short | Meets |
|---|---|---|
| T1 | The main run, all at once | R1, R3 |
| T2 | The same run, one command at a time | R3, R4 (SW-659, SW-660) |
| T3 | The `lp`, `bp`, `bp1` preprocessing methods | R1, R4 (P5) |
| T4 | The ReLIVE study, four groups | R1 |
| T5 | Must-keep commands outside a normal run | R3 |

In T1 to T4, "before" is the code at the base ref and "after" is the working tree. Both use the same synthetic
data and settings. A difference between before and after **fails the check**.

### T1: the main run

**Purpose.** Show that a change did not alter the results of the normal LUCIA pipeline. This is how most
results are produced.

**What is tested.** One `run` command: preprocessing (`rh_triggers`), clustering, features, holdout, training
and estimation. Every saved table, selected feature list, prediction, metric and removal record is compared
(see "What is compared").

**Expected result.** Before and after are identical. Running the same code twice also gives no difference.

### T2: one command at a time

**Purpose.** Show that `stage` and `holdout` still work. They go through different code from `run` to decide
which steps to run and which settings to use, so T1 would not notice if they broke.

**What is tested.** The pipeline is built step by step, and holdout results are produced in five ways:

| Way | Starts from | What differs |
|---|---|---|
| `holdout --run-dir` | run built with `run --to-stage preprocessing`, then `stage clustering` and `stage features` | runs holdout only |
| `stage holdout --run-dir` | its own run built up to features | runs holdout only |
| `run --stage holdout --run-dir` | its own run built up to features | also plans `preprocessing`, `clustering`, `features` |
| `holdout --config` | nothing (new run) | skips the whole-pool feature selection |
| `holdout --run-dir --config` | its own run built up to features | takes new holdout settings from `--config` in place of the run's saved ones |

`stage training` and `stage estimation` then run on the first run. Each way needs its own run: a copied run
folder is rejected because its saved config names the original folder.

**Expected result.**
- Before and after are identical for each command.
- The first four ways also match T1 on the same code. This is expected but not yet tried. A difference here is a
  finding for SW-659/SW-660, not a fault in the check.
- The fifth way is meant to differ from T1: its `--config` changes a holdout setting that visibly alters the
  holdout tables. If they match T1, the setting was ignored and the test fails.

### T3: the other preprocessing methods

**Purpose.** Show that a change did not alter the results of `lp`, `bp` or `bp1` (P5 plans to change this
code). The other tests only use `rh_triggers`.

**What is tested.** One run per method, with `type_1` rows (new path) and `type_5` rows (default path):
landmark detection, the length filter, cropping or padding the plateau, z-score, and the choice of path per
row. The synthetic signals are at ADC scale and the database landmarks are shifted by 6 samples.

**Expected result.**
- Before and after are identical.
- The detector moves the shifted landmarks back (in the probe: UP 6, DOWN 5 samples) and records `db_close`,
  not `db`. This proves the detector ran.
- `type_1` rows take the new path and `type_5` rows the default path.

### T4: the ReLIVE study

**Purpose.** Show that a change did not alter ReLIVE results. ReLIVE has its own defaults
(`relive_defaults.yaml`) and four study groups, while T1 has LUCIA's two.

**What is tested.** A run through holdout with groups F0 and F1 (control) against F3 and F4 (positive),
including how the four groups are combined into two.

**Expected result.** Before and after are identical, and all four groups are present in the results.

### T5: must-keep commands without a full run

**Purpose.** Show that the other commands owners asked to keep still work after files are moved or removed.

**What is tested and expected.** Unlike T1 to T4, these are mostly pass/fail checks on the working tree, not a
before/after comparison. Nothing touches real cloud storage.

| Item (owner's answer) | What is tested | Expected result |
|---|---|---|
| `publish-results`, `publish-model(s)`, `runs list`, `runs pull` (rarely) | `test_results_store.py`, fake bucket | all tests pass |
| `delete_pipeline_run.py` (rarely) | `test_delete_pipeline_run.py` | all tests pass |
| `estimate_holdout_run.py` (rarely) | `test_holdout_stage.py`, `test_run_record_checks.py` | all tests pass |
| `lucia_pipeline_parallel.py` (yes) | starts, and a small dry run (no tests exist) | exits without error |
| `publish_clinical_dataset.py` (yes) | starts, and publishes synthetic files to a fake bucket (no tests exist) | exits without error; the expected files are in the fake bucket |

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
   Extend `build_clinical_frame` with optional ADC scale and offset database landmarks (defaults unchanged, so
   existing tests are unaffected). Re-run the system tests, and take `lp`, `bp` and `bp1` runs past
   preprocessing to training.
2. **Comparison.** `scripts/cleanup_check.py`, the output mapping, unit tests for the comparison rules, T1.
3. **Remaining tests.** T2 to T5. Record the run time (each test runs twice).
4. **Proof it works.** `--repeat` gives no difference; a planted change in each path (`rh_triggers`, `lp`/`bp`,
   training threshold) is reported. Measure with `coverage` which source files the tests execute.
5. **Docs.** `docs/`: when to run it, how to read the report, what isn't covered.

Branch `tram/sw-635-cleanup-safety-check` from `origin/master`; Tram opens the PR, then link it on SW-635.

`coverage` is not installed. It would be installed locally for W4 only, not added to the requirements files.

## W1 results (2026-12-17)

- Two identical T1 runs differ only in times, run ids, paths and checksums over them: an exact comparison works (R2).
- W2 must: set `PYTHONUTF8=1` (piped output crashes on Windows otherwise); keep run folders short or use `\\?\` paths
  (260-character limit); compare `.xlsx` by cell values and `tracker.pkl` by removed traces and events.
- T3 must set `features.sensor_type=type_1`.
- One run through estimation takes about 90 s.

## Not covered

- Real data: real signal shapes, missing values, real study-group mixes.
- Real GCS: access, uploads, audit export (only a fake bucket).
- Plots: visualization, shape heatmaps, model-report images.
- `model_dashboard/` (must keep, but P11 says it doesn't yet read V2 outputs properly).
- `notebooks/gilad/site_leading_features.ipynb` (rarely used; SW-658 decides its fate).
- Requirements file removal (P6): both sides use the same environment, so it needs a fresh install.
- GPU training, `--resume`, `--force`, clustering off (no config in the repo turns it off).
- The `--config` overlays for `stage features` and `stage shape_heatmaps`: they are only on the unmerged branch
  `gilad/relive_type5_beta` (checked 2026-12-17).

W4's coverage result corrects this list.

## Open questions for Tram

1. **Real-data run?** Proposal: synthetic only in this ticket, with `--clinical-path` so anyone can run the
   same comparison on a published dataset by hand.
2. **Script in the repo** (proposal) or private in `.claude.local/`?
3. **Dashboard:** leave uncovered (proposal), or ask Tony for a reference output to compare?
