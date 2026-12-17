# SW-635 W1 (feasibility): review note, 2026-12-17

Branch `tram/sw-635-cleanup-safety-check` from `origin/master` 2c97a68. Pushed. No PR.

## Commits
- 168b506 SW-635 Let the synthetic data exercise the landmark detector
  (tags `SW-635-W1-start` = 2c97a68, `SW-635-W1-review` = 168b506)

## Files
- `tests/conftest.py`: `build_clinical_frame` takes `signal_scale` and `db_trig_offset`; defaults give the
  same data as before (checked with exact frame equality).
- `tests/unit/test_synthetic_frame.py` (new): shifted triggers are moved back in `lp`, `bp`, `bp1`.

## Test evidence (Windows, temporary venv from requirements.txt, Python 3.12)
- System tests: 18 passed (8 min 12 s), with extended-length temporary paths (see finding 2).
- Whole suite before the commit: 750 passed, 1 skipped, 6 xfailed, 9 failed. 8 failures were the path limit;
  1 was the uncommitted-code warning, and that test passes after the commit.
  `tests/unit/test_protocol6_con_fact.py` left out (finding 3). The whole suite was not re-run after the commit.
- T1 run twice through estimation (about 87 s each): every .csv, .parquet, data table and saved model is
  byte-identical.
- `lp`, `bp`, `bp1` through estimation (about 90 s each): 240 `type_1` traces `db_close`, 240 `type_5` default path.

## What differs between two identical T1 runs
- .json / .yaml: times, durations, run ids, folder paths, `effective_config.sha256`,
  `resume.artifact_checksums`, `saved_at`, `timestamp`, weights/model file names.
- Folder and file names carry timestamps (model, feature, holdout runs; weights).
- .xlsx: bytes differ; the only differing cells are 6 times/ids/paths in `training_session.xlsx`.
- `tracker.pkl`: not a table. Removed traces and events are equal once `started_at` is dropped; its config holds paths.

## Findings
1. The pipeline crashes on Windows when its output is piped or redirected: `feature_extraction.py` prints a
   non-ASCII arrow (UnicodeEncodeError). Workaround: `PYTHONUTF8=1`. Exists on master; not fixed here.
2. With Windows long paths off, saving model weights fails once the path passes 260 characters. The run folder
   and weight names alone are about 200. The check script must keep its folders short or use `\\?\` paths.
3. `tests/unit/test_protocol6_con_fact.py` imports `scripts.protocol6_con_fact`, which is not on master.
4. T3 needs `features.sensor_type=type_1`; the default `type_2` leaves no rows.
5. `tests/unit/test_trace_preprocessing.py` already compares all four methods' preprocessing output with stored
   numbers. T3 adds what happens after preprocessing.

## Decisions for W2
- The script sets `PYTHONUTF8=1` and short (or `\\?\`) run folders.
- Compare .xlsx by cell values and `tracker.pkl` by removed traces and events, ignoring the items above.

## Questions for Tram
- Fix finding 1 (one-line print) in its own ticket, or leave it?
- Raise finding 3 with Avichai?

## Review commands
    git diff SW-635-W1-start SW-635-W1-review
    python -m pytest tests/unit/test_synthetic_frame.py
