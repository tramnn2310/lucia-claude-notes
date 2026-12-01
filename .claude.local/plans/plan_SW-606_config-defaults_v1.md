# SW-606: default pipeline config values (finding G3), plan v1

- **Jira:** SW-606 (ON HOLD, assignee Tram; linked to SW-589, SW-611)
- **Base:** `origin/master` `3bb79ed` + merge of `tram/sw-611-study-group-precedence` (`1a09f59`, approved, PR not opened). These defaults rely on its precedence rules.
- **Branch:** `tram/sw-606-config-defaults`, worked in a separate worktree
- **Date:** 2026-12-01 (Linux)
- **Status:** implemented and pushed (`40a1481`, tag `sw606-review`); approved by Tram 2026-12-01; PR opened by Tram 2026-12-01. Note: `.claude.local/reviews/review_SW-606.md`.

## Decisions

| # | Decision | Source |
|---|---|---|
| D1 | LUCIA: NOT_LC vs LC, 10 features, 100 permutations, 10 holdouts | Avichai, 2026-11-30 |
| D2 | ReLIVE: F0+F1 vs F3+F4, 5 features, 50 permutations, 10 holdouts | Avichai, 2026-11-30 |
| D3 | Test set 10%: `features.blind_test_percent: 10`, `holdout.test_percent: 10` | Value Avichai. Which setting is meant is **our reading**; Tram asked Gilad, no answer yet |
| D4 | Holdout on by default; normal training stays on (Option A) | Tram, 2026-12-01 |
| D5 | All other settings unchanged | Tram, 2026-12-01 |
| D6 | Models by run type (legacy per cluster, adapted per trace) | Gilad. **Not in this branch**: already done by G9 on `tram/sw-589-training-defaults` |

## Design

1. **Defaults files.** `validation_only.yaml` stays the base and holds the LUCIA values. New `configs/pipeline/relive_defaults.yaml` holds only what ReLIVE changes (groups, `n_features`, `permutations`). Top-level YAMLs become 5, the G3 limit.
2. **Layers**, lowest first: base defaults, `<study>_defaults.yaml` next to the base file (if present), run config, `--set`. The study is the highest layer that sets `study`. SW-611 precedence rules apply between every pair. A finished run (`--run-dir`) uses its snapshot; no study file is applied again. `provenance.study_defaults_path` records the file used.
3. **Report source.** With holdout on by default, `model_reports.source: auto` would pick holdout and the default `patient` level would fail. New `auto` rule: holdout off → training; holdout on → training when training is on and all levels are `patient`, else holdout. Replaces the earlier proposal `source: training`, which would break run configs that rely on `auto` for cluster/trace reports.
4. **Named blind patients.** The default 10% would collide with `features.blind_test_patients` ("mutually exclusive"). A higher layer that names patients without setting a percent drops the lower percent. Both in one layer stays an error.
5. **`study_profile: relive`** gives F0+F1 vs F3+F4, matching D2.
6. **Shipped configs.** Experiments keep their current results: pin every value that would change. Lab example: pin (Avichai gave no lab values). LUCIA and ReLIVE examples are templates: they follow the new defaults.

## Verification

- Resolve every shipped config before and after; list every changed key.
- Unit tests for design 2–5, new defaults for both studies.
- End-to-end synthetic runs on the new defaults: LUCIA, and ReLIVE with F0, F1, F3, F4, including holdout and reports.
- Full suite on the base and on the branch.
- Trial merge with the open SW-589 branches in a throwaway worktree.

## Not doing

- No Jira change, no PR.
- `docs/pipeline_review_findings.md` is not edited; proposed G3 wording goes in the review note for Tram.
- ReLIVE report code labels stay unless the end-to-end run shows a failure; findings go to the review note.

## Changelog

- v1 (2026-12-01): first version.
- 2026-12-01: implemented as designed. Added: system tests use their own run config (`tests/system/synthetic_run.yaml`) so they don't depend on shipped defaults (4 tests on open SW-589 branches failed on the new default otherwise).
