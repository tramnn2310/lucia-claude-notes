# SW-611: study groups set by a run are overridden by the defaults (plan v1)

- **Jira:** SW-611 (Bug, assignee Tram; linked to SW-589 and SW-606)
- **Base:** `master` `b0e17b0`
- **Branch (to create):** `tram/sw-611-study-group-precedence`
- **Status:** done and approved by Tram 2026-11-30 (`1a09f59`, tag `sw611-review-r3`), SW-611 Done. PR not opened. Note: `.claude.local/reviews/review_SW-611.md`.
- **Date:** 2026-11-30

## Problem

`validation_only.yaml` sets `control_groups: [L-RAD]` and `positive_groups: [LC]`. The loader deep-merges the layers key by key, then `resolve_study_group_lists` (`src/core/study_labels.py`) prefers the list over the single key and over a profile default. After the merge the loader no longer knows which layer set which key, so the default lists win.

## Confirmed on `b0e17b0` (probe, 2026-11-30, Windows)

| # | Set by | Value | Resolves to now | Should be |
|---|---|---|---|---|
| 1 | run config | `control_group: NOT_LC` | L-RAD vs LC | NOT_LC vs LC |
| 2 | run config | `positive_group: H-RAD` | L-RAD vs LC | L-RAD vs H-RAD |
| 3 | run config | `study_profile: relive` | L-RAD vs LC, report labels L-RAD/LC | F1 vs F3 |
| 4 | run config | `study_profile: lucia` | L-RAD vs LC | NOT_LC vs LC |
| 5 | run config | `control_group` and `control_groups` | the list, silently | error |
| 6 | CLI over a run list `[F1]` | `features.control_group=F2` | F1 | F2 |
| 7 | CLI over run lists `[F1]`, `[F3, F4]` | `features.study_profile=lucia` | F1 vs F3+F4, tagged `lucia` | NOT_LC vs LC |
| 8 | CLI | both forms | the list, silently | error |
| 9 | CLI over a run `study_profile: lab` | `features.control_groups=[M-RAD]` | 0PPB vs 150PPB, silently | error (Q2) |
| 10 | CLI on a finished run (`--run-dir`) | `features.control_group=F2` | ignored | F2 |
| 11 | CLI on a finished run | `features.study_profile=lucia` | ignored | NOT_LC vs LC |

The ticket describes row 1 only. System test: `test_unused_study_group_is_left_out[NOT_LC-L-RAD]` fails; the related unit files pass (56 passed, 1 failed in the three files run).

## Proposed rules

Layers, lowest first: defaults, run config, command line. A finished run's `resolved_config.yaml` takes the place of the first two. The same rules apply between every pair.

1. **Per class.** Control and positive are layered separately. A layer that sets either form of a class replaces both forms of that class from the layers below. The other class is untouched.
2. **Profile.** A layer that *changes* `study_profile` to `lucia`, `relive` or `lab` replaces both classes from below. Lists or single keys in that same layer still win over the profile's default groups (today's rule). Naming the profile that is already in force changes nothing, so `F3, F4` is kept. Empty and `custom` replace nothing.
3. **Both forms in one layer** (`control_group` + `control_groups`, or the positive pair) is a `ConfigValidationError` naming the layer. The defaults file, a run config and the command line each count as one layer.
4. **Lab profile from below.** `lab` takes its groups from `features.lab`. A higher layer that sets a group key without setting `study_profile` is an error that says to use `features.lab.*` or `study_profile: custom`.
5. **Empty** (`null`, `""`, `[]`) does not count as set. Merge behaviour for empty values is unchanged.
6. **Removing a profile** (added after review, 2026-11-30; replaces "empty and `custom` replace nothing" where groups are missing). A higher layer that sets `study_profile` to `custom` or `""` over a `lucia`, `relive` or `lab` profile is a `ConfigValidationError` unless both classes are named after the merge. Otherwise the built-in `NOT_LC` / `LC` would be used, which nobody named. A finished run lists its groups, so they are kept. Test cases: 4 rejected (`custom` with no groups, with one class, over `lab`; empty profile), 2 kept (finished run; run config with lists).

7. **A single key takes one label** (added 2026-11-30). A list or mapping in `control_group` / `positive_group`, in any layer, is a `ConfigValidationError` that points to the list key. Test cases: 3 (run config control, run config positive, command line).
8. **Holdout lists must follow** (added 2026-11-30). When a higher layer changes the labels of a class in `features` (by group key, profile or `features.lab`), and a lower layer lists `holdout.<class>_groups` that differ from the new labels, the higher layer must set that holdout list too (`[]` follows `features`). Otherwise `ConfigValidationError`. Holdout lists are never overwritten: the `lucia550` overlays differ from `features` on purpose. Test cases: 4 rejected (list, single key, profile, lab PPB), 1 rejected on a finished run, 4 allowed (holdout list set too; `[]`; same labels; other class).

The default stays `control_groups: [L-RAD]`, `positive_groups: [LC]` (SW-606 decides it).

## Changes

