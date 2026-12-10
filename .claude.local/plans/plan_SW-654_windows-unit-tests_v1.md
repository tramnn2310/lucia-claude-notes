# SW-654 Two unit tests fail on Windows (v1, 2026-12-10)

Branch: `tram/sw-654-windows-tests` from `origin/master` 61ed2a3. Tests only; no code change.

| Test | Cause | Fix |
|---|---|---|
| `test_visualization_stage.py::test_visualization_skips_unavailable_optional_report_inputs` | asserts `endswith("/visualization/valid")`; Windows paths use `\` (`stages/visualization.py:236` is correct) | compare `Path(...).parts[-2:]` |
| `test_delete_pipeline_run.py::test_resolve_run_dir_accepts_a_home_relative_lucia_runs_path` | not a separator problem: `symlink_to` raises WinError 1314 without Developer Mode / admin | skip only when the symlink can't be created |

Done when: both tests pass or, for the symlink one, skip with a reason on an account without symlink
rights; unchanged on Linux; branch pushed; Tram opens the PR.
