# SW-648 Repository cleanup: what can be done now (v1, 2026-12-11)

Branch `tram/sw-648-repo-cleanup` from `origin/master` 9ef9280. Source of decisions: workbook
`docs/SW-634_codebase-inventory.xlsx` after the 2026-12-10 meeting with Avichai.

## Do now
1. **Delete 8 obsolete notebooks in `notebooks/pipeline/`** ("Do you still use this?" = No, "delete"):
   `02`-`05`, and `full/01`, `02`, `04`, `05`. Update `tests/unit/test_pipeline_notebooks.py`, `README.md`,
   `PIPELINE_V2_USER_GUIDE.md`, `PIPELINE_V2_ARCHITECTURE.md` (not the bucket layout section, that is SW-649),
   `pipeline_v2_configuration.md`.
2. **Delete `notebooks/lenny/archive/lucia_clustering_feb2026_generate_model_report.ipynb`** (same answer) and
   add a `README.md` in that folder: kept for reference, not maintained (P3, choice A).
3. **Delete 3 docs** ("Remove instead"): `NOTEBOOK_MIGRATION.md`, `PIPELINE_V2_MERGE_HANDOFF.md`,
   `PIPELINE_V2_OOF_TSF_MRMR.md`. Nothing links to them.

**Change 2026-12-11 (Tram): archive the 9 notebooks instead of deleting them.** The 8 from
`notebooks/pipeline/` go to `notebooks/pipeline/archive/` (the `full/` ones to `archive/full/`) with a README;
the `lenny` one goes back to `notebooks/lenny/archive/`, which is already an archive. Docs, tests and the 3
deleted docs stay as they are. New commit on top, no history rewrite.

**Change 2026-12-14 (Tram: act on the answered rows of the Notebooks sheet).** The sheet now answers Gilad's and
Lenny's rows, and P3 moved from A to B (delete from master). This replaces the 12-11 archiving.
- Delete: the 8 archived `notebooks/pipeline/` notebooks, all 18 in `notebooks/lenny/archive/` (and the README
  added there), and 10 of the 11 `notebooks/gilad/` notebooks marked "Remove".
- Hold `gilad/pipeline_v2_holdout_model_reports.ipynb`: `run_holdout_reports_grid.py` runs it and the workbook
  has no row for that script. Ask Gilad.
- Keep: rows answered "Keep" (2 Gilad notebooks, SW-658; 3 Avichai) and unanswered rows.
- Update docs that tell readers to open a removed notebook. Code docstrings that only say where an algorithm
  came from stay.
- Merge master into the branch first (SW-589, SW-606, SW-653 have merged).

Done 2026-12-14: merge `66db3f2`, removals `c90baf4`, pushed. 36 notebooks deleted against master; unit tests
682 passed, 1 skipped. New conflicts: `gilad/relive_type5_beta` (`heatmaps_lucia_by_type.ipynb`),
`gilad/lenny_archive` (4 notebooks). SW-648 Jira description still mentions labelling the lenny archive.

**Change 2026-12-14 (Tram): restore everything this branch deleted and archive it instead.** This overrides the
sheet's "delete". 36 notebooks and 3 docs:
- `notebooks/pipeline/archive/` (8), `notebooks/gilad/archive/` (10), `notebooks/lenny/archive/` (18, in place),
  `docs/archive/` (3). Each archive folder gets a README.
- Docs that point to a moved notebook use the new path. The held notebook stays in place.

Done 2026-12-14: `98d0936` (archived), pushed; 682 passed, 1 skipped. SW-648 Jira description still says
"Delete".

## Not now
- `TYPE1_61_CROP_WP_M1_A070_PW2_HANDOFF.md` ("Remove instead"): both open SW-589 branches edit it. Delete after
  they merge.
- `ensemble_decisions.py`: already removed on master (Gilad, `934dc4d`).
- `feature_selection_stable.py`, 4 `pin_*` scripts: "Agree" in the sheets, "waiting for eran" in the P4 comment.
- `lucia_pipeline_parallel.py`, 2 configs: no answer.
- Avichai's notebooks (`label_scheme_import`, `lucia_data_analize`, `co2_graph_analizer`): "Keep instead".
- P6 requirements files: on hold since 2026-12-08 until `gilad/relive_type5_beta` and
  `tram/sw-589-training-defaults` merge (neither has).
- P11 dashboard: scope not agreed with Gilad.

## Done when
Unit tests give the same failures as clean master (none new); nothing outside the deleted files names them
(except the held handoff doc); test merges with active branches checked; branch pushed; Tram opens the PR.

## Log
- 2026-12-11: done. `ac328ae` (9 notebooks deleted, archive README, test and 4 docs plus the quickstart updated,
  one error message in each `06_model_reports` notebook) and `779ef67` (3 docs deleted). Unit tests: master
  538 passed, 1 skipped; branch 534 passed, 1 skipped (4 tests removed with their notebooks); the same 3 files
  that cannot import were ignored. No new merge conflicts except 3 notebooks on `gilad/lenny_archive` (edited
  there in September, deleted here). Pushed. PR not opened, Jira unchanged.
- 2026-12-11: Tram approved narrowing SW-648 to what is done. Created SW-657 ("repository cleanup, part 2") for
  the "Not now" items; SW-648 description trimmed to match. Tram opens the PR.
- 2026-12-11: archived the 9 notebooks (`5119a5b`, pushed); 534 passed, 1 skipped. The conflict with
  `gilad/lenny_archive` is gone (git follows the renames). SW-648 Jira description still says "Delete".
  `C:/t648` (pytest temp folder) left on disk: its removal was blocked by a safety check.
- 2026-12-15: Tram decided to keep `gilad/pipeline_v2_holdout_model_reports.ipynb` in place (the sheet says
  "Remove"), because `run_holdout_reports_grid.py` runs it. No question to Gilad needed. SW-648 description now
  says "archive". Definition of Done met; next step is Tram opening the PR.
