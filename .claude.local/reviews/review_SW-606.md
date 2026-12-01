# Review: SW-606, default pipeline config values (finding G3)

- **Date:** 2026-12-01 (Linux)
- **Branch:** `tram/sw-606-config-defaults`, pushed (tip `40a1481`)
- **Base:** `origin/master` `3bb79ed` + merge of SW-611 `1a09f59` (`d422645`)
- **Tags:** `sw606-start` (`d422645`), `sw606-review` (`40a1481`), pushed
- **Plan:** `.claude.local/plans/plan_SW-606_config-defaults_v1.md`
- **Status:** approved by Tram 2026-12-01. PR opened by Tram 2026-12-01 (description: `.claude.local/prs/sw606_description.txt`). Jira In Progress, no new comment; findings file not edited.
- **Merge order:** SW-611 must be in `master` first, or go in with this branch.

Review diff: `git diff sw606-start sw606-review`

## Commits

| Commit | What |
|---|---|
| `9e4688e` | Default values, study defaults file, report source rule, blind patient rule, pinned configs, tests |
| `4952384` | Docs |
| `40a1481` | System tests name their study groups (`tests/system/synthetic_run.yaml`) |

## Read in this order

1. `configs/pipeline/validation_only.yaml`, `configs/pipeline/relive_defaults.yaml`
2. `src/core/config/loader.py` (`_study_defaults_path`), `merge.py` (`drop_replaced_blind_share`)
3. `src/core/stages/model_reports.py` (`resolve_model_report_source`)
4. `src/core/study_labels.py` (`relive` profile)

## Decisions to confirm

1. **Blind test 10%** is our reading of Avichai's "10% test set". Gilad not answered.
2. **Report source:** `auto` rule changed instead of setting `source: training`.
3. **`study_profile: relive`** now means F0+F1 vs F3+F4 (was F1 vs F3).
4. **Lab example** keeps old values and holdout off. Any other lab or personal run config inherits the new defaults.
5. **Experiments** `relive_beta_preprocess` and `type1_61_...` pin `blind_test_percent: 0`. Their other changed keys (`holdout.test_percent`, `n_holdouts` in fold-plan mode) have no effect.

## Behaviour changes for anyone using the defaults

- A default run now also runs ten holdouts: more time (LUCIA: 10 x 100 permutations per model on top of 100).
- `lucia550` overlays: unchanged on an existing run (`--run-dir`). Used to start a new run, they now inherit NOT_LC and the other new feature values; their holdout settings are explicit.

## Open

- **ReLIVE reports** label the two classes `F1` and `F3` although they hold F0+F1 and F3+F4 (seen in a synthetic run, training and holdout reports; already so for F3+F4 before). Report code not changed.
- **F0 in real data** not checked (no real data here).
- **Models by run type** come from G9 on `tram/sw-589-training-defaults`; on this branch alone, per-trace runs still default to the legacy models.
- No real-data run.

## Tests

| Code | Passed | Failed | xfailed | Errors |
|---|---|---|---|---|
| base `d422645` | 527 | 0 | 6 | 1 (SW-610) |
| `40a1481` | 549 | 0 | 6 | 1 (SW-610) |
| `40a1481` + `training-defaults` + `estimation-tools` | 685 | 0 | 6 | 1 (SW-610) |

Only conflict in the trial merge: `docs/pipeline_review_findings.md` (this branch doesn't edit it).

22 more tests than the base: 21 new cases below and one more shipped-config load case (`relive_defaults.yaml`). "Before" = test run on `d422645`.

| Test (`tests/unit/test_default_config.py` unless noted) | Cases | Covers | Failed before |
|---|---|---|---|
| `test_study_defaults` | 3 | LUCIA and ReLIVE values | 3 |
| `test_command_line_study_picks_the_study_defaults` | 1 | `--set study=relive` | 1 |
| `test_lucia_records_no_study_defaults_file` | 1 | provenance | 1 |
| `test_run_config_and_command_line_beat_the_study_defaults` | 1 | precedence | 1 |
| `test_finished_run_keeps_its_values_when_the_study_changes` | 1 | snapshot | 1 |
| `test_at_most_five_top_level_default_files` | 1 | G3 limit | 0 (guard) |
| `test_auto_report_source` | 5 | report source rule | 1 |
| `test_default_reports_read_the_training_run` | 1 | default reports | 0 (guard) |
| `test_named_blind_patients_replace_the_default_share` | 2 | run config, `--set` | 0 (guard for the new default) |
| `test_named_blind_patients_replace_the_share_of_a_finished_run` | 1 | `--run-dir` | 0 (guard) |
| `test_blind_patients_and_a_share_in_one_layer_are_rejected` | 1 | error kept | 0 (guard) |
| `test_empty_blind_patient_list_keeps_the_default_share` | 1 | empty list | 1 |
| `tests/system/test_pipeline_e2e.py::test_default_stages_run_training_and_holdout` | 2 | both example runs end to end | 2 |

Updated for the new values: `test_study_labels.py` (6 failed before), `test_pipeline_runner.py` (3), `test_pipeline_config.py` (1).

## Proposed G3 wording (not committed; for Tram)

**Status:** FIXED · **Verified:** yes

**Resolution:** Defaults set on SW-606 (Avichai, 2026-11-30).
- **LUCIA** (`validation_only.yaml`): NOT_LC vs LC, 10 features, 100 permutations.
- **ReLIVE** (`relive_defaults.yaml`, for `study: relive`): F0+F1 vs F3+F4, 5 features, 50 permutations.
- **Both:** 10% blind test, holdout on next to training with 10 holdouts. The 10% setting is our reading of "10% test set".
- **Files:** 5 top-level YAMLs.
- **Open:** ReLIVE report labels still read F1 / F3.
- **Tests:** `tests/unit/test_default_config.py`; `test_default_stages_run_training_and_holdout`.

Before marking FIXED, confirm Gilad's note (review every input in `resolved_config.yaml`): Tram decided "unchanged for now" (2026-12-01); Gilad hasn't confirmed on SW-606.
