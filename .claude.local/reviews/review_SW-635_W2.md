# SW-635 W2 (comparison script and T1): review note, 2026-12-17

Branch `tram/sw-635-cleanup-safety-check`. Pushed. No PR.
Tags: `SW-635-W2-start` = 168b506, `SW-635-W2-review` = W2 commit.

## Files
- `scripts/cleanup_check.py` (new): temporary worktree for the base ref, T1 on both sides, output mapping
  (`LAYOUT`), comparison rules, report. Exit 0 / 1 / 2.
- `tests/unit/test_cleanup_check.py` (new): 9 tests of the comparison rules.

## Test evidence (Windows, temporary venv)
- Unit tests: 9 passed.
- `--base HEAD --repeat`: T1 PASS (about 5 min).
- `--base origin/master`: first run flagged `training_session.xlsx` (commit, branch, dirty count stored as
  rows); fixed, then T1 PASS (about 3 min). `--repeat` was not re-run after that fix.
- The system tests and whole suite were not re-run: W2 changes no pipeline code.

## Decisions
- Folder and file names carry timestamps, so outputs are matched by logical name.
- Run folders use `\\?\` paths and `PYTHONUTF8=1` (W1 findings 1 and 2).
- Ignored: times, run ids, paths, commit/branch, environment, checksums, the saved config's hash.
- Models, plots and .html: presence only.
- Not built: `--clinical-path` (plan open question 1 is unanswered, and real data needs its own config).

## Not proven yet
- That a real code change makes the check fail: only unit tests show the comparer reports differences.
  W4 plants changes in the pipeline.

## Questions for Tram
- Do you want `--clinical-path` for manual real-data runs?

## Review commands
    git diff SW-635-W2-start SW-635-W2-review
    python scripts/cleanup_check.py --base origin/master
