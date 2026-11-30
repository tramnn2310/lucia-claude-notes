# Review: SW-611, who chooses the study groups

- **Date:** 2026-11-30 (Windows)
- **Branch:** `tram/sw-611-study-group-precedence`, pushed, from `master` `b0e17b0`
- **Tags:** `sw611-start` (`b0e17b0`), `sw611-review` (`b0ae2bf`), `sw611-review-r2` (`23c5230`), `sw611-review-r3` (`1a09f59`), all pushed
- **Remote:** `git@ssh.bitbucket.org:nanosemedalgoteam/lucia.git` (SSH since 2026-11-30, Windows)
- **Plan:** `.claude.local/plans/plan_SW-611_study-group-precedence_v1.md` (Q1–Q4 as recommended)
- Rounds 1–2 **approved** by Tram 2026-11-30 (Jira comment 20521, Done). Round 3 **approved** by Tram 2026-11-30, SW-611 Done. PR not opened.

## Commits

| Commit | What | Files |
|---|---|---|
| `e2bd9b7` | Run config and command line choose the study groups | `src/core/config/merge.py`, `src/core/config/loader.py`, `tests/unit/test_study_labels.py` |
| `b0ae2bf` | Document which config chooses the groups | `validation_only.yaml` (comment only), `pipeline_v2_configuration.md`, `PIPELINE_V2_ARCHITECTURE.md` |
| `23c5230` | Reject removing a profile without naming both groups (Round 2) | `merge.py`, `test_study_labels.py`, `pipeline_v2_configuration.md` |
| `460de80` | Reject a list in a single-label key (Round 3) | `merge.py`, `test_study_labels.py`, `pipeline_v2_configuration.md` |
| `1a09f59` | Reject a group change the holdout lists would not follow (Round 3) | `merge.py`, `loader.py`, `test_study_labels.py`, `pipeline_v2_configuration.md` |

## Read in this order

1. `merge.py`: `check_study_group_forms` (both forms in one layer) and `drop_replaced_study_groups` (what the higher layer replaces; lab error).
2. `loader.py`: `_below`, called before defaults → run config and before merged → command line.

`deep_merge`, `apply_dot_overrides`, `resolve_study_group_lists`, the stages and `validate.py` are unchanged.

## Tests added (17 cases, `tests/unit/test_study_labels.py`)

"Before" = the final test file run on `b0e17b0`.

| Test | Cases | Covers | Failed before |
|---|---|---|---|
| `test_run_config_single_label_beats_default_list` | 2 | run `control_group`; run `positive_group` | 2 of 2 |
| `test_run_config_profile_beats_default_lists` | 2 | `relive`, `lucia`, with report labels | 2 of 2 |
| `test_command_line_groups_beat_run_config` | 2 | `--set` single over run list; list over run single | 1 of 2 (list over single already worked) |
| `test_command_line_profile_replaces_groups_only_when_it_changes` | 2 | changed profile replaces; same profile keeps `F3, F4` | 1 of 2 (guard) |
| `test_both_label_forms_in_one_layer_are_rejected` | 3 | run config (control, positive); command line | 3 of 3 |
| `test_both_label_forms_in_the_defaults_are_rejected` | 1 | defaults file | 1 of 1 |
| `test_empty_label_forms_do_not_count_as_set` | 1 | `[]` / `null` next to the other form | 0 (guard) |
| `test_command_line_changes_groups_of_a_resolved_run` | 2 | finished run + `--set` single key; profile | 2 of 2 |
| `test_group_labels_over_a_lab_profile_are_rejected` | 1 | lab error | 1 of 1 |
| `test_custom_profile_lets_group_labels_replace_a_lab_profile` | 1 | `custom` + both lists over lab | 0 (guard) |

Total: 13 red before, 4 guards. Also fixed: `test_unused_study_group_is_left_out[NOT_LC-L-RAD]`.

## Full suite (Windows)

| Code | Passed | Failed | Skipped | xfailed | Errors |
|---|---|---|---|---|---|
| `b0e17b0` | 473 | 3 | 0 | 6 | 1 |
| SW-611 | 491 | 2 | 0 | 6 | 1 |
| SW-611 + the 4 open SW-589 branches | 644 | 0 | 1 | 6 | 1 |