1. `src/core/config/merge.py`: new pure helper that, given a lower and an upper mapping, applies rules 3 and 4 and returns the lower mapping without the group keys the upper one replaces (rules 1, 2). `deep_merge` and `apply_dot_overrides` are unchanged.
2. `src/core/config/loader.py`: call it before each merge:
   - defaults → run config (`load_and_resolve_pipeline_config`);
   - merged → command line (`_resolve_config`), with the command-line layer built as `apply_dot_overrides({}, cli_overrides)`.
   - Raise its errors as `ConfigValidationError`.
   - A resolved snapshot loaded without overrides is returned as it is, as today.
3. `resolve_study_group_lists`, the stages and `validate.py`: no change. They keep receiving the resolved lists.
4. Docs: the `study_profile` comment in `validation_only.yaml` (comment only), `docs/pipeline_v2_configuration.md` (features stage), `docs/PIPELINE_V2_ARCHITECTURE.md` (`study_profile` bullet). State the precedence and the both-forms error.
5. `docs/pipeline_review_findings.md`: not touched (SW-611 is a ticket, and the open PRs already conflict there).

## Tests

New, in `tests/unit/test_study_labels.py` (no open PR touches it). Each is run on the old code first to record red/green.

| Cases | Covers |
|---|---|
| 2 | run config single key beats the default list (control; positive, other class kept) |
| 2 | run config profile beats the default lists, with report labels (relive, lucia) |
| 2 | CLI single over run list; CLI list over run single |
| 2 | CLI profile change replaces run lists; same profile keeps `[F3, F4]` |
| 4 | both forms rejected: run config (control, positive), CLI, defaults file |
| 1 | empty values do not count as set |
| 2 | resolved snapshot + CLI single key; + CLI profile |
| 1 | higher-layer groups over a lab profile rejected |

Existing: both parameters of `test_unused_study_group_is_left_out` pass; `test_default_without_profile_keeps_lrad_lc` stays green.

## Verification

- Probe script before and after: rows 1–11 give the "Should be" column.
- Every tracked config resolves to the same groups as on `b0e17b0` (add a dummy `dataset.dataset_id` for the overlay files). Expected: no change; none uses a single key, and the only profile configs set both lists or use `lab`.
- Full suite on Windows against a `b0e17b0` baseline run. Expected: SW-611 failure gone, new tests added, SW-610 error and the 2 Windows-only failures unchanged.
- Trial merge with the open SW-589 branches (`preprocess-features`, `training-defaults`, `estimation-tools`). `training-defaults` also edits `loader.py`; check that it merges and the combined tests pass.

## Commits and checkpoint

1. `SW-611: Let the run config and command line choose the study groups` (code + tests)
2. `SW-611: Document study group precedence` (docs)

Then: tag `sw611-review`, push branch and tags, review note `.claude.local/reviews/review_SW-611.md` (with the per-test table), stop for approval. PR opened by Tram. No Claude attribution.

Jira: SW-611 → In Progress when implementation starts; Done on Tram's approval; short comment drafted for Tram first.

## Effect on runs

- A run config or command line that sets a single key, or `lucia`/`relive` without lists, will now train on the groups it names. Before, it trained on L-RAD vs LC.
- Finished runs replay unchanged. Their `resolved_config.yaml` lists the groups they really used, so past runs that relied on these keys can be checked there. Run configs outside the repo were not checked.
- A config with both forms of a class now fails to load.

## Out of scope

- Default values (SW-606).
- Report labels on a `--run-dir` rerun that changes groups: `model_reports.neg_label` / `pos_label` filled at the first resolve stay as they were (already true today for a list override).
- `site_leading_features.py` prints the single keys, which resolved configs no longer have (log line only).

## Decisions (Tram accepted the recommendations, 2026-11-30)

- **Q1.** Rule 2: a changed profile replaces lower lists; the same profile keeps them. Recommended.
- **Q2.** Rule 4: error. Alternative: keep ignoring the groups. Recommended: error.
- **Q3.** `lab` and group lists in the *same* file are still silently resolved from `features.lab`. Recommended: leave as is (not part of this bug).
- **Q4.** Stale report labels on reruns: leave out, or add to this ticket? Recommended: leave out.

## Changelog

- v1 (2026-11-30): first draft.
- v1, update (2026-11-30): approved by Tram; implementation started.
- v1, update (2026-11-30): done. 17 test cases (planned 16; added the `custom` over `lab` guard), 13 red before. Suite 473 → 491 passed; combined with the open SW-589 branches 644 passed, SW-610 error only. Found: `--set study_profile=custom` over a run profile with no groups gives built-in NOT_LC vs LC (see review note).
- v1, update (2026-11-30): Tram: make that case an error, with a test (rule 6). New commit on the same branch; no history rewrite.
- v1, update (2026-11-30): rule 6 done (`23c5230`). 6 test cases, 4 red before. Suite 497 passed; known 2 failures + SW-610.
- v1, update (2026-11-30): approved by Tram; Jira comment posted, SW-611 Done. PR not opened.
- v1, update (2026-11-30): reopened (In Progress). Tram: fix the list-as-single-key and holdout mismatch cases (rules 7, 8) on the same branch, new commits. Both were missed in rounds 1 and 2.
- v1, update (2026-11-30): rules 7, 8 done (`460de80`, `1a09f59`). 12 test cases, 8 red before. Suite 509 passed; combined 662 passed.
- v1, update (2026-11-30): Round 3 approved by Tram; SW-611 Done.
