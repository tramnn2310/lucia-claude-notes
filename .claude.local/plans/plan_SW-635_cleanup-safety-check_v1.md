# SW-635 Safety check for the codebase cleanup (v1, 2026-12-14)

Status: **superseded by v2 (2026-12-14).** No code written. Jira: In Progress (2026-12-14).

## Goal (from the ticket)

Choose reference runs and compare their results before and after a change. Out of scope: full test coverage.
Done when the comparison is repeatable, passes on the current code, and the uncovered parts are listed.

## What exists (origin/master 4ecc1a4)

- `tests/system/`: end-to-end runs on synthetic data (`tests/conftest.py::build_clinical_frame`, seed 0).
  They check behaviour (splits, leakage, planted signal, same seed gives same splits and probabilities).
  They do **not** compare outputs between two versions of the code, so a change that shifts results but
  keeps behaviour would pass.
- `scripts/run_pipeline_parity.py`: compares legacy notebooks with a V2 run. The four notebooks it runs are
  no longer on master, so it can't run. Its `compare_runs` idea (hash, then DataFrame equality) is reusable.
  Its note "training splits are unseeded" is out of date: training and holdout both seed `random` and NumPy.
  Removing it is a separate decision (workbook row "Files must still work" r19 is still blank).

Baseline on 4ecc1a4 (Windows, `.venv`, 2026-12-14): `pytest tests/system` gives 18 passed in 13 min 42 s.
The check runs every scenario twice (base and working tree), so keep the scenarios few and the data small,
and record the run time in workstream 2.

## Approach

Compare **two versions of the code on the same machine**: run the reference scenarios with the base ref
(in a temporary git worktree) and with the working tree, then compare the outputs.

No stored expected results in the repo: floating-point results can differ between Windows, Linux and library
versions, so committed values would fail for the wrong reason.

One script, `scripts/cleanup_check.py`:

```
python scripts/cleanup_check.py --base origin/master           # before/after
python scripts/cleanup_check.py --base HEAD --repeat           # same code twice: must report no difference
```

- Scenarios are driven through the `lucia_pipeline.py` command line (`--config`, `--clinical-path`, `--set`),
  so the commands are checked too (needed for SW-659 and SW-660).
- The synthetic data and reference configs come from the current tree for **both** sides, so only the code differs.

### Reference scenarios (synthetic data)

| # | Scenario | Covers |
|---|---|---|
| S1 | LUCIA, two groups: full `run` (preprocessing to training, holdout on) | main path, SW-656 outputs |
| S2 | ReLIVE, four groups: holdout | multi-group defaults |
| S3 | Clustering off | per-trace training |
| S4 | The same run built one `stage` at a time, then `holdout --run-dir` | SW-659, SW-660 |
| S5 | `estimation` on the S1 run | estimation stage |

### What is compared

| Output | Rule |
|---|---|
| File list of each run folder | names, after removing run ids and timestamps |
| `.pkl` tables | DataFrame equality |
| `.csv` | same columns, rows and values (tolerance 1e-12) |
| `.json` | equal after dropping volatile keys (times, paths, git commit, environment) |
| `.joblib` models | not byte-compared; their predictions are in the result tables |

The report lists each difference by scenario and file, and exits non-zero if there is any. An intended change
(SW-656 moves files) shows up as differences, and the person making it explains them in the PR.

## Workstreams (stop after each for review)

1. **Repeatability.** Run S1 twice on master and record what differs. This fixes the volatile-key list.
2. **Script and tests.** S1 to S5, the comparison, unit tests for the comparison rules.
3. **Proof it works.** `--repeat` gives no difference; a deliberate small change (e.g. a threshold) is reported.
4. **Docs.** A short section in `docs/`: when to run it, how to read the report, what it doesn't cover.

Branch `tram/sw-635-cleanup-safety-check` from `origin/master`; Tram opens the PR, then link it on SW-635.

## Not covered (to confirm in workstream 2 and list in the doc)

- Real data: real signal shapes, missing values, real study-group mixes.
- GCS: dataset publishing, `publish-results`, `publish-model(s)`, `runs list`, `runs pull`, uploads.
- Plots: visualization, shape heatmaps, model-report images.
- `model_dashboard/`, notebooks, GPU training, `--resume` and `--force`.

## Open questions for Tram

1. **Real-data reference run?** Proposal: synthetic only in this ticket. Add `--clinical-path` as an option so
   anyone can run the same comparison on a published dataset by hand. Nothing from real data is committed.
2. **Script in the repo** (proposal) or private in `.claude.local/`?