- The error is SW-610 (`test_protocol6_con_fact.py`).
- The 2 failures on the SW-611 branch also fail on `b0e17b0` (symlink rights; path separator). The combined run has neither failure; the symlink test is skipped there.
- Trial merge order: `training-defaults` (contains `preprocess-features`) + SW-611 + `reports` + `estimation-tools`. SW-611 merged clean; the only conflict was `docs/pipeline_review_findings.md` from `reports` (known, resolved one-sided in the throwaway worktree).
- Not run on Linux.

## Other checks

- Plan rows 1–11 resolve to the "Should be" column.
- All 15 tracked configs under `configs/` give the same output before and after (11 resolve to the same groups, labels and holdout lists; 4 overlay/tuning files are rejected with the same error on both).

## Behaviour to know about

- A `--run-dir` rerun that changes the profile keeps the old report labels (Q4, documented).
- `lab` plus group lists in the same file still uses `features.lab` (Q3).

## Round 2 (2026-11-30): removing a profile without naming the groups

- **Asked by Tram:** make the edge case an error, with a test.
- **Commit:** `23c5230`, tag `sw611-review-r2`, pushed. Files: `merge.py`, `test_study_labels.py`, `pipeline_v2_configuration.md`.
- **Now:** `study_profile: custom` or `""` from a higher layer over `relive` / `lucia` / `lab` fails unless both classes are named. The empty string gave the same `NOT_LC` / `LC` fallback, so it is covered too. Finished runs and run configs that list their groups keep them.

| Test | Cases | Covers | Failed before (`b0ae2bf`) |
|---|---|---|---|
| `test_removing_a_profile_without_naming_both_groups_is_rejected` | 4 | `custom` with no groups; with one class; over `lab`; empty profile | 4 of 4 |
| `test_removing_the_profile_keeps_groups_named_in_the_run_config` | 1 | listed groups kept | 0 (guard) |
| `test_removing_the_profile_of_a_resolved_run_keeps_its_groups` | 1 | finished run | 0 (guard) |

- Full suite on Windows: **497 passed**, 2 failed, 6 xfailed, 1 error (the same 2 failures and SW-610 as on `b0e17b0`).
- Tracked configs: same output as on `b0e17b0`.
- Trial merge with the 4 open SW-589 branches: only the findings-file conflict from `reports`. Ran study label, pipeline config, trace mode config and system tests: 119 passed. The full combined suite was last run on `b0ae2bf`.

## Round 3 (2026-11-30): two cases missed in rounds 1 and 2

Asked by Tram after the approval. Both were found while summarizing the remaining cases.

1. **List in a single key** (`460de80`). The new precedence made `control_group: [A, B]` become one label `"['A', 'B']"`. Now an error naming the list key.
2. **Holdout lists** (`1a09f59`). A higher layer that changes a class in `features`, while a lower layer lists `holdout.<class>_groups` that differ from the new labels, must set that list too (`[]` follows `features`). `master` already had this mismatch for list overrides, so `--set features.positive_groups=...` on `relive_beta_preprocess.yaml` alone now fails.

| Test | Cases | Covers | Failed before (`23c5230`) |
|---|---|---|---|
| `test_a_list_in_a_single_label_key_is_rejected` | 3 | run config control, positive; command line | 3 of 3 |
| `test_changing_groups_that_holdout_would_not_follow_is_rejected` | 4 | list, single key, profile, lab PPB | 4 of 4 |
| `test_changing_groups_of_a_resolved_run_needs_the_holdout_list` | 1 | finished run | 1 of 1 |
| `test_holdout_stage_groups_after_a_group_change` | 4 | list set too; `[]`; same labels; other class | 0 (guards) |

- Full suite on Windows (`1a09f59`): **509 passed**, 2 failed, 6 xfailed, 1 error (same 2 failures and SW-610 as `b0e17b0`).
- Full suite with the 4 open SW-589 branches merged: **662 passed**, 1 skipped, 6 xfailed, SW-610 error. Only the known findings-file conflict.
- Tracked configs: same output as `b0e17b0`. Holdout stage settings checked; no holdout training run.

## Review commands

```
git -C "C:\10. NANOSE\lucia" log --stat sw611-start..sw611-review-r3
git -C "C:\10. NANOSE\lucia" diff sw611-start..sw611-review-r3 -- src
```
